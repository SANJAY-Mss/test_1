"""
Integration test for upload flow
"""
import pytest
import io
import time
from unittest.mock import patch, MagicMock


@pytest.mark.integration
class TestUploadFlow:
    """Test complete upload and analysis flow"""
    
    @patch('backend.services.gemini_service.GeminiService.analyze_report')
    def test_complete_upload_flow(self, mock_analyze, client, auth_headers, mock_gemini_response):
        """Test complete upload to analysis flow"""
        # Mock Gemini analysis
        mock_analyze.return_value = mock_gemini_response
        
        # Create test PDF file
        pdf_data = b'%PDF-1.4 fake pdf content for testing'
        file_data = {
            'file': (io.BytesIO(pdf_data), 'test_report.pdf', 'application/pdf')
        }
        
        # Upload file
        response = client.post(
            '/api/reports/upload',
            data=file_data,
            headers=auth_headers,
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert 'report_id' in data['data']
        report_id = data['data']['report_id']
        
        # Poll status (simulate async processing)
        max_attempts = 10
        for _ in range(max_attempts):
            response = client.get(
                f'/api/reports/{report_id}/status',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            status_data = response.get_json()
            status = status_data['data']['status']
            
            if status == 'completed':
                break
            elif status == 'failed':
                pytest.fail('Report processing failed')
            
            time.sleep(0.5)
        
        # Verify final status
        assert status == 'completed'
        
        # Get full report details
        response = client.get(
            f'/api/reports/{report_id}',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        report_data = response.get_json()
        assert report_data['data']['status'] == 'completed'
        assert 'compliance_score' in report_data['data']
    
    def test_upload_invalid_file_type(self, client, auth_headers):
        """Test uploading invalid file type"""
        file_data = {
            'file': (io.BytesIO(b'not a pdf'), 'test.txt', 'text/plain')
        }
        
        response = client.post(
            '/api/reports/upload',
            data=file_data,
            headers=auth_headers,
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'file type' in data['message'].lower() or 'invalid' in data['message'].lower()
    
    def test_upload_oversized_file(self, client, auth_headers):
        """Test uploading file exceeding size limit"""
        # Create 11MB file (exceeds 10MB limit)
        large_data = b'x' * (11 * 1024 * 1024)
        file_data = {
            'file': (io.BytesIO(large_data), 'large.pdf', 'application/pdf')
        }
        
        response = client.post(
            '/api/reports/upload',
            data=file_data,
            headers=auth_headers,
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'size' in data['message'].lower()
    
    def test_get_report_history(self, client, auth_headers, test_report):
        """Test retrieving report history"""
        response = client.get(
            '/api/reports/history',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'reports' in data['data']
        assert len(data['data']['reports']) > 0
    
    def test_get_report_errors_paginated(self, client, auth_headers, test_report):
        """Test retrieving report errors with pagination"""
        response = client.get(
            f'/api/reports/{test_report.id}/errors?limit=10&offset=0',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'errors' in data['data']
        assert 'total' in data['data']
    
    def test_download_pdf_summary(self, client, auth_headers, test_report):
        """Test downloading PDF summary"""
        response = client.get(
            f'/api/reports/{test_report.id}/download',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        assert response.content_type == 'application/pdf'
    
    @patch('backend.services.task_processor.TaskProcessor.process_report_async')
    def test_retry_failed_report(self, mock_process, client, auth_headers, test_report, db_session):
        """Test retrying failed report analysis"""
        # Set report to failed status
        test_report.status = 'failed'
        test_report.error_message = 'Processing error'
        db_session.commit()
        
        # Retry analysis
        response = client.post(
            f'/api/reports/{test_report.id}/retry',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['status'] == 'pending'
        
        # Verify background task was triggered
        assert mock_process.called
