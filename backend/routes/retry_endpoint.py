/**
 * Backend Retry Endpoint
 * Allows retrying failed report analysis
 */
from flask import Blueprint, current_app
from models import Report, db
from utils.auth_middleware import token_required
from utils.rate_limiter import rate_limit
from utils.response import APIResponse
from services.task_processor import TaskProcessor

@reports_bp.route('/<int:report_id>/retry', methods=['POST'])
@token_required
@rate_limit(max_per_minute=5, max_per_hour=20)
def retry_report_analysis(current_user, report_id):
    """Retry failed report analysis"""
    try:
        report = db.session.get(Report, report_id)
        
        if not report:
            return APIResponse.not_found('Report not found')
        
        # Check ownership
        if report.user_id != current_user.id:
            return APIResponse.forbidden('You do not have access to this report')
        
        # Only allow retry for failed reports
        if report.status != 'failed':
            return APIResponse.bad_request('Can only retry failed reports')
        
        # Check if file still exists
        if not report.file_path or not os.path.exists(report.file_path):
            return APIResponse.bad_request('Original file no longer exists')
        
        # Reset report status
        report.status = 'pending'
        report.progress = 0
        report.error_message = None
        db.session.commit()
        
        # Restart background processing
        TaskProcessor.process_report_async(
            report.id,
            report.file_path,
            current_app._get_current_object()
        )
        
        current_app.logger.info(f"Retrying analysis for report {report_id}")
        
        return APIResponse.success({
            'report_id': report.id,
            'status': 'pending',
            'progress': 0,
            'message': 'Analysis restarted successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f"Retry error: {str(e)}", exc_info=True)
        return APIResponse.internal_error('Failed to retry analysis')
