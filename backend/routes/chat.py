from flask import Blueprint, request, jsonify
from models import ChatHistory, Report, db
from utils.auth_middleware import token_required
from utils.rate_limiter import rate_limit
from utils.security import SecurityUtils, validate_request_data
from services.gemini_service import GeminiService
from flask import current_app

chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')


@chat_bp.route('/message', methods=['POST'])
@token_required
@rate_limit(max_per_minute=20, max_per_hour=200)
def send_message(current_user):
    """Send message to AI chatbot"""
    try:
        data = request.get_json()
        
        # Validate required fields
        valid, error = validate_request_data(data, ['message'])
        if not valid:
            return jsonify({'error': error}), 400
        
        # Sanitize input
        message = SecurityUtils.sanitize_input(data['message'])
        report_id = data.get('report_id')
        
        if not message or len(message) < 1:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        if len(message) > 1000:
            return jsonify({'error': 'Message too long (max 1000 characters)'}), 400
        
        # Get report context if provided
        context = None
        if report_id:
            report = db.session.get(Report, report_id)
            if report and report.user_id == current_user.id:
                # Build context from report
                context = f"""Report: {report.filename}
Compliance Score: {report.compliance_score}%
Grammar Score: {report.grammar_score}%
Formatting Score: {report.formatting_score}%

The user is asking about their project report analysis. Provide helpful, specific guidance about improving their report according to Anna University standards."""
        
        # Save user message
        user_chat = ChatHistory(
            user_id=current_user.id,
            message_type='user',
            message=message,
            report_id=report_id
        )
        db.session.add(user_chat)
        db.session.commit()
        
        # Get AI response
        try:
            gemini_service = GeminiService(
                api_key=current_app.config['GEMINI_API_KEY'],
                timeout=current_app.config['GEMINI_TIMEOUT'],
                max_retries=current_app.config['GEMINI_MAX_RETRIES']
            )
            
            response_text, error = gemini_service.chat(message, context)
            
            if error:
                return jsonify({
                    'error': 'AI service unavailable',
                    'details': error
                }), 503
            
            # Save AI response
            ai_chat = ChatHistory(
                user_id=current_user.id,
                message_type='assistant',
                message=response_text,
                report_id=report_id
            )
            db.session.add(ai_chat)
            db.session.commit()
            
            return jsonify({
                'message': 'Message sent successfully',
                'response': response_text,
                'chat_id': ai_chat.id
            }), 200
            
        except Exception as e:
            current_app.logger.error(f"Chat AI error: {str(e)}")
            return jsonify({
                'error': 'Failed to get AI response',
                'details': str(e)
            }), 500
            
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Chat error: {str(e)}")
        return jsonify({'error': 'Chat failed', 'details': str(e)}), 500


@chat_bp.route('/history', methods=['GET'])
@token_required
@rate_limit(max_per_minute=30, max_per_hour=500)
def get_history(current_user):
    """Get chat history for user"""
    try:
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        per_page = min(per_page, 100)  # Max 100 per page
        
        # Get filter parameters
        report_id = request.args.get('report_id', type=int)
        
        # Build query
        query = ChatHistory.query.filter_by(user_id=current_user.id)
        
        if report_id:
            query = query.filter_by(report_id=report_id)
        
        # Order by most recent
        query = query.order_by(ChatHistory.created_at.asc())
        
        # Paginate
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        messages = [chat.to_dict() for chat in pagination.items]
        
        return jsonify({
            'messages': messages,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Chat history error: {str(e)}")
        return jsonify({'error': 'Failed to fetch chat history', 'details': str(e)}), 500


@chat_bp.route('/clear', methods=['DELETE'])
@token_required
@rate_limit(max_per_minute=5, max_per_hour=20)
def clear_history(current_user):
    """Clear chat history for user"""
    try:
        # Get optional report_id filter
        report_id = request.args.get('report_id', type=int)
        
        # Build query
        query = ChatHistory.query.filter_by(user_id=current_user.id)
        
        if report_id:
            query = query.filter_by(report_id=report_id)
        
        # Delete messages
        deleted_count = query.delete()
        db.session.commit()
        
        return jsonify({
            'message': 'Chat history cleared',
            'deleted_count': deleted_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Clear chat error: {str(e)}")
        return jsonify({'error': 'Failed to clear chat history', 'details': str(e)}), 500
