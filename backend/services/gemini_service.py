"""
Enhanced Gemini AI service with prompt versioning, token tracking, and fallback support
"""
import google.generativeai as genai
import os
import json
import time
from typing import Dict, Any, Optional

# Prompt template version for tracking
PROMPT_VERSION = "v2.0"

# Configure Gemini
genai.configure(api_key=os.getenv('GEMINI_API_KEY', 'placeholder'))


class GeminiService:
    """Service for Gemini AI integration with enhanced tracking"""
    
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')
        self.max_retries = 2
        self.timeout = 30
        self.prompt_version = PROMPT_VERSION
    
    def get_prompt_version(self):
        """Get current prompt version"""
        return self.prompt_version
    
    def analyze_report(self, text: str, validation_results: Dict = None) -> Dict[str, Any]:
        """
        Analyze report using Gemini AI with enhanced tracking
        
        Args:
            text: Report text content
            validation_results: Optional validation results for context
        
        Returns:
            Dictionary with analysis results and metadata
        """
        from services.fallback_checker import FallbackChecker
        
        start_time = time.time()
        attempt = 0
        last_error = None
        
        while attempt < self.max_retries:
            attempt += 1
            
            try:
                # Build prompt
                prompt = self._build_analysis_prompt(text, validation_results)
                
                # Call Gemini API
                response = self.model.generate_content(
                    prompt,
                    generation_config={
                        'temperature': 0.7,
                        'top_p': 0.8,
                        'top_k': 40,
                        'max_output_tokens': 2048,
                    }
                )
                
                # Calculate response time
                response_time_ms = int((time.time() - start_time) * 1000)
                
                # Extract response text
                response_text = response.text
                
                # Validate response size
                if len(response_text) > 50000:  # 50KB limit
                    raise ValueError("AI response too large")
                
                # Parse JSON response
                try:
                    analysis = json.loads(response_text)
                except json.JSONDecodeError:
                    # Try to extract JSON from markdown code blocks
                    if '```json' in response_text:
                        json_start = response_text.find('```json') + 7
                        json_end = response_text.find('```', json_start)
                        response_text = response_text[json_start:json_end].strip()
                        analysis = json.loads(response_text)
                    else:
                        raise
                
                # Extract token usage if available
                token_usage = None
                if hasattr(response, 'usage_metadata'):
                    token_usage = {
                        'prompt_tokens': getattr(response.usage_metadata, 'prompt_token_count', 0),
                        'completion_tokens': getattr(response.usage_metadata, 'candidates_token_count', 0),
                        'total_tokens': getattr(response.usage_metadata, 'total_token_count', 0)
                    }
                
                return {
                    'success': True,
                    'analysis': analysis,
                    'grammar_score': analysis.get('grammar_score', 0),
                    'raw_response': response_text[:10000],  # Store first 10KB
                    'response_time_ms': response_time_ms,
                    'token_usage': token_usage,
                    'attempt': attempt
                }
                
            except Exception as e:
                last_error = str(e)
                print(f"Gemini API attempt {attempt} failed: {last_error}")
                
                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)  # Exponential backoff
        
        # All retries failed - use fallback
        print(f"Gemini AI failed after {self.max_retries} attempts. Using fallback checker.")
        fallback = FallbackChecker()
        fallback_results = fallback.check_grammar(text)
        
        return {
            'success': False,
            'analysis': fallback_results,
            'grammar_score': fallback_results.get('grammar_score', 50),
            'error': last_error,
            'fallback_used': True,
            'response_time_ms': int((time.time() - start_time) * 1000),
            'attempt': attempt
        }
    
    def _build_analysis_prompt(self, text: str, validation_results: Dict = None) -> str:
        """Build structured prompt for Gemini"""
        prompt = f"""You are an expert academic report analyzer specializing in Anna University project report standards.

Analyze the following project report and provide a detailed assessment.

REPORT TEXT (first 15000 characters):
{text[:15000]}

ANALYSIS REQUIREMENTS:
1. Grammar and Language Quality
   - Identify grammatical errors
   - Check for academic tone and clarity
   - Assess sentence structure

2. Structural Issues
   - Verify presence of required sections
   - Check section ordering

3. Formatting Violations
   - Font usage
   - Line spacing
   - Reference formatting

REQUIRED OUTPUT FORMAT (JSON):
{{
  "grammar_errors": [
    {{
      "line": <line_number>,
      "error": "<description>",
      "suggestion": "<correction>",
      "severity": "low|medium|high|critical"
    }}
  ],
  "structural_issues": [],
  "formatting_violations": [],
  "suggestions": [],
  "compliance_score": <0-100>,
  "grammar_score": <0-100>,
  "formatting_score": <0-100>
}}

Provide ONLY the JSON output, no additional text."""
        
        return prompt
    
    def chat(self, message: str, context: Optional[str] = None) -> tuple:
        """
        Chat with Gemini AI
        
        Returns:
            Tuple of (response_text, error_message)
        """
        try:
            prompt = message
            if context:
                prompt = f"Context: {context}\n\nUser Question: {message}"
            
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'max_output_tokens': 1024,
                }
            )
            
            if response and response.text:
                return response.text, None
            else:
                return None, "No response from AI"
                
        except Exception as e:
            return None, f"Chat error: {str(e)}"
