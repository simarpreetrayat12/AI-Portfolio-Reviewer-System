from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import UserProfile, UserActivity
from .forms import RegisterForm, LoginForm, UserProfileForm
import json


def send_welcome_email(user):
    """Send welcome email to new user"""
    try:
        subject = 'Welcome to AI Portfolio Reviewer!'
        html_message = render_to_string('users/emails/welcome_email.html', {
            'user': user,
            'site_url': settings.SITE_URL,
        })
        send_mail(
            subject,
            '',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=True,
        )
    except Exception as e:
        print(f"Error sending welcome email: {e}")


def send_notification_email(user, subject, template_name, context):
    """Send notification email"""
    try:
        html_message = render_to_string(template_name, context)
        send_mail(
            subject,
            '',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=True,
        )
    except Exception as e:
        print(f"Error sending email: {e}")


@require_http_methods(["GET", "POST"])
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create user profile
            UserProfile.objects.create(user=user)
            
            # Log activity
            UserActivity.objects.create(
                user=user,
                action='REGISTERED',
                description='User registered successfully'
            )
            
            # Send welcome email
            send_welcome_email(user)
            
            # Auto login user
            login(request, user)
            return redirect('dashboard')
        else:
            context = {'form': form, 'errors': form.errors}
            return render(request, 'users/register.html', context, status=400)
    else:
        form = RegisterForm()
    
    return render(request, 'users/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data.get('remember_me', False)
            
            # Try authenticate with username or email
            user = authenticate(request, username=username, password=password)
            if user is None:
                # Try with email
                try:
                    user_by_email = User.objects.get(email=username)
                    user = authenticate(request, username=user_by_email.username, password=password)
                except User.DoesNotExist:
                    pass
            
            if user is not None:
                login(request, user)
                
                # Log activity
                UserActivity.objects.create(
                    user=user,
                    action='LOGIN',
                    description='User logged in'
                )
                
                if remember_me:
                    request.session.set_expiry(settings.SESSION_COOKIE_AGE)
                
                return redirect('dashboard')
            else:
                form.add_error(None, 'Invalid username/email or password')
        
        context = {'form': form}
        return render(request, 'users/login.html', context, status=401)
    else:
        form = LoginForm()
    
    return render(request, 'users/login.html', {'form': form})


@login_required(login_url='login')
def user_logout(request):
    """Logout user"""
    UserActivity.objects.create(
        user=request.user,
        action='LOGOUT',
        description='User logged out'
    )
    logout(request)
    return redirect('home')


@login_required(login_url='login')
def profile(request):
    """View and edit user profile"""
    user_profile = request.user.userprofile
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            
            UserActivity.objects.create(
                user=request.user,
                action='PROFILE_UPDATE',
                description='User updated profile'
            )
            
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user_profile)
    
    context = {
        'form': form,
        'user_profile': user_profile,
    }
    return render(request, 'users/profile.html', context)


@login_required(login_url='login')
def dashboard(request):
    """User dashboard"""
    from reports.models import Report
    
    # Get recent reports
    recent_reports = Report.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    # Get stats
    total_reports = Report.objects.filter(user=request.user).count()
    avg_score = 0
    if total_reports > 0:
        from django.db.models import Avg
        avg_score = Report.objects.filter(user=request.user).aggregate(Avg('ats_score'))['ats_score__avg']
        avg_score = round(avg_score, 1) if avg_score else 0
    
    context = {
        'recent_reports': recent_reports,
        'total_reports': total_reports,
        'avg_score': avg_score,
    }
    return render(request, 'users/dashboard.html', context)


@login_required(login_url='login')
def home(request):
    """Home page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')
