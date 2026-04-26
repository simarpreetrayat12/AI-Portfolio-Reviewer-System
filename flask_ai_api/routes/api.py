from flask import Blueprint, request, jsonify
import logging
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from modules.pdf_parser import PDFParser
    from modules.skill_extractor import SkillExtractor
    from modules.scorer import ResumeScorer
    from modules.report_generator import ReportGenerator
except ImportError as e:
    print(f"Warning: Could not import analysis modules: {e}")
    PDFParser = None
    SkillExtractor = None
    ResumeScorer = None
    ReportGenerator = None

logger = logging.getLogger(__name__)

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Initialize modules only if they're available
pdf_parser = PDFParser() if PDFParser else None
skill_extractor = SkillExtractor() if SkillExtractor else None
scorer = ResumeScorer() if ResumeScorer else None
report_generator = ReportGenerator() if ReportGenerator else None

# Common skills database for analysis
COMMON_SKILLS = {
    'programming': ['Python', 'Java', 'JavaScript', 'C++', 'C#', 'Ruby', 'PHP', 'Go', 'Rust', 'TypeScript'],
    'web': ['HTML', 'CSS', 'React', 'Angular', 'Vue', 'Django', 'Flask', 'FastAPI', 'Express', 'Node.js'],
    'databases': ['SQL', 'MongoDB', 'PostgreSQL', 'MySQL', 'Redis', 'Elasticsearch', 'DynamoDB'],
    'cloud': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Lambda', 'CloudFront'],
    'tools': ['Git', 'Docker', 'Linux', 'REST API', 'GraphQL', 'Microservices', 'CI/CD'],
}


def extract_skills_basic(text):
    """Basic skill extraction from resume text"""
    text_lower = text.lower()
    found = []
    for category, skills in COMMON_SKILLS.items():
        for skill in skills:
            if skill.lower() in text_lower:
                found.append(skill)
    return list(set(found))


def calculate_basic_score(text):
    """Calculate basic resume score based on content analysis"""
    text_lower = text.lower()
    score_components = {
        'ats_score': 50,
        'format_score': 50,
        'content_score': 50,
    }
    
    # ATS Score - based on keywords and structure
    if any(keyword in text_lower for keyword in ['skills', 'experience', 'education', 'projects']):
        score_components['ats_score'] += 15
    if len(text.split()) > 100:
        score_components['ats_score'] += 10
    if any(keyword in text_lower for keyword in ['achievement', 'accomplished', 'led', 'managed']):
        score_components['ats_score'] += 10
    
    # Format Score - based on length and structure
    lines = len(text.split('\n'))
    if 10 < lines < 100:
        score_components['format_score'] += 20
    if any(keyword in text_lower for keyword in ['contact', 'phone', 'email', 'linkedin']):
        score_components['format_score'] += 10
    
    # Content Score - based on skills and experience
    skills_found = extract_skills_basic(text)
    score_components['content_score'] += min(len(skills_found) * 3, 30)
    if any(keyword in text_lower for keyword in ['years', 'year experience', 'experienced']):
        score_components['content_score'] += 10
    
    return {
        'ats_score': min(100, score_components['ats_score']),
        'format_score': min(100, score_components['format_score']),
        'content_score': min(100, score_components['content_score']),
    }


@api_bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Flask AI API is running',
    }), 200


