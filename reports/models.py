from django.db import models
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from resumes.models import Resume
import json

class SkillReference(models.Model):
    CATEGORY_CHOICES = [
        ('programming', 'Programming Languages'),
        ('frameworks', 'Web Frameworks'),
        ('databases', 'Databases'),
        ('cloud', 'Cloud Platforms'),
        ('devops', 'DevOps Tools'),
        ('data_science', 'Data Science'),
        ('soft_skills', 'Soft Skills'),
        ('tools', 'Tools & Platforms'),
    ]

    skill_name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    weight = models.FloatField(default=1.0)  # Importance weight for scoring
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.skill_name} ({self.category})"

    class Meta:
        verbose_name = "Skill Reference"
        verbose_name_plural = "Skill References"
        ordering = ['category', 'skill_name']


class Report(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name='report')
    
    # Scores
    ats_score = models.IntegerField(default=0)  # 0-100
    format_score = models.IntegerField(default=0)  # 0-100
    content_score = models.IntegerField(default=0)  # 0-100
    
    # Skills (stored as JSON)
    skills_found = models.JSONField(default=list)  # List of skills found
    missing_skills = models.JSONField(default=list)  # List of missing skills
    
    # Feedback
    strengths = models.JSONField(default=list)  # Resume strengths
    weaknesses = models.JSONField(default=list)  # Resume weaknesses
    suggestions = models.JSONField(default=list)  # Improvement suggestions
    
    # Additional Info
    total_words = models.IntegerField(default=0)
    total_pages = models.IntegerField(default=1)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_starred = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"Report for {self.user.username} - Score: {self.score}"

    @property
    def score(self):
        """Calculate overall compatibility score"""
        return (self.ats_score + self.format_score + self.content_score) // 3
    
    @property
    def level(self):
        """Determine skill level based on score"""
        if self.score >= 80:
            return 'Excellent'
        elif self.score >= 60:
            return 'Good'
        else:
            return 'Potential'

    class Meta:
        verbose_name = "Report"
        verbose_name_plural = "Reports"
        ordering = ['-created_at']

    def send_analysis_email(self):
        """Send analysis complete email to user"""
        if self.email_sent:
            return
        
        subject = f'📊 Your Resume Analysis is Ready! Score: {self.ats_score}/100'
        
        strengths_str = '\n'.join([f"✅ {s}" for s in self.strengths])
        weaknesses_str = '\n'.join([f"⚠️ {w}" for w in self.weaknesses])
        suggestions_str = '\n'.join([f"💡 {s}" for s in self.suggestions])
        skills_str = ', '.join(self.skills_found[:10])
        missing_str = ', '.join(self.missing_skills[:10])
        
        message = f"""
        Hello {self.user.first_name or self.user.username},
        
        Great news! Your resume has been analyzed by our AI system. 🎉
        
        📈 YOUR SCORES:
        • ATS Score: {self.ats_score}/100
        • Format Score: {self.format_score}/100
        • Content Score: {self.content_score}/100
        
        ✨ SKILLS FOUND:
        {skills_str}
        
        ❌ MISSING SKILLS:
        {missing_str}
        
        💪 STRENGTHS:
        {strengths_str}
        
        {weaknesses_str}
        
        💡 SUGGESTIONS FOR IMPROVEMENT:
        {suggestions_str}
        
        📍 View your complete report: {settings.WEBSITE_URL}/reports/{self.id}/
        
        Keep improving! 🚀
        
        Best regards,
        AI Portfolio Reviewer Team
        """
        
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [self.user.email],
                fail_silently=False,
            )
            self.email_sent = True
            self.save()
        except Exception as e:
            print(f"Error sending analysis email to {self.user.email}: {str(e)}")

    def send_thank_you_email(self):
        """Send thank you email to user"""
        subject = '🙏 Thank You for Using AI Portfolio Reviewer!'
        message = f"""
        Hello {self.user.first_name or self.user.username},
        
        Thank you for using AI Portfolio Reviewer! We're thrilled to help you improve your resume. 🌟
        
        📌 QUICK STATS:
        • Your current ATS score: {self.ats_score}/100
        • Skills identified: {len(self.skills_found)}
        • Improvement areas: {len(self.weaknesses)}
        
        🎯 NEXT STEPS:
        1. Review the feedback we provided
        2. Make changes to your resume based on suggestions
        3. Re-upload and analyze again to track improvement
        4. Share with your connections (coming soon!)
        
        💬 FEEDBACK:
        We'd love to hear from you! Reply to this email with suggestions or feedback.
        
        Happy improving! 🚀
        
        Best regards,
        AI Portfolio Reviewer Team
        """
        
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [self.user.email],
                fail_silently=False,
            )
        except Exception as e:
            print(f"Error sending thank you email to {self.user.email}: {str(e)}")
