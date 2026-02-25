"""
Admin configuration for detector app.
"""

from django.contrib import admin
from detector.models import PredictionLog, UserAnalytics


@admin.register(PredictionLog)
class PredictionLogAdmin(admin.ModelAdmin):
    """Admin interface for prediction logs."""
    
    list_display = ('url', 'prediction', 'confidence_display', 'risk_level', 'timestamp')
    list_filter = ('prediction', 'risk_level', 'timestamp')
    search_fields = ('url',)
    readonly_fields = (
        'url', 'prediction', 'confidence', 'risk_level', 
        'https_present', 'ip_present', 'suspicious_words_found',
        'subdomain_count', 'special_char_count', 'url_length',
        'timestamp', 'user_ip'
    )
    
    fieldsets = (
        ('Prediction Result', {
            'fields': ('url', 'prediction', 'confidence', 'risk_level')
        }),
        ('Features', {
            'fields': (
                'https_present', 'ip_present', 'suspicious_words_found',
                'subdomain_count', 'special_char_count', 'url_length'
            )
        }),
        ('Metadata', {
            'fields': ('timestamp', 'user_ip')
        }),
    )
    
    date_hierarchy = 'timestamp'
    
    def confidence_display(self, obj):
        """Display confidence as percentage."""
        return f'{obj.confidence:.2%}'
    
    confidence_display.short_description = 'Confidence'
    
    def has_add_permission(self, request):
        """Disable manual adding of predictions."""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Allow deletion of predictions."""
        return True


@admin.register(UserAnalytics)
class UserAnalyticsAdmin(admin.ModelAdmin):
    """Admin interface for user analytics."""
    
    list_display = ('date', 'total_checks', 'phishing_detected', 'legitimate_detected')
    list_filter = ('date',)
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Date', {
            'fields': ('date',)
        }),
        ('Statistics', {
            'fields': ('total_checks', 'phishing_detected', 'legitimate_detected')
        }),
    )
    
    def has_add_permission(self, request):
        """Disable manual adding of analytics."""
        return False
