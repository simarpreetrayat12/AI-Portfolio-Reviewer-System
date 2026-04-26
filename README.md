# 🎓 AI Portfolio Reviewer

An intelligent resume analysis system powered by Django, Flask, and AI/ML that provides ATS scoring, skill analysis, and improvement suggestions for job seekers.

---

## ✨ Features

### For Users
- ✅ **User Authentication** - Secure registration and login
- ✅ **Resume Upload** - Upload PDF resumes for analysis
- ✅ **Resume Analysis** - AI-powered analysis with score and feedback
- ✅ **ATS Scoring** - Get your resume's compatibility score (0-100)
- ✅ **Skill Extraction** - Identify skills in your resume
- ✅ **Recommendations** - Get personalized suggestions for improvement
- ✅ **Report History** - View all past analysis reports
- ✅ **PDF Export** - Download analysis results as PDF
- ✅ **Email Notifications** - Get notified when analysis is complete

### For Admins
- ✅ **Django Admin Panel** - Manage users, resumes, and reports
- ✅ **User Statistics** - View user and analysis statistics
- ✅ **Report Management** - View and manage all user reports

---

## 🏗️ Architecture

```
┌─────────────────────────────────┐
│     Frontend (HTML/CSS/JS)      │
│   Dashboard → Upload → Results  │
└────────────────┬────────────────┘
                 ↓
┌─────────────────────────────────┐
│   Django Backend (Main Server)  │
│ • Authentication (Users App)    │
│ • Resume Management (Resumes)   │
│ • Report Display (Reports)      │
└────────────────┬────────────────┘
                 ↓
┌─────────────────────────────────┐
│    Flask AI API (Microservice)  │
│ • PDF Parser (PyPDF2)           │
│ • Skill Extraction (NLP)        │
│ • ATS Scoring Algorithm         │
└────────────────┬────────────────┘
                 ↓
┌─────────────────────────────────┐
│   Database (SQLite/MySQL)       │
│ Users | Resumes | Reports       │
└─────────────────────────────────┘
```

---

## 📋 Project Structure

```
AI Portfolio Reviewer/
├── portfolio_reviewer/          # Django Main Project
│   ├── settings.py             # Django configuration
│   ├── urls.py                 # Main URL routing
│   ├── wsgi.py                 # WSGI server config
│   └── asgi.py                 # ASGI server config
│
├── users/                      # User Authentication App
│   ├── models.py              # User & UserProfile models
│   ├── views.py               # Auth views (login, register)
│   ├── forms.py               # Login/Register forms
│   ├── urls.py                # User URLs
│   └── admin.py               # Admin customization
│
├── resumes/                    # Resume Management App
│   ├── models.py              # Resume model
│   ├── views.py               # Upload & extract views
│   ├── forms.py               # Resume upload form
│   ├── urls.py                # Resume URLs
│   └── admin.py               # Admin customization
│
├── reports/                    # Analysis Reports App
│   ├── models.py              # Report & SkillReference models
│   ├── views.py               # Report views
│   ├── urls.py                # Report URLs
│   └── admin.py               # Admin customization
│
├── templates/                  # HTML Templates
│   ├── base.html              # Base template
│   ├── home.html              # Home page
│   ├── users/
│   │   ├── register.html
│   │   ├── login.html
│   │   ├── profile.html
│   │   └── dashboard.html
│   ├── resumes/
│   │   ├── upload.html
│   │   ├── list.html
│   │   └── detail.html
│   ├── reports/
│   │   ├── view.html
│   │   ├── list.html
│   │   └── emails/
│   │       ├── welcome_email.html
│   │       ├── analysis_complete_email.html
│   │       └── thank_you_email.html
│   └── static/
│       ├── css/
│       │   ├── style.css
│       │   └── navbar.css
│       ├── js/
│       │   └── main.js
│       └── images/
│
├── flask_ai_api/              # Flask AI Microservice
│   ├── app.py                # Flask application
│   ├── config.py             # Flask configuration
│   ├── modules/
│   │   ├── pdf_parser.py     # PDF extraction (PyPDF2)
│   │   ├── skill_extractor.py # Skill identification (NLP)
│   │   ├── scorer.py         # ATS scoring algorithm
│   │   └── report_generator.py # Suggestions generation
│   ├── routes/
│   │   ├── __init__.py
│   │   └── api.py            # API endpoints
│   ├── utils/
│   │   ├── __init__.py
│   │   └── constants.py      # Skill database
│   └── tests/
│       └── test_api.py
│
├── uploads/                   # Resume file storage (gitignore)
├── media/                     # Profile pictures & media
├── static/                    # Static files (CSS, JS)
├── db.sqlite3                # SQLite database
├── requirements.txt          # Python dependencies
├── manage.py                 # Django CLI
├── setup.py                  # Setup script
├── README.md                 # This file
└── .gitignore                # Git ignore rules
```

