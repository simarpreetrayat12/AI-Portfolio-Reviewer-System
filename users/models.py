from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    github = models.URLField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class UserActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=50, choices=[
        ('register', 'Registration'),
        ('login', 'Login'),
        ('upload', 'Resume Upload'),
        ('analysis', 'Analysis Completed'),
        ('report_view', 'Report View'),
    ])
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"

    class Meta:
        verbose_name = "User Activity"
        verbose_name_plural = "User Activities"
        ordering = ['-timestamp']


# Signal to create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
        # Send welcome email
        send_welcome_email(instance)
        # Log activity
        UserActivity.objects.create(
            user=instance,
            activity_type='register',
            details=f"User {instance.username} registered"
        )


def send_welcome_email(user):
    """Send welcome email to new user"""
    subject = '👋 Welcome to AI Portfolio Reviewer!'
    message = f"""
    Hello {user.first_name or user.username},
    
    Welcome to AI Portfolio Reviewer! 🎉
    
    We're excited to have you on board. Here's what you can do:
    
    ✅ Upload your resume (PDF format)
    ✅ Get AI-powered analysis with an ATS score
    ✅ Receive feedback on your skills and gaps
    ✅ Get personalized suggestions for improvement
    
    Ready to get started? Visit: {settings.WEBSITE_URL}/resumes/upload/
    
    Happy reviewing! 🚀
    
    Best regards,
    AI Portfolio Reviewer Team
    """
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Error sending welcome email to {user.email}: {str(e)}")
