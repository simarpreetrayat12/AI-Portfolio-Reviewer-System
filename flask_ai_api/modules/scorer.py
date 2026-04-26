"""Scoring Module - Calculate ATS and content scores"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ResumeScorer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
    
    def calculate_ats_score(self, resume_text, job_description='', job_role=''):
        """
        Calculate overall ATS score (0-100)
        
        Scoring breakdown:
        - Format Score (30%): Proper formatting, structure
        - Skills Match (40%): Matching skills with job description
        - Content Quality (20%): Length, keywords, clarity
        - Job Requirements Match (10%): Role-specific requirements
        
        Args:
            resume_text: Resume content
            job_description: Job description (optional)
            job_role: Job role (optional)
            
        Returns:
            dict: {
                'total_score': 0-100,
                'format_score': 0-100,
                'content_score': 0-100,
                'skills_match_score': 0-100,
                'requirements_match': 0-100,
                'breakdown': {...}
            }
        """
        
        # Calculate individual scores
        format_score = self._calculate_format_score(resume_text)
        content_score = self._calculate_content_score(resume_text)
        skills_match = self._calculate_skills_match(resume_text, job_description, job_role)
        requirements_match = self._calculate_requirements_match(resume_text, job_description)
        
        # Calculate weighted total
        total_score = int(
            (format_score * 0.30) +
            (skills_match * 0.40) +
            (content_score * 0.20) +
            (requirements_match * 0.10)
        )
        
        return {
            'total_score': min(100, max(0, total_score)),
            'format_score': format_score,
            'content_score': content_score,
            'skills_match_score': skills_match,
            'requirements_match': requirements_match,
            'breakdown': {
                'format': '30%',
                'skills_match': '40%',
                'content': '20%',
                'requirements': '10%'
            }
        }
    
    def _calculate_format_score(self, text):
        """Calculate formatting score based on structure"""
        score = 50  # Base score
        
        # Check for common resume sections
        sections = ['experience', 'education', 'skills', 'projects', 'certification']
        found_sections = 0
        
        for section in sections:
            if re.search(r'\b' + section + r'\b', text.lower()):
                found_sections += 1
        
        score += (found_sections / len(sections)) * 30
        
        # Check for contact info (email, phone)
        if re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text):
            score += 10
        if re.search(r'\+?[\d\-\(\)]{7,}', text):
            score += 5
        
        return min(100, score)
    
    def _calculate_content_score(self, text):
        """Calculate content quality score"""
        words = text.split()
        word_count = len(words)
        
        score = 50  # Base score
        
        # Word count scoring (300-1000 words is optimal)
        if 300 <= word_count <= 1000:
            score += 30
        elif 1000 < word_count <= 2000:
            score += 20
        elif word_count > 2000:
            score += 10
        elif word_count < 300:
            score += 0
        
        # Check for action verbs
        action_verbs = ['achieved', 'managed', 'developed', 'improved', 'led', 'designed',
                       'implemented', 'created', 'increased', 'delivered', 'built', 'initiated']
        action_count = sum(1 for verb in action_verbs if verb in text.lower())
        score += min(20, action_count * 2)
        
        return min(100, score)
    
    def _calculate_skills_match(self, resume_text, job_description='', job_role=''):
        """Calculate skills matching score"""
        if not job_description and not job_role:
            return 50  # Default score if no job description
        
        try:
            combined_job = (job_description or '') + ' ' + (job_role or '')
            
            # Use TF-IDF for similarity
            texts = [resume_text, combined_job]
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return int(similarity * 100)
        except:
            return 50
    
    def _calculate_requirements_match(self, resume_text, job_description=''):
        """Calculate match with specific job requirements"""
        if not job_description:
            return 50
        
        score = 50  # Base score
        
        # Extract requirements (keywords starting with hyphen or bullet)
        requirements = re.findall(r'[-•]\s+(.+?)(?=[-•]|$)', job_description)
        
        matched_requirements = 0
        for req in requirements:
            # Simplified check - look for key terms
            key_terms = req.split()[:3]  # Take first 3 words
            if any(term in resume_text.lower() for term in key_terms):
                matched_requirements += 1
        
        if requirements:
            score += (matched_requirements / len(requirements)) * 50
        
        return min(100, score)
    
    def get_feedback(self, scores, found_skills, missing_skills):
        """Generate feedback based on scores"""
        strengths = []
        weaknesses = []
        suggestions = []
        
        # Analyze scores
        if scores['format_score'] >= 80:
            strengths.append("Well-formatted resume with clear sections")
        else:
            weaknesses.append("Resume formatting could be improved")
            suggestions.append("Use clear section headers and consistent formatting")
        
        if scores['content_score'] >= 75:
            strengths.append("Good content quality with relevant details")
        else:
            weaknesses.append("Content could be more detailed and specific")
            suggestions.append("Add more action verbs and quantifiable achievements")
        
        if scores['skills_match_score'] >= 70:
            strengths.append("Skills well-aligned with job requirements")
        else:
            weaknesses.append("Some skills gaps compared to job requirements")
            suggestions.append(f"Consider learning: {', '.join(missing_skills[:3])}")
        
        if scores['total_score'] >= 80:
            strengths.append("Strong overall resume profile")
        else:
            weaknesses.append("Room for improvement in overall profile")
        
        return {
            'strengths': strengths,
            'weaknesses': weaknesses,
            'suggestions': suggestions
        }
