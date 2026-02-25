"""
Django models for phishing detection system.
"""

from django.db import models
from django.utils import timezone


class PredictionLog(models.Model):
    """
    Store prediction results for analysis and auditing.
    """
    
    RISK_CHOICES = [
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    ]
    
    PREDICTION_CHOICES = [
        ('Legitimate', 'Legitimate Website'),
        ('Phishing', 'Phishing Website'),
    ]
    
    url = models.URLField(max_length=2048)
    prediction = models.CharField(max_length=50, choices=PREDICTION_CHOICES)
    confidence = models.FloatField(help_text="Confidence score (0-1)")
    risk_level = models.CharField(max_length=10, choices=RISK_CHOICES)
    
    # Feature breakdown
    https_present = models.BooleanField(default=False)
    ip_present = models.BooleanField(default=False)
    suspicious_words_found = models.BooleanField(default=False)
    subdomain_count = models.IntegerField(default=0)
    special_char_count = models.IntegerField(default=0)
    url_length = models.IntegerField(default=0)
    
    timestamp = models.DateTimeField(auto_now_add=True)
    user_ip = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['prediction']),
            models.Index(fields=['risk_level']),
        ]
    
    def __str__(self):
        return f"{self.url} - {self.prediction} ({self.confidence:.2%})"
    
    @classmethod
    def get_statistics(cls):
        """Get prediction statistics."""
        total = cls.objects.count()
        phishing_count = cls.objects.filter(prediction='Phishing').count()
        legitimate_count = cls.objects.filter(prediction='Legitimate').count()
        
        return {
            'total_predictions': total,
            'phishing_detected': phishing_count,
            'legitimate_detected': legitimate_count,
            'phishing_percentage': (phishing_count / total * 100) if total > 0 else 0,
        }
    
    @classmethod
    def get_high_risk_predictions(cls, last_n=10):
        """Get recent high-risk predictions."""
        return cls.objects.filter(risk_level='HIGH').order_by('-timestamp')[:last_n]


class UserAnalytics(models.Model):
    """
    Track user analytics for dashboard.
    """
    
    date = models.DateField(auto_now_add=True)
    total_checks = models.IntegerField(default=0)
    phishing_detected = models.IntegerField(default=0)
    legitimate_detected = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.date}: {self.total_checks} checks"
