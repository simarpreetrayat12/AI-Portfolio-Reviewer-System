from django import forms
from .models import Resume


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ('resume_file', 'job_role', 'job_description')
        widgets = {
            'resume_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf',
                'id': 'resumeUpload',
            }),
            'job_role': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Python Developer, Data Scientist',
            }),
            'job_description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Paste job description here (optional)',
                'rows': 4,
            }),
        }

    def clean_resume_file(self):
        file = self.cleaned_data.get('resume_file')
        if file:
            if not file.name.endswith('.pdf'):
                raise forms.ValidationError('Only PDF files are supported!')
            if file.size > 5 * 1024 * 1024:  # 5MB limit
                raise forms.ValidationError('File size cannot exceed 5MB!')
        return file
