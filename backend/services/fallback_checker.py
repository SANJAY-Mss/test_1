"""
Fallback grammar checker for when Gemini AI fails
Uses regex-based pattern matching for basic grammar issues
"""
import re
from typing import Dict, List, Any


class FallbackChecker:
    """Simple regex-based grammar checker as fallback"""
    
    def __init__(self):
        # Common grammar patterns
        self.patterns = {
            'double_space': (r'\s{2,}', 'Multiple consecutive spaces'),
            'missing_period': (r'[a-z]\n[A-Z]', 'Possible missing period at end of sentence'),
            'repeated_words': (r'\b(\w+)\s+\1\b', 'Repeated word'),
            'lowercase_start': (r'\.\s+[a-z]', 'Sentence starts with lowercase'),
            'missing_comma': (r'\b(however|therefore|moreover|furthermore|nevertheless)\s+[a-z]', 'Missing comma after transition word'),
        }
    
    def check_grammar(self, text: str) -> Dict[str, Any]:
        """
        Perform basic grammar checking
        
        Args:
            text: Text to check
        
        Returns:
            Dictionary with grammar issues and score
        """
        issues = []
        total_checks = len(self.patterns)
        issues_found = 0
        
        for pattern_name, (pattern, description) in self.patterns.items():
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            
            if matches:
                issues_found += len(matches)
                for match in matches[:5]:  # Limit to 5 examples per pattern
                    issues.append({
                        'type': pattern_name,
                        'description': description,
                        'position': match.start(),
                        'text': match.group()[:50]  # First 50 chars
                    })
        
        # Calculate simple score (100 - issues per 1000 words)
        word_count = len(text.split())
        issues_per_1000 = (issues_found / max(word_count, 1)) * 1000
        grammar_score = max(0, min(100, 100 - int(issues_per_1000 * 5)))
        
        return {
            'grammar_score': grammar_score,
            'issues': issues[:20],  # Return max 20 issues
            'total_issues': issues_found,
            'word_count': word_count,
            'fallback_used': True,
            'note': 'Basic grammar check only. For detailed analysis, Gemini AI is required.'
        }
