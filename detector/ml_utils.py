"""
ML utilities for model loading and prediction.
"""

import os
import joblib
import numpy as np
from pathlib import Path


class MLPredictor:
    """
    Loads trained ML model and makes predictions.
    """
    
    MODEL_PATH = Path(__file__).resolve().parent.parent / 'trained_model' / 'phishing_model.pkl'
    SCALER_PATH = Path(__file__).resolve().parent.parent / 'trained_model' / 'scaler.pkl'
    
    _model = None
    _scaler = None
    
    @classmethod
    def load_model(cls):
        """Load the trained model from disk."""
        if cls._model is None:
            if cls.MODEL_PATH.exists():
                cls._model = joblib.load(cls.MODEL_PATH)
            else:
                raise FileNotFoundError(f"Model not found at {cls.MODEL_PATH}. Please train the model first.")
        return cls._model
    
    @classmethod
    def load_scaler(cls):
        """Load the feature scaler from disk."""
        if cls._scaler is None:
            if cls.SCALER_PATH.exists():
                cls._scaler = joblib.load(cls.SCALER_PATH)
        return cls._scaler
    
    @classmethod
    def predict(cls, features_array):
        """
        Make prediction on URL features.
        
        Args:
            features_array (list): Feature vector from FeatureExtractor
            
        Returns:
            dict: Prediction result with probability
        """
        try:
            model = cls.load_model()
            features = np.array(features_array).reshape(1, -1)
            
            # Scale features if scaler is available
            scaler = cls.load_scaler()
            if scaler is not None:
                features = scaler.transform(features)
            
            # Get prediction
            prediction = model.predict(features)[0]
            
            # Get probability
            if hasattr(model, 'predict_proba'):
                probability = max(model.predict_proba(features)[0])
            else:
                # For models without probability, use decision function
                probability = model.decision_function(features)[0]
                probability = 1 / (1 + np.exp(-probability))  # Sigmoid
            
            return {
                'prediction': int(prediction),
                'probability': float(probability),
                'is_phishing': int(prediction) == 1,
            }
            
        except Exception as e:
            raise Exception(f"Prediction error: {str(e)}")
    
    @classmethod
    def get_prediction_label(cls, prediction_dict):
        """
        Convert prediction to human-readable label.
        
        Args:
            prediction_dict (dict): Prediction result from predict()
            
        Returns:
            str: "Phishing Website" or "Legitimate Website"
        """
        return "Phishing Website" if prediction_dict['is_phishing'] else "Legitimate Website"
    
    @classmethod
    def get_risk_level(cls, probability):
        """
        Determine risk level based on probability.
        
        Args:
            probability (float): Confidence probability
            
        Returns:
            str: Risk level (LOW, MEDIUM, HIGH)
        """
        if probability > 0.80:
            return "HIGH"
        elif probability > 0.50:
            return "MEDIUM"
        else:
            return "LOW"
    
    @classmethod
    def model_exists(cls):
        """Check if trained model exists."""
        return cls.MODEL_PATH.exists()
