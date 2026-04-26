"""Report Generator Module - Create analysis reports"""

class ReportGenerator:
    @staticmethod
    def generate_report(scores, found_skills, missing_skills, feedback):
        """
        Generate complete analysis report
        
        Args:
            scores: Score dictionary from scorer
            found_skills: List of found skills
            missing_skills: List of missing skills
            feedback: Feedback dictionary
            
        Returns:
            dict: Complete report
        """
        
        report = {
            'score': scores['total_score'],
            'format_score': scores['format_score'],
            'content_score': scores['content_score'],
            'skills_match_score': scores['skills_match_score'],
            'requirements_match': scores['requirements_match'],
            
            'skills_found': found_skills,
            'missing_skills': missing_skills,
            
            'strengths': feedback['strengths'],
            'weaknesses': feedback['weaknesses'],
            'suggestions': feedback['suggestions'],
            
            'total_words': 0,  # Will be set from PDF parser
            'total_pages': 0,  # Will be set from PDF parser
        }
        
        return report
