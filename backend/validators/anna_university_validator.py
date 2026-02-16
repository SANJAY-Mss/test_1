import re
from typing import Dict, List, Tuple


class AnnaUniversityValidator:
    """Validator for Anna University project report formatting standards"""
    
    # Required sections in correct order
    REQUIRED_SECTIONS = [
        'cover page',
        'bonafide certificate',
        'abstract',
        'table of contents',
        'list of tables',
        'list of figures',
        'list of symbols',
        'list of abbreviations',
        'chapter',
        'references',
        'appendix'
    ]
    
    # Optional sections
    OPTIONAL_SECTIONS = [
        'acknowledgement',
        'list of symbols',
        'list of abbreviations'
    ]
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate(self, text: str) -> Dict:
        """
        Validate report against Anna University standards
        
        Returns:
            Dictionary with validation results
        """
        self.errors = []
        self.warnings = []
        
        # Run all validations
        self._validate_section_presence(text)
        self._validate_section_order(text)
        self._validate_font_formatting(text)
        self._validate_line_spacing(text)
        self._validate_references(text)
        self._validate_appendix(text)
        self._validate_tables_figures(text)
        
        # Calculate compliance score
        compliance_score = self._calculate_compliance_score()
        
        return {
            'errors': self.errors,
            'warnings': self.warnings,
            'compliance_score': compliance_score,
            'total_issues': len(self.errors) + len(self.warnings)
        }
    
    def _validate_section_presence(self, text: str):
        """Check if all required sections are present"""
        text_lower = text.lower()
        
        missing_sections = []
        for section in self.REQUIRED_SECTIONS:
            if section in self.OPTIONAL_SECTIONS:
                continue
            
            # Check for section presence
            patterns = [
                section,
                section.replace(' ', ''),
                section.replace(' ', '_')
            ]
            
            found = any(pattern in text_lower for pattern in patterns)
            
            if not found and section == 'chapter':
                # Check for chapter 1, chapter 2, etc.
                found = bool(re.search(r'chapter\s+\d+', text_lower))
            
            if not found:
                missing_sections.append(section.title())
        
        if missing_sections:
            self.errors.append({
                'type': 'structural',
                'severity': 'critical',
                'section': 'Document Structure',
                'description': f"Missing required sections: {', '.join(missing_sections)}",
                'suggestion': f"Add the following sections: {', '.join(missing_sections)}"
            })
    
    def _validate_section_order(self, text: str):
        """Validate that sections appear in correct order"""
        text_lower = text.lower()
        
        # Find section positions
        section_positions = []
        for section in self.REQUIRED_SECTIONS:
            if section in self.OPTIONAL_SECTIONS:
                continue
            
            # Find first occurrence
            if section == 'chapter':
                match = re.search(r'chapter\s+1', text_lower)
            else:
                match = re.search(re.escape(section), text_lower)
            
            if match:
                section_positions.append((section, match.start()))
        
        # Check if positions are in order
        if len(section_positions) > 1:
            for i in range(len(section_positions) - 1):
                current_section, current_pos = section_positions[i]
                next_section, next_pos = section_positions[i + 1]
                
                if current_pos > next_pos:
                    self.errors.append({
                        'type': 'structural',
                        'severity': 'high',
                        'section': 'Section Order',
                        'description': f"'{current_section.title()}' appears after '{next_section.title()}'",
                        'suggestion': f"Move '{current_section.title()}' before '{next_section.title()}'"
                    })
    
    def _validate_font_formatting(self, text: str):
        """Check for font-related issues (limited in text extraction)"""
        # Note: This is limited when working with extracted text
        # We can only check for consistency indicators
        
        # Check for mixed formatting indicators
        if re.search(r'[A-Z]{10,}', text):  # Long sequences of capitals
            self.warnings.append({
                'type': 'formatting',
                'severity': 'medium',
                'section': 'Font Formatting',
                'description': 'Detected long sequences of capital letters',
                'suggestion': 'Use proper title case. Avoid excessive capitalization.'
            })
    
    def _validate_line_spacing(self, text: str):
        """Check line spacing consistency"""
        lines = text.split('\n')
        
        # Check for excessive blank lines
        consecutive_blanks = 0
        max_consecutive = 0
        
        for line in lines:
            if not line.strip():
                consecutive_blanks += 1
                max_consecutive = max(max_consecutive, consecutive_blanks)
            else:
                consecutive_blanks = 0
        
        if max_consecutive > 3:
            self.warnings.append({
                'type': 'formatting',
                'severity': 'low',
                'section': 'Line Spacing',
                'description': f'Found {max_consecutive} consecutive blank lines',
                'suggestion': 'Maintain consistent spacing. Use 1.5 or double spacing as per guidelines.'
            })
    
    def _validate_references(self, text: str):
        """Validate references section"""
        text_lower = text.lower()
        
        # Find references section
        ref_match = re.search(r'references?\s*\n(.*?)(?:\nappendix|\Z)', text_lower, re.DOTALL)
        
        if ref_match:
            references_text = ref_match.group(1)
            
            # Check for alphabetical order
            # Extract reference entries (lines that start with letters or numbers)
            ref_lines = [line.strip() for line in references_text.split('\n') 
                        if line.strip() and re.match(r'^[\[\d]|^[A-Za-z]', line.strip())]
            
            if len(ref_lines) > 1:
                # Simple alphabetical check
                first_chars = [line[0].lower() for line in ref_lines if line]
                
                is_sorted = all(first_chars[i] <= first_chars[i+1] 
                              for i in range(len(first_chars)-1))
                
                if not is_sorted:
                    self.errors.append({
                        'type': 'formatting',
                        'severity': 'medium',
                        'section': 'References',
                        'description': 'References may not be in alphabetical order',
                        'suggestion': 'Arrange references alphabetically by author surname'
                    })
    
    def _validate_appendix(self, text: str):
        """Validate appendix formatting"""
        text_lower = text.lower()
        
        # Find appendix sections
        appendix_matches = re.findall(r'appendix\s+([a-z0-9]+)', text_lower)
        
        if appendix_matches:
            # Check if using letters (A, B, C) or numbers
            if len(appendix_matches) > 1:
                # Check for consistency
                all_letters = all(match.isalpha() for match in appendix_matches)
                all_numbers = all(match.isdigit() for match in appendix_matches)
                
                if not (all_letters or all_numbers):
                    self.warnings.append({
                        'type': 'formatting',
                        'severity': 'medium',
                        'section': 'Appendix',
                        'description': 'Inconsistent appendix numbering (mixing letters and numbers)',
                        'suggestion': 'Use consistent numbering: either letters (A, B, C) or numbers (1, 2, 3)'
                    })
    
    def _validate_tables_figures(self, text: str):
        """Validate table and figure captions"""
        # Find table references
        table_matches = re.findall(r'table\s+(\d+\.?\d*)', text.lower())
        figure_matches = re.findall(r'figure\s+(\d+\.?\d*)', text.lower())
        
        # Check for sequential numbering
        if table_matches:
            table_numbers = []
            for match in table_matches:
                try:
                    table_numbers.append(float(match))
                except ValueError:
                    pass
            
            if table_numbers:
                # Check if roughly sequential
                table_numbers = sorted(set(table_numbers))
                if len(table_numbers) > 1:
                    gaps = [table_numbers[i+1] - table_numbers[i] 
                           for i in range(len(table_numbers)-1)]
                    if any(gap > 2 for gap in gaps):
                        self.warnings.append({
                            'type': 'formatting',
                            'severity': 'low',
                            'section': 'Tables',
                            'description': 'Table numbering may have gaps',
                            'suggestion': 'Ensure tables are numbered sequentially'
                        })
        
        # Similar check for figures
        if figure_matches:
            figure_numbers = []
            for match in figure_matches:
                try:
                    figure_numbers.append(float(match))
                except ValueError:
                    pass
            
            if figure_numbers:
                figure_numbers = sorted(set(figure_numbers))
                if len(figure_numbers) > 1:
                    gaps = [figure_numbers[i+1] - figure_numbers[i] 
                           for i in range(len(figure_numbers)-1)]
                    if any(gap > 2 for gap in gaps):
                        self.warnings.append({
                            'type': 'formatting',
                            'severity': 'low',
                            'section': 'Figures',
                            'description': 'Figure numbering may have gaps',
                            'suggestion': 'Ensure figures are numbered sequentially'
                        })
    
    def _calculate_compliance_score(self) -> float:
        """Calculate overall compliance score"""
        # Base score
        score = 100.0
        
        # Deduct points for errors
        for error in self.errors:
            severity = error.get('severity', 'medium')
            if severity == 'critical':
                score -= 15
            elif severity == 'high':
                score -= 10
            elif severity == 'medium':
                score -= 5
            else:
                score -= 2
        
        # Deduct points for warnings
        for warning in self.warnings:
            severity = warning.get('severity', 'low')
            if severity == 'high':
                score -= 5
            elif severity == 'medium':
                score -= 3
            else:
                score -= 1
        
        return max(0, min(100, score))
