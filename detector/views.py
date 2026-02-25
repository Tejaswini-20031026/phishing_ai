"""
Views for the phishing detection system.
"""

from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
import logging

from detector.forms import URLValidationForm
from detector.models import PredictionLog, UserAnalytics
from detector.feature_extraction import FeatureExtractor
from detector.ml_utils import MLPredictor
from django.core.mail import send_mail
from django.conf import settings


logger = logging.getLogger(__name__)


def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def index(request):
    """Home page with URL prediction form."""
    
    if request.method == 'POST':
        form = URLValidationForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            # Process prediction directly here instead of redirect
            try:
                # Check if model is trained
                if not MLPredictor.model_exists():
                    messages.error(request, 'ML Model not trained. Please train the model first.')
                    return render(request, 'detector/index.html', {'form': form, 'stats': PredictionLog.get_statistics()})
                
                # Extract features
                features_dict = FeatureExtractor.extract_features(url)
                features_array = FeatureExtractor.features_to_array(features_dict)
                
                # Make prediction
                prediction_result = MLPredictor.predict(features_array)
                
                # Get labels
                prediction_label = MLPredictor.get_prediction_label(prediction_result)
                risk_level = MLPredictor.get_risk_level(prediction_result['probability'])
                
                # Log prediction
                client_ip = get_client_ip(request)
                log_entry = PredictionLog.objects.create(
                    url=url,
                    prediction=prediction_label.replace(' Website', ''),
                    confidence=prediction_result['probability'],
                    risk_level=risk_level,
                    https_present=features_dict.get('https_present', 0),
                    ip_present=features_dict.get('ip_present', 0),
                    suspicious_words_found=features_dict.get('suspicious_words', 0),
                    subdomain_count=features_dict.get('subdomain_count', 0),
                    special_char_count=features_dict.get('special_char_count', 0),
                    url_length=features_dict.get('url_length', 0),
                    user_ip=client_ip,
                )
                
                # Send email alert for high-risk phishing
                if risk_level == 'HIGH' and prediction_result['is_phishing']:
                    send_high_risk_alert(url, prediction_result['probability'])
                
                # Update daily analytics
                today = timezone.now().date()
                analytics, created = UserAnalytics.objects.get_or_create(date=today)
                analytics.total_checks += 1
                if prediction_label == 'Phishing Website':
                    analytics.phishing_detected += 1
                else:
                    analytics.legitimate_detected += 1
                analytics.save()
                
                context = {
                    'url': url,
                    'prediction': prediction_label,
                    'confidence': round(prediction_result['probability'] * 100, 2),
                    'risk_level': risk_level,
                    'is_phishing': prediction_result['is_phishing'],
                    'features': features_dict,
                }
                
                return render(request, 'detector/result.html', context)
                
            except Exception as e:
                logger.error(f"Prediction error for URL {url}: {str(e)}")
                messages.error(request, f'Error processing URL: {str(e)}')
                return render(request, 'detector/index.html', {'form': form, 'stats': PredictionLog.get_statistics()})
    else:
        form = URLValidationForm()
    
    # Get statistics for homepage display
    stats = PredictionLog.get_statistics()
    
    context = {
        'form': form,
        'stats': stats,
    }
    return render(request, 'detector/index.html', context)


def predict(request, url=None):
    """Predict if URL is phishing or legitimate."""
    
    if url is None:
        # Check if URL is provided as query parameter
        url = request.GET.get('url', '').strip()
        if not url and request.method == 'POST':
            form = URLValidationForm(request.POST)
            if form.is_valid():
                url = form.cleaned_data['url']
            else:
                messages.error(request, 'Invalid URL provided')
                return redirect('index')
        elif not url:
            messages.error(request, 'No URL provided')
            return redirect('index')
    
    try:
        # Check if model is trained
        if not MLPredictor.model_exists():
            messages.error(request, 'ML Model not trained. Please train the model first.')
            return redirect('index')
        
        # Extract features
        features_dict = FeatureExtractor.extract_features(url)
        features_array = FeatureExtractor.features_to_array(features_dict)
        
        # Make prediction
        prediction_result = MLPredictor.predict(features_array)
        
        # Get labels
        prediction_label = MLPredictor.get_prediction_label(prediction_result)
        risk_level = MLPredictor.get_risk_level(prediction_result['probability'])
        
        # Log prediction
        client_ip = get_client_ip(request)
        log_entry = PredictionLog.objects.create(
            url=url,
            prediction=prediction_label.replace(' Website', ''),
            confidence=prediction_result['probability'],
            risk_level=risk_level,
            https_present=features_dict.get('https_present', 0),
            ip_present=features_dict.get('ip_present', 0),
            suspicious_words_found=features_dict.get('suspicious_words', 0),
            subdomain_count=features_dict.get('subdomain_count', 0),
            special_char_count=features_dict.get('special_char_count', 0),
            url_length=features_dict.get('url_length', 0),
            user_ip=client_ip,
        )
        
        # Send email alert for high-risk phishing
        if risk_level == 'HIGH' and prediction_result['is_phishing']:
            send_high_risk_alert(url, prediction_result['probability'])
        
        # Update daily analytics
        today = timezone.now().date()
        analytics, created = UserAnalytics.objects.get_or_create(date=today)
        analytics.total_checks += 1
        if prediction_label == 'Phishing Website':
            analytics.phishing_detected += 1
        else:
            analytics.legitimate_detected += 1
        analytics.save()
        
        context = {
            'url': url,
            'prediction': prediction_label,
            'confidence': round(prediction_result['probability'] * 100, 2),
            'risk_level': risk_level,
            'is_phishing': prediction_result['is_phishing'],
            'features': features_dict,
        }
        
        return render(request, 'detector/result.html', context)
        
    except Exception as e:
        logger.error(f"Prediction error for URL {url}: {str(e)}")
        messages.error(request, f'Error processing URL: {str(e)}')
        return redirect('index')


def send_high_risk_alert(url, confidence):
    """Send email alert for high-risk phishing detection."""
    try:
        subject = f'🚨 High-Risk Phishing Detection Alert'
        message = f"""
PHISHING DETECTION ALERT
========================

High-risk phishing URL detected:
URL: {url}
Confidence: {confidence:.2%}
Time: {timezone.now()}

Please review this immediately in the admin panel.

---
AI-Powered Phishing Detection System
"""
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [settings.ADMIN_EMAIL],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f"Error sending alert email: {str(e)}")


def history(request):
    """Display prediction history."""
    
    predictions = PredictionLog.objects.all()[:100]  # Last 100 predictions
    stats = PredictionLog.get_statistics()
    high_risk = PredictionLog.get_high_risk_predictions(last_n=5)
    
    context = {
        'predictions': predictions,
        'stats': stats,
        'high_risk_predictions': high_risk,
    }
    
    return render(request, 'detector/history.html', context)


def dashboard(request):
    """Analytics dashboard."""
    
    stats = PredictionLog.get_statistics()
    
    # Get daily analytics for last 7 days
    today = timezone.now().date()
    last_7_days = today - timedelta(days=7)
    
    daily_stats = UserAnalytics.objects.filter(
        date__gte=last_7_days
    ).order_by('date')
    
    # Get risk level breakdown
    risk_breakdown = PredictionLog.objects.values('risk_level').annotate(
        count=Count('id')
    )
    
    context = {
        'stats': stats,
        'daily_stats': daily_stats,
        'risk_breakdown': risk_breakdown,
    }
    
    return render(request, 'detector/dashboard.html', context)


def about(request):
    """About page."""
    return render(request, 'detector/about.html')
