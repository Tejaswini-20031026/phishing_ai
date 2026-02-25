"""
REST API views for phishing detection.
"""

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
import logging

from detector.feature_extraction import FeatureExtractor
from detector.ml_utils import MLPredictor
from detector.models import PredictionLog
from detector.views import send_high_risk_alert, get_client_ip


logger = logging.getLogger(__name__)


@api_view(['POST'])
def predict_api(request):
    """
    API endpoint for phishing detection.
    
    Request JSON:
    {
        "url": "https://example.com"
    }
    
    Response JSON:
    {
        "url": "https://example.com",
        "prediction": "Phishing Website",
        "confidence": 0.92,
        "risk_level": "HIGH"
    }
    """
    
    try:
        # Validate input
        url = request.data.get('url', '').strip()
        
        if not url:
            return Response(
                {'error': 'URL is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check model
        if not MLPredictor.model_exists():
            return Response(
                {'error': 'Model not trained'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        # Extract features
        features_dict = FeatureExtractor.extract_features(url)
        features_array = FeatureExtractor.features_to_array(features_dict)
        
        # Make prediction
        prediction_result = MLPredictor.predict(features_array)
        prediction_label = MLPredictor.get_prediction_label(prediction_result)
        risk_level = MLPredictor.get_risk_level(prediction_result['probability'])
        
        # Log prediction
        client_ip = get_client_ip(request)
        PredictionLog.objects.create(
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
        
        # Send alert if high-risk
        if risk_level == 'HIGH' and prediction_result['is_phishing']:
            send_high_risk_alert(url, prediction_result['probability'])
        
        return Response({
            'url': url,
            'prediction': prediction_label,
            'confidence': round(prediction_result['probability'], 4),
            'risk_level': risk_level,
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"API prediction error: {str(e)}")
        return Response(
            {'error': f'Prediction error: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def statistics_api(request):
    """API endpoint for statistics."""
    
    try:
        stats = PredictionLog.get_statistics()
        
        return Response({
            'total_predictions': stats['total_predictions'],
            'phishing_detected': stats['phishing_detected'],
            'legitimate_detected': stats['legitimate_detected'],
            'phishing_percentage': round(stats['phishing_percentage'], 2),
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"API statistics error: {str(e)}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def history_api(request):
    """API endpoint for prediction history."""
    
    try:
        limit = int(request.query_params.get('limit', 20))
        
        predictions = PredictionLog.objects.all()[:limit]
        
        data = [{
            'id': p.id,
            'url': p.url,
            'prediction': p.prediction,
            'confidence': round(p.confidence, 4),
            'risk_level': p.risk_level,
            'timestamp': p.timestamp.isoformat(),
        } for p in predictions]
        
        return Response(data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"API history error: {str(e)}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