---

## 🚀 Quick Start

### 1️⃣ Prerequisites
- Python 3.10+ installed
- pip package manager
- Virtual environment support

### 2️⃣ Installation

**Step 1: Clone & Navigate**
```bash
cd "AI Portfolio Reviewer"
```

**Step 2: Create Virtual Environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

**Step 3: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 4: Run Setup**
```bash
python setup.py
```

This will:
- ✅ Create database tables
- ✅ Create admin user (admin/admin123)
- ✅ Collect static files
- ✅ Create necessary directories

### 3️⃣ Start Django Server

```bash
python manage.py runserver
```

📍 Visit: **http://localhost:8000**

### 4️⃣ Start Flask AI API (New Terminal)

```bash
cd flask_ai_api
python app.py
```

📍 Flask running at: **http://localhost:5000**

---

## 📖 Usage Guide

### User Registration & Login
1. Visit http://localhost:8000
2. Click "Register" to create new account
3. Fill in your details and sign up
4. Welcome email will be sent (in console during development)
5. Login with your credentials

### Upload Resume
1. After login, go to "Dashboard"
2. Click "Upload Resume"
3. Select PDF file
4. Enter job role (e.g., "Python Developer")
5. (Optional) Paste job description for better analysis
6. Click "Upload & Analyze"

### View Analysis Report
- See:
  - 📊 ATS Score (0-100)
  - ✅ Skills found in resume
  - ❌ Missing skills
  - 💡 Improvement suggestions
  - 🎯 Strengths identified

### Download Report
- Click "Download PDF" to save report
- Get all analysis in PDF format

### View History
- Go to "Reports" to see all past analyses
- Bookmark favorite reports
- Track your improvements

---

## 🔐 Admin Panel

**Access Admin Panel:**
- URL: http://localhost:8000/admin
- Username: `admin`
- Password: `admin123`

**Admin Features:**
- Manage users (add, edit, delete)
- View all resumes
- View all analysis reports
- User statistics
- Activity logs

---

## 🤖 AI Analysis Features

### ATS Score Calculation
```
ATS Score = (30% Format) + (40% Skills Match) + (20% Content) + (10% Requirements)
```

**Format Score (30%)**
- Proper resume structure
- Clear sections (experience, education, skills)
- Contact information
- Professional formatting

**Skills Match (40%)**
- Skills found in resume
- Comparison with job description
- Skill frequency and prominence
- Technical depth

**Content Quality (20%)**
- Resume length and word count
- Keyword density
- Achievement mentions
- Clarity and completeness

**Job Requirements (10%)**
- Years of experience
- Role-specific requirements
- Education level
- Certifications

### Skills Database
Pre-loaded with 100+ skills across categories:
- **Programming Languages**: Python, Java, JavaScript, C++, Go, Rust, etc.
- **Web Frameworks**: Django, React, Vue.js, Flask, Express, etc.
- **Databases**: MySQL, PostgreSQL, MongoDB, Redis, etc.
- **Cloud Platforms**: AWS, Azure, Google Cloud, Heroku, etc.
- **DevOps**: Docker, Kubernetes, Jenkins, GitLab CI, etc.
- **Data Science**: TensorFlow, PyTorch, Pandas, Scikit-learn, etc.
- **Soft Skills**: Leadership, Communication, Problem-solving, etc.

---

## 📧 Email Notifications

### Email Types

1️⃣ **Welcome Email**
- Sent on registration
- Welcome message + site introduction

2️⃣ **Analysis Complete Email**
- Sent after resume analysis
- Score, skills, and recommendations
- Link to view full report

3️⃣ **Thank You Email**
- Optional appreciation email
- Encouragement for next steps

### Email Configuration

**Development (Console)**:
Currently configured to print emails to console.

