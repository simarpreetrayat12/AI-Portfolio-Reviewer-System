from django.contrib import admin
from .models import Resume

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['user', 'original_filename', 'status', 'upload_date', 'file_size']
    list_filter = ['status', 'upload_date']
    search_fields = ['user__username', 'original_filename', 'job_role']
    readonly_fields = ['extracted_text', 'upload_date', 'updated_date']
    fieldsets = (
        ('User & File Info', {
            'fields': ('user', 'file', 'original_filename', 'file_size')
        }),
        ('Job Information', {
            'fields': ('job_role', 'job_description', 'github_url')
        }),
        ('Analysis', {
            'fields': ('extracted_text', 'status', 'error_message')
        }),
        ('Dates', {
            'fields': ('upload_date', 'updated_date')
        })
    )
