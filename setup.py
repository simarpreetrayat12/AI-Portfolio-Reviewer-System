#!/usr/bin/env python
"""
Setup script for AI Portfolio Reviewer
Initializes the database and creates necessary directories
"""

import os
import sys
import django

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio_reviewer.settings')
django.setup()

from django.core.management import execute_from_command_line
from django.contrib.auth.models import User
from django.conf import settings


def create_directories():
    """Create necessary directories"""
    dirs = [
        settings.MEDIA_ROOT,
        os.path.join(settings.MEDIA_ROOT, 'uploads'),
        settings.STATIC_ROOT,
    ]
    
    for directory in dirs:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created directory: {directory}")


def run_migrations():
    """Run database migrations"""
    print("\n📦 Running migrations...")
    execute_from_command_line(['manage.py', 'migrate'])


def create_admin_user():
    """Create admin user"""
    print("\n👤 Creating admin user...")
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("✓ Admin user created (username: admin, password: admin123)")
    else:
        print("✓ Admin user already exists")


def collect_static():
    """Collect static files"""
    print("\n📁 Collecting static files...")
    execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])


def main():
    """Run all setup steps"""
    print("=" * 60)
    print("AI Portfolio Reviewer - Setup")
    print("=" * 60)
    
    try:
        create_directories()
        run_migrations()
        create_admin_user()
        collect_static()
        
        print("\n" + "=" * 60)
        print("✓ Setup completed successfully!")
        print("=" * 60)
        print("\n📝 Next steps:")
        print("1. Start Django server: python manage.py runserver")
        print("2. Start Flask API: cd flask_ai_api && python app.py")
        print("3. Open browser: http://localhost:8000")
        print("4. Admin panel: http://localhost:8000/admin")
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error during setup: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
