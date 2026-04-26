import requests
import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.conf import settings
from .models import Resume
from .forms import ResumeUploadForm
from users.models import UserActivity
import os


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def upload_resume(request):
    """Upload resume and send to Flask API for analysis"""
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            plan = form.save(commit=False)
            resume = Resume.objects.create(
                user=request.user,
                resume_file=request.FILES['resume_file'],
                job_role=form.cleaned_data['job_role'],
                job_description=form.cleaned_data['job_description'],
                status='pending'
            )
            
            # Log activity
            UserActivity.objects.create(
                user=request.user,
                action='RESUME_UPLOAD',
                description=f'User uploaded resume for {resume.job_role}'
            )
            
            # Extract text and send to Flask API
            try:
                resume_text = extract_resume_text(resume.resume_file.path)
                
                # Call Flask API
                analysis_result = call_flask_api(
                    resume_text=resume_text,
                    job_description=resume.job_description,
                    job_role=resume.job_role
                )
                
                if analysis_result:
                    # Create report
                    from reports.models import Report
                    report = Report.objects.create(
                        user=request.user,
                        resume=resume,
                        ats_score=analysis_result.get('score', 0),
                        skills_found=json.dumps(analysis_result.get('skills_found', [])),
                        missing_skills=json.dumps(analysis_result.get('missing_skills', [])),
                        suggestions=json.dumps(analysis_result.get('suggestions', [])),
                        strengths=json.dumps(analysis_result.get('strengths', [])),
                    )
                    
                    resume.status = 'completed'
                    resume.save()
                    
                    # Send analysis complete email
                    from users.views import send_notification_email
                    context = {
                        'user': request.user,
                        'score': report.ats_score,
                        'job_role': resume.job_role,
                        'report_url': f"{settings.SITE_URL}/reports/{report.id}/",
                    }
                    send_notification_email(
                        request.user,
                        'Your Resume Analysis is Ready!',
                        'users/emails/analysis_complete_email.html',
                        context
                    )
                    
                    return redirect('view_report', report_id=report.id)
                else:
                    resume.status = 'error'
                    resume.save()
                    form.add_error(None, 'Error analyzing resume. Please try again.')
            except Exception as e:
                resume.status = 'error'
                resume.save()
                form.add_error(None, f'Error: {str(e)}')
        
        context = {'form': form}
        return render(request, 'resumes/upload.html', context)
    else:
        form = ResumeUploadForm()
    
    return render(request, 'resumes/upload.html', {'form': form})


def extract_resume_text(file_path):
    """Extract text from PDF using PyPDF2"""
    try:
        import PyPDF2
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ''
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        raise Exception(f'Error extracting text: {str(e)}')


def call_flask_api(resume_text, job_description='', job_role=''):
    """Call Flask API for analysis"""
    try:
        flask_url = settings.FLASK_API_URL + '/api/analyze'
        payload = {
            'resume_text': resume_text,
            'job_description': job_description,
            'job_role': job_role,
        }
        
        response = requests.post(flask_url, json=payload, timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f'Flask API error: {response.text}')
    except Exception as e:
        raise Exception(f'Error calling Flask API: {str(e)}')


@login_required(login_url='login')
def resume_list(request):
    """List all resumes uploaded by user"""
    resumes = Resume.objects.filter(user=request.user).order_by('-created_at')
    context = {'resumes': resumes}
    return render(request, 'resumes/list.html', context)


@login_required(login_url='login')
def resume_detail(request, resume_id):
    """View resume detail"""
    resume = Resume.objects.get(id=resume_id, user=request.user)
    context = {'resume': resume}
    return render(request, 'resumes/detail.html', context)
