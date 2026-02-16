from flask import Blueprint, request, jsonify
from models import Report, Error, Suggestion, db
from utils.auth_middleware import token_required
from utils.rate_limiter import rate_limit
from utils.security import SecurityUtils
from services.file_processor import FileProcessor
from services.gemini_service import GeminiService
from validators.anna_university_validator import AnnaUniversityValidator
from flask import current_app
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import tempfile
import os

reports_bp = Blueprint('reports', __name__, url_prefix='/api/reports')


@reports_bp.route('/upload', methods=['POST'])
@token_required
@rate_limit(max_per_minute=5, max_per_hour=50)
def upload_report(current_user):
    """Upload report and start async analysis"""
    from utils.response import APIResponse
    from services.task_processor import TaskProcessor
    from utils.file_validator import FileValidator, VirusScanInterface
    from utils.audit_logger import AuditLogger
    import os
    from werkzeug.utils import secure_filename
    
    try:
        # Check if file is present
        if 'file' not in request.files:
            return APIResponse.bad_request('No file provided')
        
        file = request.files['file']
        
        if not file or file.filename == '':
            return APIResponse.bad_request('No file selected')
        
        # Get secure filename
        filename = secure_filename(file.filename)
        
        if not filename:
            return APIResponse.bad_request('Invalid filename')
        
        # Check file extension
        if '.' not in filename:
            return APIResponse.bad_request('File must have an extension')
        
        file_ext = filename.rsplit('.', 1)[1].lower()
        allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf', 'docx'})
        
        if file_ext not in allowed_extensions:
            return APIResponse.bad_request(f'File type not allowed. Allowed: {", ".join(allowed_extensions)}')
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        max_size = current_app.config.get('MAX_CONTENT_LENGTH', 10485760)
        if file_size > max_size:
            return APIResponse.error(
                f'File too large. Maximum size: {max_size // 1048576}MB',
                status_code=413,
                error_code='FILE_TOO_LARGE'
            )
        
        if file_size < 100:
            return APIResponse.bad_request('File is too small or empty')
        
        # Save file to upload folder
        upload_folder = current_app.config.get('UPLOAD_FOLDER', './uploads')
        os.makedirs(upload_folder, exist_ok=True)
        
        # Generate unique filename
        import uuid
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(upload_folder, unique_filename)
        
        file.save(file_path)
        current_app.logger.info(f"File saved: {file_path}")
        
        # MIME type validation
        is_valid, mime_error = FileValidator.validate_file(file_path, f'.{file_ext}')
        if not is_valid:
            os.remove(file_path)  # Clean up invalid file
            return APIResponse.bad_request(mime_error)
        
        # Virus scan (interface only - logs if scanner not configured)
        scan_result = VirusScanInterface.scan_file(file_path)
        current_app.logger.info(f"Virus scan result: {scan_result}")
        
        # If scanner is configured and file is not clean, reject
        if scan_result['scanned'] and not scan_result['clean']:
            os.remove(file_path)
            return APIResponse.error(
                'File failed security scan',
                status_code=400,
                error_code='SECURITY_SCAN_FAILED'
            )
        
        # Create report record with pending status
        report = Report(
            user_id=current_user.id,
            filename=filename,
            file_type=file_ext,
            file_size=file_size
        )
        report.status = 'pending'
        report.progress = 0
        report.file_path = file_path
        
        db.session.add(report)
        db.session.commit()
        
        current_app.logger.info(f"Report {report.id} created with status=pending")
        
        # Start background processing (non-blocking)
        TaskProcessor.process_report_async(
            report.id,
            file_path,
            current_app._get_current_object()
        )
        
        # Immediately return report ID and status
        return APIResponse.created({
            'report_id': report.id,
            'status': 'pending',
            'progress': 0,
            'message': 'Report uploaded successfully. Analysis started in background.'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Upload error: {str(e)}", exc_info=True)
        return APIResponse.internal_error(f'Upload failed: {str(e)}')


@reports_bp.route('/history', methods=['GET'])
@token_required
@rate_limit(max_per_minute=30, max_per_hour=500)
def get_history(current_user):
    """Get user's report history"""
    try:
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        per_page = min(per_page, 50)  # Max 50 per page
        
        # Get filter parameters
        status = request.args.get('status')
        
        # Build query
        query = Report.query.filter_by(user_id=current_user.id)
        
        if status:
            query = query.filter_by(analysis_status=status)
        
        # Order by most recent
        query = query.order_by(Report.created_at.desc())
        
        # Paginate
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        reports = [report.to_dict() for report in pagination.items]
        
        return jsonify({
            'reports': reports,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"History error: {str(e)}")
        return jsonify({'error': 'Failed to fetch history', 'details': str(e)}), 500


@reports_bp.route('/<int:report_id>', methods=['GET'])
@token_required
@rate_limit(max_per_minute=30, max_per_hour=500)
def get_report(current_user, report_id):
    """Get specific report details"""
    from utils.response import APIResponse
    
    try:
        report = db.session.get(Report, report_id)
        
        if not report:
            return APIResponse.not_found('Report not found')
        
        # Check ownership
        if report.user_id != current_user.id:
            return APIResponse.forbidden('You do not have access to this report')
        
        return APIResponse.success(report.to_dict(include_errors=True))
        
    except Exception as e:
        current_app.logger.error(f"Get report error: {str(e)}", exc_info=True)
        return APIResponse.internal_error('Failed to fetch report')


@reports_bp.route('/<int:report_id>/status', methods=['GET'])
@token_required
@rate_limit(max_per_minute=60, max_per_hour=1000)
def get_report_status(current_user, report_id):
    """Get report processing status for polling"""
    from utils.response import APIResponse
    
    try:
        report = db.session.get(Report, report_id)
        
        if not report:
            return APIResponse.not_found('Report not found')
        
        # Check ownership
        if report.user_id != current_user.id:
            return APIResponse.forbidden('You do not have access to this report')
        
        # Return status and progress
        status_data = {
            'report_id': report.id,
            'status': report.status,
            'progress': report.progress
        }
        
        # Include error message if failed
        if report.status == 'failed' and report.error_message:
            status_data['error_message'] = report.error_message
        
        # Include scores if completed
        if report.status == 'completed':
            status_data['compliance_score'] = report.compliance_score
            status_data['grammar_score'] = report.grammar_score
            status_data['formatting_score'] = report.formatting_score
        
        return APIResponse.success(status_data)
        
    except Exception as e:
        current_app.logger.error(f"Get status error: {str(e)}", exc_info=True)
        return APIResponse.internal_error('Failed to fetch status')


@reports_bp.route('/<int:report_id>/errors', methods=['GET'])
@token_required
@rate_limit(max_per_minute=30, max_per_hour=500)
def get_report_errors(current_user, report_id):
    """Get report errors with pagination (lazy loading)"""
    from utils.response import APIResponse
    
    try:
        report = db.session.get(Report, report_id)
        
        if not report:
            return APIResponse.not_found('Report not found')
        
        # Check ownership
        if report.user_id != current_user.id:
            return APIResponse.forbidden('You do not have access to this report')
        
        # Get pagination parameters
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        limit = min(limit, 100)  # Max 100 per request
        
        # Get severity filter
        severity = request.args.get('severity')
        
        # Build query
        query = Error.query.filter_by(report_id=report_id)
        
        if severity:
            query = query.filter_by(severity=severity)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        errors = query.offset(offset).limit(limit).all()
        
        return APIResponse.success({
            'errors': [error.to_dict() for error in errors],
            'total': total,
            'limit': limit,
            'offset': offset,
            'has_more': (offset + limit) < total
        })
        
    except Exception as e:
        current_app.logger.error(f"Get errors error: {str(e)}", exc_info=True)
        return APIResponse.internal_error('Failed to fetch errors')


@reports_bp.route('/<int:report_id>', methods=['DELETE'])
@token_required
@rate_limit(max_per_minute=10, max_per_hour=100)
def delete_report(current_user, report_id):
    """Delete a report"""
    try:
        report = db.session.get(Report, report_id)
        
        if not report:
            return jsonify({'error': 'Report not found'}), 404
        
        # Check ownership
        if report.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Delete report (cascade will delete related errors and suggestions)
        db.session.delete(report)
        db.session.commit()
        
        return jsonify({'message': 'Report deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Delete report error: {str(e)}")
        return jsonify({'error': 'Failed to delete report', 'details': str(e)}), 500


@reports_bp.route('/<int:report_id>/download-summary', methods=['GET'])
@token_required
@rate_limit(max_per_minute=10, max_per_hour=100)
def download_summary(current_user, report_id):
    """Download report summary as PDF"""
    try:
        report = db.session.get(Report, report_id)
        
        if not report:
            return jsonify({'error': 'Report not found'}), 404
        
        # Check ownership
        if report.user_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Generate PDF
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        pdf_path = temp_file.name
        temp_file.close()
        
        _generate_summary_pdf(report, pdf_path)
        
        # Send file
        from flask import send_file
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f"report_summary_{report.id}.pdf",
            mimetype='application/pdf'
        )
        
    except Exception as e:
        current_app.logger.error(f"Download summary error: {str(e)}")
        return jsonify({'error': 'Failed to generate summary', 'details': str(e)}), 500


def _generate_summary_pdf(report, output_path):
    """Generate PDF summary of report analysis"""
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30
    )
    story.append(Paragraph("Report Analysis Summary", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Report info
    story.append(Paragraph(f"<b>Filename:</b> {report.filename}", styles['Normal']))
    story.append(Paragraph(f"<b>Analyzed:</b> {report.analyzed_at.strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Scores
    scores_data = [
        ['Metric', 'Score'],
        ['Compliance Score', f"{report.compliance_score:.1f}%"],
        ['Grammar Score', f"{report.grammar_score:.1f}%"],
        ['Formatting Score', f"{report.formatting_score:.1f}%"]
    ]
    
    scores_table = Table(scores_data, colWidths=[3*inch, 2*inch])
    scores_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a5568')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(scores_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Errors
    errors = report.errors.all()
    if errors:
        story.append(Paragraph("<b>Issues Found:</b>", styles['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        for error in errors[:20]:  # Limit to 20 errors
            error_text = f"<b>[{error.severity.upper()}]</b> {error.description}"
            story.append(Paragraph(error_text, styles['Normal']))
            if error.suggestion:
                story.append(Paragraph(f"<i>Suggestion: {error.suggestion}</i>", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
    
    doc.build(story)
