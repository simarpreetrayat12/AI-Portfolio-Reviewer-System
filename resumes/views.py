from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db import models
import requests
from django.conf import settings
from .models import Resume
from .forms import ResumeUploadForm
from users.models import UserActivity
from reports.models import Report

@login_required(login_url='users:login')
def dashboard(request):
    """User dashboard with recent resumes and reports"""
    user_resumes = request.user.resumes.all()[:5]
    user_reports = request.user.reports.all()[:5]
    latest_report = request.user.reports.first()
    stats = {
        'total_resumes': request.user.resumes.count(),
        'total_reports': request.user.reports.count(),
        'avg_score': request.user.reports.aggregate(avg_score=models.Avg('ats_score'))['avg_score'] or 0,
    }
    
    context = {
        'resumes': user_resumes,
        'reports': user_reports,
        'latest_report': latest_report,
        'stats': stats,
    }
    
    return render(request, 'resumes/dashboard.html', context)


@login_required(login_url='users:login')
@require_http_methods(["GET", "POST"])
def upload_resume(request):
    """Handle resume upload"""
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.status = 'pending'
            resume.original_filename = request.FILES['file'].name
            resume.job_role = form.cleaned_data.get('job_role', 'Not specified')
            resume.save()
            
            # Log activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='upload',
                details=f"Uploaded {resume.original_filename} for {resume.job_role}"
            )
            
            messages.success(request, '✅ Resume uploaded successfully! Analyzing...')
            
            # Send to Flask API for analysis
            try:
                analyze_resume(resume.id)
            except Exception as e:
                messages.warning(request, f"⚠️ Analysis in progress. Error details: {str(e)}")
            
            return redirect('resumes:dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ResumeUploadForm()
    
    return render(request, 'resumes/upload.html', {'form': form})


@login_required(login_url='users:login')
def resume_detail(request, pk):
    """View resume details"""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    
    context = {
        'resume': resume,
    }
    
    return render(request, 'resumes/detail.html', context)


def analyze_resume(resume_id):
    """Send resume to Flask API for analysis"""
    try:
        resume = Resume.objects.get(id=resume_id)
        resume.status = 'analyzing'
        resume.save()
        
        # Read PDF and extract text
        if resume.file:
            from PyPDF2 import PdfReader
            pdf_reader = PdfReader(resume.file)
            text = ''
            for page in pdf_reader.pages:
                text += page.extract_text()
            
            resume.extracted_text = text
            resume.save()
            
            # Send to Flask API
            payload = {
                'resume_text': text,
                'job_description': resume.job_description or '',
                'job_role': resume.job_role or 'General',
            }
            
            response = requests.post(
                f'{settings.FLASK_API_URL}/api/analyze',
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get('success'):
                    # Extract score breakdown
                    breakdown = result.get('score_breakdown', {})
                    ats_score = breakdown.get('ats_score', result.get('score', 0))
                    format_score = breakdown.get('format_score', result.get('score', 0))
                    content_score = breakdown.get('content_score', result.get('score', 0))
                    
                    # Extract skills and feedback
                    skills_found = result.get('skills_found', [])
                    missing_skills = result.get('missing_skills', [])
                    suggestions = result.get('suggestions', [])
                    strengths = result.get('strengths', [])
                    weaknesses = result.get('weaknesses', [])
                    
                    # Create report
                    report = Report.objects.create(
                        user=resume.user,
                        resume=resume,
                        ats_score=ats_score,
                        format_score=format_score,
                        content_score=content_score,
                        skills_found=skills_found,
                        missing_skills=missing_skills,
                        strengths=strengths,
                        weaknesses=weaknesses,
                        suggestions=suggestions,
                        total_words=len(text.split()),
                        total_pages=len(pdf_reader.pages),
                    )
                    
                    # Send email notification
                    try:
                        report.send_analysis_email()
                    except Exception as email_error:
                        print(f"Error sending email: {email_error}")
                    
                    resume.status = 'completed'
                    resume.save()
                    
                    UserActivity.objects.create(
                        user=resume.user,
                        activity_type='analysis',
                        details=f"Analysis completed - Score: {ats_score}"
                    )
                else:
                    resume.status = 'error'
                    resume.error_message = f"Analysis failed: {result.get('error', 'Unknown error')}"
                    resume.save()
            else:
                resume.status = 'error'
                resume.error_message = f"API Error: {response.status_code} - {response.text}"
                resume.save()
    except Exception as e:
        try:
            resume = Resume.objects.get(id=resume_id)
            resume.status = 'error'
            resume.error_message = str(e)
            resume.save()
        except Exception as db_error:
            print(f"Error updating resume: {db_error}")


@login_required(login_url='users:login')
def resume_history(request):
    """View all user resumes"""
    resumes = request.user.resumes.all()
    
    context = {
        'resumes': resumes,
    }
    
    return render(request, 'resumes/history.html', context)


@login_required(login_url='users:login')
def delete_resume(request, pk):
    """Delete a resume"""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    
    if request.method == 'POST':
        filename = resume.original_filename
        resume.delete()
        messages.success(request, f'✅ {filename} deleted successfully.')
        return redirect('resumes:history')
    
    return render(request, 'resumes/confirm_delete.html', {'resume': resume})
