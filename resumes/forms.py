from django import forms
from .models import Resume

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['file', 'job_role', 'job_description', 'github_url']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'application/pdf',
                'required': True
            }),
            'job_role': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Senior Python Developer, Data Scientist',
                'required': True
            }),
            'job_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Paste the job description (optional)',
            }),
            'github_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://github.com/yourprofile (optional)',
            })
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if not file.name.endswith('.pdf'):
                raise forms.ValidationError("Only PDF files are allowed.")
            if file.size > 5 * 1024 * 1024:  # 5MB limit
                raise forms.ValidationError("File size cannot exceed 5MB.")
        return file

    def clean_job_role(self):
        job_role = self.cleaned_data.get('job_role')
        if job_role and len(job_role.strip()) < 2:
            raise forms.ValidationError("Please enter a valid job role.")
        return job_role
