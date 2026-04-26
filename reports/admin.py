from django.contrib import admin
from .models import Report, SkillReference

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['user', 'ats_score', 'format_score', 'content_score', 'created_at']
    list_filter = ['created_at', 'ats_score']
    search_fields = ['user__username', 'resume__original_filename']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('User & Resume', {
            'fields': ('user', 'resume')
        }),
        ('Scores', {
            'fields': ('ats_score', 'format_score', 'content_score')
        }),
        ('Skills', {
            'fields': ('skills_found', 'missing_skills')
        }),
        ('Feedback', {
            'fields': ('strengths', 'weaknesses', 'suggestions')
        }),
        ('Content Metrics', {
            'fields': ('total_words', 'total_pages')
        }),
        ('Email Status', {
            'fields': ('email_sent',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        })
    )

@admin.register(SkillReference)
class SkillReferenceAdmin(admin.ModelAdmin):
    list_display = ['skill_name', 'category', 'weight']
    list_filter = ['category']
    search_fields = ['skill_name']
    list_editable = ['weight']
