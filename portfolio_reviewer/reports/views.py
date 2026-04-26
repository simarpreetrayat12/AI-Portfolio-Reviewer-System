import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Report, SkillReference
from users.models import UserActivity
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from io import BytesIO


@login_required(login_url='login')
def view_report(request, report_id):
    """View detailed analysis report"""
    report = get_object_or_404(Report, id=report_id, user=request.user)
    
    # Parse JSON fields
    skills_found = json.loads(report.skills_found) if report.skills_found else []
    missing_skills = json.loads(report.missing_skills) if report.missing_skills else []
    suggestions = json.loads(report.suggestions) if report.suggestions else []
    strengths = json.loads(report.strengths) if report.strengths else []
    
    # Get score color
    score = report.ats_score
    if score >= 80:
        score_color = 'success'
    elif score >= 60:
        score_color = 'warning'
    else:
        score_color = 'danger'
    
    context = {
        'report': report,
        'skills_found': skills_found,
        'missing_skills': missing_skills,
        'suggestions': suggestions,
        'strengths': strengths,
        'score_color': score_color,
    }
    
    return render(request, 'reports/view.html', context)


@login_required(login_url='login')
def report_list(request):
    """List all reports for user"""
    reports = Report.objects.filter(user=request.user).order_by('-created_at')
    context = {'reports': reports}
    return render(request, 'reports/list.html', context)


@login_required(login_url='login')
@require_http_methods(["POST"])
def toggle_bookmark(request, report_id):
    """Toggle bookmark for report"""
    report = get_object_or_404(Report, id=report_id, user=request.user)
    report.is_starred = not report.is_starred
    report.save()
    
    UserActivity.objects.create(
        user=request.user,
        action='BOOKMARK_TOGGLE',
        description=f'User toggled bookmark for report {report_id}'
    )
    
    return JsonResponse({'success': True, 'is_starred': report.is_starred})


@login_required(login_url='login')
def download_report(request, report_id):
    """Download report as PDF"""
    report = get_object_or_404(Report, id=report_id, user=request.user)
    
    # Parse JSON fields
    skills_found = json.loads(report.skills_found) if report.skills_found else []
    missing_skills = json.loads(report.missing_skills) if report.missing_skills else []
    suggestions = json.loads(report.suggestions) if report.suggestions else []
    strengths = json.loads(report.strengths) if report.strengths else []
    
    # Create PDF
    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2563EB'),
        spaceAfter=30,
    )
    elements.append(Paragraph('AI Portfolio Reviewer Report', title_style))
    elements.append(Spacer(1, 12))
    
    # User Info
    user_info = [
        ['User Name', f'{report.user.first_name} {report.user.last_name}'],
        ['Job Role', report.resume.job_role],
        ['Analysis Date', report.created_at.strftime('%Y-%m-%d %H:%M')],
    ]
    
    user_table = Table(user_info, colWidths=[150, 300])
    user_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E5E7EB')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(user_table)
    elements.append(Spacer(1, 20))
    
    # ATS Score
    score_style = ParagraphStyle(
        'ScoreStyle',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.HexColor('#10B981'),
    )
    elements.append(Paragraph(f'ATS Score: {report.ats_score}/100', score_style))
    elements.append(Spacer(1, 12))
    
    # Skills Found
    elements.append(Paragraph('Skills Found', styles['Heading2']))
    skills_table = Table([[', '.join([str(s) for s in skills_found[:10]])]])
    elements.append(skills_table)
    elements.append(Spacer(1, 12))
    
    # Missing Skills
    if missing_skills:
        elements.append(Paragraph('Skills to Add', styles['Heading2']))
        missing_table = Table([[', '.join([str(s) for s in missing_skills[:5]])]])
        elements.append(missing_table)
        elements.append(Spacer(1, 12))
    
    # Suggestions
    if suggestions:
        elements.append(Paragraph('Suggestions for Improvement', styles['Heading2']))
        for i, suggestion in enumerate(suggestions[:5], 1):
            elements.append(Paragraph(f'{i}. {suggestion}', styles['BodyText']))
        elements.append(Spacer(1, 12))
    
    # Build PDF
    pdf.build(elements)
    buffer.seek(0)
    
    # Prepare response
    filename = f'Resume_Report_{report.id}.pdf'
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Log activity
    UserActivity.objects.create(
        user=request.user,
        action='REPORT_DOWNLOAD',
        description=f'User downloaded PDF report {report_id}'
    )
    
    return response


@login_required(login_url='login')
@require_http_methods(["POST"])
def delete_report(request, report_id):
    """Delete report"""
    report = get_object_or_404(Report, id=report_id, user=request.user)
    
    UserActivity.objects.create(
        user=request.user,
        action='REPORT_DELETE',
        description=f'User deleted report {report_id}'
    )
    
    report.delete()
    return redirect('report_list')


def get_skill_stats(request):
    """Get skill statistics for user"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    reports = Report.objects.filter(user=request.user)
    
    all_skills = {}
    for report in reports:
        skills = json.loads(report.skills_found) if report.skills_found else []
        for skill in skills:
            all_skills[skill] = all_skills.get(skill, 0) + 1
    
    # Sort by frequency
    sorted_skills = sorted(all_skills.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return JsonResponse({
        'skills': [{'name': s[0], 'count': s[1]} for s in sorted_skills],
        'total_reports': reports.count(),
    })
