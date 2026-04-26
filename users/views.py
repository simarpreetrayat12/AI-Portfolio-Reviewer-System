from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import UserActivity
from .forms import RegistrationForm, LoginForm, UserProfileForm, UserEditForm

@require_http_methods(["GET", "POST"])
def register(request):
    """Handle user registration"""
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, '✅ Account created successfully! Please login.')
            return redirect('users:login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = RegistrationForm()
    
    return render(request, 'users/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def user_login(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('resumes:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data['remember_me']
            
            # Try to authenticate with username or email
            user = authenticate(request, username=username, password=password)
            
            # If not found with username, try email
            if user is None:
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None
            
            if user is not None:
                login(request, user)
                
                # Set session timeout
                if not remember_me:
                    request.session.set_expiry(0)  # Browser close
                
                # Log activity
                UserActivity.objects.create(
                    user=user,
                    activity_type='login',
                    details=f"User logged in"
                )
                
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect('resumes:dashboard')
            else:
                messages.error(request, '❌ Invalid username/email or password.')
    else:
        form = LoginForm()
    
    return render(request, 'users/login.html', {'form': form})


@login_required(login_url='users:login')
def user_logout(request):
    """Handle user logout"""
    username = request.user.username
    logout(request)
    messages.success(request, '✅ You have been logged out successfully.')
    return redirect('home')


@login_required(login_url='users:login')
def profile(request):
    """Display and edit user profile"""
    user_profile = request.user.profile
    
    if request.method == 'POST':
        user_form = UserEditForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, '✅ Profile updated successfully!')
            return redirect('users:profile')
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = UserProfileForm(instance=user_profile)
    
    # Get user activity
    recent_activities = request.user.activities.all()[:10]
    reports_count = request.user.reports.count()
    resumes_count = request.user.resumes.count()
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'recent_activities': recent_activities,
        'reports_count': reports_count,
        'resumes_count': resumes_count,
    }
    
    return render(request, 'users/profile.html', context)


def home(request):
    """Home page"""
    return render(request, 'home.html')
