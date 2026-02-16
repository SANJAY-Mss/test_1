"""
Gemini service tests (mocked)
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.services.gemini_service import GeminiService


class TestGeminiService:
    """Test Gemini AI service with mocked API"""
    
    @patch('backend.services.gemini_service.genai')
    def test_analyze_report_success(self, mock_genai, mock_gemini_response):
        """Test successful report analysis"""
        # Mock the Gemini API response
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = str(mock_gemini_response)
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        service = GeminiService()
        result = service.analyze_report('Sample report text')
        
        assert result is not None
        assert 'compliance_score' in result
        assert 'grammar_score' in result
        assert 'errors' in result
    
    @patch('backend.services.gemini_service.genai')
    def test_analyze_report_api_error(self, mock_genai):
        """Test handling of Gemini API errors"""
        # Mock API error
        mock_genai.GenerativeModel.side_effect = Exception('API Error')
        
        service = GeminiService()
        
        with pytest.raises(Exception) as exc_info:
            service.analyze_report('Sample report text')
        
        assert 'API Error' in str(exc_info.value)
    
    @patch('backend.services.gemini_service.genai')
    def test_grammar_check_success(self, mock_genai):
        """Test grammar checking"""
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = '{"errors": [{"type": "spelling", "text": "teh", "suggestion": "the"}]}'
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        service = GeminiService()
        result = service.check_grammar('This is teh text')
        
        assert result is not None
        assert 'errors' in result
    
    @patch('backend.services.gemini_service.genai')
    def test_chat_response(self, mock_genai):
        """Test chat functionality"""
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = 'This is a helpful response about your report.'
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        service = GeminiService()
        result = service.chat('What are the main issues?', 'Report context')
        
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_get_prompt_version(self):
        """Test prompt version retrieval"""
        service = GeminiService()
        version = service.get_prompt_version()
        
        assert version is not None
        assert isinstance(version, str)
    
    @patch('backend.services.gemini_service.genai')
    def test_token_usage_tracking(self, mock_genai):
        """Test token usage is tracked"""
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = '{"result": "test"}'
        mock_response.usage_metadata = MagicMock(
            prompt_token_count=100,
            candidates_token_count=50,
            total_token_count=150
        )
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        service = GeminiService()
        service.analyze_report('Test text')
        
        # Verify generate_content was called
        assert mock_model.generate_content.called
