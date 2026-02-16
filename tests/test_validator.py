"""
Anna University validator tests
"""
import pytest
from backend.validators.anna_university_validator import AnnaUniversityValidator


class TestAnnaUniversityValidator:
    """Test Anna University validation rules"""
    
    def test_validate_title_page(self):
        """Test title page validation"""
        validator = AnnaUniversityValidator()
        
        # Valid title page
        valid_text = """
        PROJECT REPORT
        ANNA UNIVERSITY
        DEPARTMENT OF COMPUTER SCIENCE
        """
        errors = validator.validate_title_page(valid_text)
        assert len(errors) == 0
        
        # Missing university name
        invalid_text = """
        PROJECT REPORT
        DEPARTMENT OF COMPUTER SCIENCE
        """
        errors = validator.validate_title_page(invalid_text)
        assert len(errors) > 0
        assert any('anna university' in e['description'].lower() for e in errors)
    
    def test_validate_abstract(self):
        """Test abstract validation"""
        validator = AnnaUniversityValidator()
        
        # Valid abstract (150-300 words)
        valid_abstract = ' '.join(['word'] * 200)
        errors = validator.validate_abstract(valid_abstract)
        assert len(errors) == 0
        
        # Too short
        short_abstract = ' '.join(['word'] * 50)
        errors = validator.validate_abstract(short_abstract)
        assert len(errors) > 0
        assert any('word count' in e['description'].lower() for e in errors)
        
        # Too long
        long_abstract = ' '.join(['word'] * 400)
        errors = validator.validate_abstract(long_abstract)
        assert len(errors) > 0
    
    def test_validate_chapter_structure(self):
        """Test chapter structure validation"""
        validator = AnnaUniversityValidator()
        
        # Valid structure
        valid_chapters = [
            'INTRODUCTION',
            'LITERATURE SURVEY',
            'SYSTEM ANALYSIS',
            'SYSTEM DESIGN',
            'IMPLEMENTATION',
            'TESTING',
            'CONCLUSION'
        ]
        errors = validator.validate_chapter_structure(valid_chapters)
        assert len(errors) == 0
        
        # Missing required chapter
        invalid_chapters = [
            'INTRODUCTION',
            'IMPLEMENTATION',
            'CONCLUSION'
        ]
        errors = validator.validate_chapter_structure(invalid_chapters)
        assert len(errors) > 0
        assert any('literature survey' in e['description'].lower() for e in errors)
    
    def test_validate_references(self):
        """Test references validation"""
        validator = AnnaUniversityValidator()
        
        # Valid references (minimum 10)
        valid_refs = [f'Reference {i}' for i in range(12)]
        errors = validator.validate_references(valid_refs)
        assert len(errors) == 0
        
        # Too few references
        invalid_refs = [f'Reference {i}' for i in range(5)]
        errors = validator.validate_references(invalid_refs)
        assert len(errors) > 0
        assert any('minimum' in e['description'].lower() for e in errors)
    
    def test_validate_page_margins(self):
        """Test page margin validation"""
        validator = AnnaUniversityValidator()
        
        # Valid margins
        valid_margins = {
            'top': 1.0,
            'bottom': 1.0,
            'left': 1.5,
            'right': 1.0
        }
        errors = validator.validate_page_margins(valid_margins)
        assert len(errors) == 0
        
        # Invalid left margin
        invalid_margins = {
            'top': 1.0,
            'bottom': 1.0,
            'left': 0.5,  # Should be 1.5
            'right': 1.0
        }
        errors = validator.validate_page_margins(invalid_margins)
        assert len(errors) > 0
        assert any('left margin' in e['description'].lower() for e in errors)
    
    def test_validate_font_requirements(self):
        """Test font validation"""
        validator = AnnaUniversityValidator()
        
        # Valid font
        errors = validator.validate_font('Times New Roman', 12)
        assert len(errors) == 0
        
        # Invalid font
        errors = validator.validate_font('Comic Sans', 12)
        assert len(errors) > 0
        
        # Invalid size
        errors = validator.validate_font('Times New Roman', 10)
        assert len(errors) > 0
    
    def test_validate_line_spacing(self):
        """Test line spacing validation"""
        validator = AnnaUniversityValidator()
        
        # Valid spacing (1.5)
        errors = validator.validate_line_spacing(1.5)
        assert len(errors) == 0
        
        # Invalid spacing
        errors = validator.validate_line_spacing(1.0)
        assert len(errors) > 0
        assert any('1.5' in e['description'] for e in errors)