@api_bp.route('/analyze', methods=['POST'])
def analyze():
    """Main resume analysis endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'resume_text' not in data:
            return jsonify({'error': 'resume_text is required'}), 400
        
        resume_text = data.get('resume_text', '')
        job_description = data.get('job_description', '')
        job_role = data.get('job_role', 'General')
        
        # Validate input
        if not resume_text or len(resume_text.strip()) == 0:
            return jsonify({'error': 'Resume text cannot be empty'}), 400
        
        logger.info(f"Analyzing resume for role: {job_role}")
        
        # Extract skills
        skills_found = extract_skills_basic(resume_text)
        ideal_skills = extract_skills_basic(job_description) if job_description else []
        
        # Calculate missing skills
        missing_skills = [s for s in ideal_skills if s not in skills_found]
        
        # Calculate scores
        score_data = calculate_basic_score(resume_text)
        
        # Generate basic suggestions
        suggestions = []
        if len(skills_found) < 5:
            suggestions.append(f"Add more technical skills to your resume (currently showing {len(skills_found)})")
        if job_description and not missing_skills:
            suggestions.append("Great! You have all the skills mentioned in the job description")
        elif missing_skills:
            suggestions.append(f"Consider learning or highlighting: {', '.join(missing_skills[:3])}")
        if 'achievement' not in resume_text.lower() and 'accomplished' not in resume_text.lower():
            suggestions.append("Use action verbs like 'achieved', 'led', 'managed' to highlight accomplishments")
        if 'linked' not in resume_text.lower():
            suggestions.append("Include your LinkedIn profile URL for better discoverability")
        
        # Generate basic strengths
        strengths = []
        if len(skills_found) > 0:
            strengths.append(f"Strong technical skills: {', '.join(skills_found[:5])}")
        if any(word in resume_text.lower() for word in ['management', 'leadership', 'team']):
            strengths.append("Leadership and teamwork experience demonstrated")
        if any(word in resume_text.lower() for word in ['project', 'delivered', 'implemented']):
            strengths.append("Project delivery and implementation experience")
        if len(resume_text.split()) > 300:
            strengths.append("Comprehensive resume with detailed experience")
        
        # Generate weaknesses
        weaknesses = []
        if len(skills_found) < 3:
            weaknesses.append("Limited technical skills mentioned - consider adding more specifics")
        if 'education' not in resume_text.lower():
            weaknesses.append("Education section not clearly visible")
        if len(resume_text) < 500:
            weaknesses.append("Resume might be too brief - consider adding more detail")
        if score_data['format_score'] < 60:
            weaknesses.append("Consider improving resume formatting and structure")
        
        response = {
            'success': True,
            'score': score_data['ats_score'],  # Main overall score
            'score_breakdown': {
                'ats_score': score_data['ats_score'],
                'format_score': score_data['format_score'],
                'content_score': score_data['content_score'],
                'breakdown': {
                    'ats': f"{score_data['ats_score']}/100",
                    'format': f"{score_data['format_score']}/100",
                    'content': f"{score_data['content_score']}/100",
                }
            },
            'skills_found': skills_found,
            'missing_skills': missing_skills,
            'suggestions': suggestions[:5],  # Limit to 5 suggestions
            'strengths': strengths,
            'weaknesses': weaknesses,
            'ideal_skills': ideal_skills,
            'total_skills_found': len(skills_found),
            'match_percentage': (len(set(ideal_skills) & set(skills_found)) / len(set(ideal_skills)) * 100) if ideal_skills else 0,
            'roadmap': [
                {'title': 'Week 1-2: Strengthen Fundamentals', 'description': 'Focus on core skills listed in the job description'},
                {'title': 'Week 3-4: Build Projects', 'description': 'Create projects that showcase the skills you\'re developing'},
                {'title': 'Week 5-6: Polish Resume', 'description': 'Update your resume with new projects and achievements'},
                {'title': 'Week 7+: Apply & Interview', 'description': 'Start applying to positions matching your target role'},
            ]
        }
        
        logger.info(f"Analysis complete. Score: {score_data['ats_score']} | Skills: {len(skills_found)}")
        return jsonify(response), 200
    
    except Exception as e:
        logger.error(f"Error in analyze: {str(e)}")
        return jsonify({'error': str(e), 'success': False}), 500


@api_bp.route('/extract-skills', methods=['POST'])
def extract_skills():
    """Extract skills from text"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'text is required'}), 400
        
        skills = skill_extractor.extract_skills(text)
        return jsonify({
            'skills': list(set(skills)),
            'count': len(set(skills)),
        }), 200
    
    except Exception as e:
        logger.error(f"Error extracting skills: {str(e)}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/test', methods=['GET'])
def test():
    """Test endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Flask API is working correctly',
    }), 200
