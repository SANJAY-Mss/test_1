"""
Background task processor for async report analysis
Uses threading for background processing without external dependencies
"""
import threading
import time
from datetime import datetime
from models import db
from models.report import Report
from services.file_processor import FileProcessor
from services.gemini_service import GeminiService
from validators.anna_university_validator import AnnaUniversityValidator
from utils.logger import get_logger

logger = get_logger(__name__)


class TaskProcessor:
    """Background task processor for report analysis"""
    
    @staticmethod
    def process_report_async(report_id, file_path, app):
        """
        Process report in background thread
        
        Args:
            report_id: Report ID to process
            file_path: Path to uploaded file
            app: Flask app instance (needed for app context)
        """
        thread = threading.Thread(
            target=TaskProcessor._process_report,
            args=(report_id, file_path, app),
            daemon=True
        )
        thread.start()
        logger.info(f"Started background processing for report {report_id}")
    
    @staticmethod
    def _process_report(report_id, file_path, app):
        """
        Internal method to process report (runs in background thread)
        
        Args:
            report_id: Report ID
            file_path: File path
            app: Flask app instance
        """
        with app.app_context():
            try:
                # Get report
                report = Report.query.get(report_id)
                if not report:
                    logger.error(f"Report {report_id} not found")
                    return
                
                # Update status to processing
                report.update_progress(10, 'processing')
                db.session.commit()
                logger.info(f"Processing report {report_id}")
                
                # Step 1: Extract text from file (20%)
                file_processor = FileProcessor()
                text = file_processor.extract_text(file_path)
                
                if not text or len(text.strip()) < 100:
                    report.mark_as_failed("File contains insufficient text content")
                    db.session.commit()
                    logger.warning(f"Report {report_id} failed: insufficient text")
                    return
                
                report.update_progress(30)
                db.session.commit()
                
                # Step 2: Anna University validation (40%)
                logger.info(f"Running Anna University validation for report {report_id}")
                validator = AnnaUniversityValidator()
                validation_results = validator.validate(text)
                
                report.update_progress(50)
                db.session.commit()
                
                # Step 3: Gemini AI analysis (70%)
                logger.info(f"Running Gemini AI analysis for report {report_id}")
                gemini = GeminiService()
                
                start_time = time.time()
                ai_results = gemini.analyze_report(text, validation_results)
                response_time_ms = int((time.time() - start_time) * 1000)
                
                report.update_progress(80)
                db.session.commit()
                
                # Step 4: Combine results and calculate scores (90%)
                combined_results = TaskProcessor._combine_results(validation_results, ai_results)
                
                compliance_score = combined_results.get('compliance_score', 0)
                grammar_score = combined_results.get('grammar_score', 0)
                formatting_score = combined_results.get('formatting_score', 0)
                
                # Set AI metadata
                report.set_ai_metadata(
                    response_time_ms=response_time_ms,
                    prompt_version=gemini.get_prompt_version(),
                    success=ai_results.get('success', False),
                    raw_response=ai_results.get('raw_response'),
                    token_usage=ai_results.get('token_usage')
                )
                
                # Set analysis results
                report.set_analysis_results(
                    combined_results,
                    compliance_score,
                    grammar_score,
                    formatting_score
                )
                
                db.session.commit()
                logger.info(f"Report {report_id} completed successfully")
                
            except Exception as e:
                logger.error(f"Error processing report {report_id}: {str(e)}", exc_info=True)
                
                try:
                    report = Report.query.get(report_id)
                    if report:
                        report.mark_as_failed(f"Processing error: {str(e)}")
                        db.session.commit()
                except Exception as db_error:
                    logger.error(f"Failed to update report status: {str(db_error)}")
    
    @staticmethod
    def _combine_results(validation_results, ai_results):
        """
        Combine Anna University validation and AI analysis results
        
        Args:
            validation_results: Results from Anna University validator
            ai_results: Results from Gemini AI
        
        Returns:
            Combined results dictionary
        """
        combined = {
            'validation': validation_results,
            'ai_analysis': ai_results.get('analysis', {}),
            'compliance_score': validation_results.get('compliance_score', 0),
            'grammar_score': ai_results.get('grammar_score', 0),
            'formatting_score': validation_results.get('formatting_score', 0),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return combined
