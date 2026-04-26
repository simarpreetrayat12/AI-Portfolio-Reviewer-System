"""Skill Extractor Module - Extract technical skills from resume text"""

import re
from utils.constants import SKILL_KEYWORDS

class SkillExtractor:
    def __init__(self):
        self.skills = SKILL_KEYWORDS
    
    def extract_skills(self, text):
        """
        Extract skills from resume text
        
        Args:
            text: Resume text
            
        Returns:
            dict: {
                'found_skills': [list of found skills],
                'skill_categories': {category: [skills]},
                'skill_count': total number of unique skills found
            }
        """
        text_lower = text.lower()
        found_skills = set()
        skill_categories = {}
        
        # Search for each skill in the text
        for category, skills_list in self.skills.items():
            skill_categories[category] = []
            for skill in skills_list:
                # Use word boundary to match whole words only
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text_lower):
                    found_skills.add(skill)
                    skill_categories[category].append(skill)
        
        # Remove empty categories
        skill_categories = {k: v for k, v in skill_categories.items() if v}
        
        return {
            'found_skills': sorted(list(found_skills)),
            'skill_categories': skill_categories,
            'skill_count': len(found_skills)
        }
    
    def get_missing_skills(self, found_skills, required_skills=None):
        """
        Get missing skills based on found skills
        
        Args:
            found_skills: List of skills found in resume
            required_skills: Optional list of required skills
            
        Returns:
            list: Missing skills
        """
        if required_skills is None:
            # Get common required skills
            required_skills = [
                'Python', 'JavaScript', 'Django', 'React', 'SQL',
                'Git', 'Docker', 'AWS', 'Linux', 'REST API',
                'Testing', 'Documentation'
            ]
        
        found_lower = [s.lower() for s in found_skills]
        missing = []
        
        for skill in required_skills:
            if skill.lower() not in found_lower:
                missing.append(skill)
        
        return missing