**Production (Gmail)**:
```python
# In settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

---

## 🔌 API Endpoints

### Flask AI API

**Health Check**
```
GET /api/health
Response: { "status": "healthy" }
```

**Analyze Resume**
```
POST /api/analyze
Body: {
  "resume_text": "...",
  "job_description": "...",
  "job_role": "Python Developer"
}
Response: {
  "score": 85,
  "skills_found": [...],
  "missing_skills": [...],
  "suggestions": [...]
}
```

**Extract Skills**
```
POST /api/extract-skills
Body: { "text": "..." }
Response: { "skills": [...], "count": 15 }
```

---

## 🧪 Testing

### Test Flask API
```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Test with sample resume
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Python Django Flask SQL",
    "job_description": "Python Developer needed",
    "job_role": "Backend Developer"
  }'
```

### Test Django
```bash
# Run tests
python manage.py test

# Create test user
python manage.py shell
# >>> from django.contrib.auth.models import User
# >>> User.objects.create_user('testuser', 'test@test.com', 'password123')
```

---

## 🎨 Branding & Styling

### Color Scheme
- **Primary Blue**: `#2563EB` - Main brand color
- **Success Green**: `#10B981` - Positive feedback
- **Warning Orange**: `#F59E0B` - Alerts/Highlights
- **Background Gray**: `#F9FAFB` - Light backgrounds
- **Text Gray**: `#1F2937` - Main text color

### Logo
- Professional tech style
- Used in navbar and footer
- Responsive across devices

---

## 🔧 Configuration

### Environment Variables (.env)
```
DEBUG=True
SECRET_KEY=your-secret-key
FLASK_API_URL=http://localhost:5000
DATABASE_URL=sqlite:///db.sqlite3
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Database
- **Default**: SQLite (development)
- **Production**: MySQL/PostgreSQL

To change database:
```python
# In settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'portfolio_reviewer',
        'USER': 'root',
        'PASSWORD': 'password',
        'HOST': 'localhost',
    }
}
```

---

## 🚀 Deployment

### Deploy to Heroku

```bash
# Install Heroku CLI
# Create Heroku app
heroku create your-app-name

# Create Procfile
echo "web: gunicorn portfolio_reviewer.wsgi" > Procfile

# Deploy
git push heroku main
```

### Deploy to AWS

```bash
# Use Elastic Beanstalk
eb init
eb create portfolio-reviewer-env
eb deploy
```

### Deploy to Azure

```bash
# Use Azure App Service
az webapp up --name your-app-name
```

---

## 🐛 Troubleshooting

### Issue: "No module named 'PyPDF2'"
**Solution:**
```bash
pip install PyPDF2
```

### Issue: "Database locked"
**Solution:**
```bash
rm db.sqlite3
python setup.py
```

### Issue: "Port already in use"
**Solution:**
```bash
# Django on different port
python manage.py runserver 8001

# Flask on different port
# In app.py: app.run(port=5001)
```

### Issue: "CORS error"
**Solution:** Check CORS settings in Django settings.py

---

## 📚 Learning Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [PyPDF2 Guide](https://github.com/py-pdf/PyPDF2)
- [NLTK NLP](https://www.nltk.org/)
- [Scikit-learn ML](https://scikit-learn.org/)

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Make changes
4. Commit (`git commit -m 'Add amazing feature'`)
5. Push (`git push origin feature/amazing-feature`)
6. Open Pull Request

---

## 📄 License

This project is open source under MIT License.

---

## ❓ FAQ

**Q: Can I use my own PDF parser?**
A: Yes! Replace the PyPDF2 implementation in `flask_ai_api/modules/pdf_parser.py`

**Q: How do I add more skills to the database?**
A: Edit `flask_ai_api/utils/constants.py` and add skills to the dictionary

**Q: Can I change the scoring algorithm?**
A: Yes! Modify weights in `flask_ai_api/modules/scorer.py`

**Q: Is my resume data private?**
A: Yes! Resumes are stored securely in the database and only accessible to the user

**Q: Can I export reports in other formats?**
A: Currently PDF only. You can extend in `reports/views.py` for other formats

---

## 📞 Support

For issues, feature requests, or questions:
- Create an issue on GitHub
- Email: support@aiportfolioreview.com

---

## 🎉 Thank You!

Thank you for using AI Portfolio Reviewer! We hope it helps you improve your resume and land your dream job!

**Happy job hunting! 🚀**

---

**Last Updated**: April 2026
**Version**: 1.0.0
**Status**: Production Ready
