"""
Feature extraction module for phishing URL detection.
Extracts various URL-based features for ML model prediction.
"""

import re
from urllib.parse import urlparse
from datetime import datetime
import socket


class FeatureExtractor:
    """
    Extracts features from URLs for phishing detection.
    """
    
    # Suspicious words commonly found in phishing URLs
    SUSPICIOUS_WORDS = [
        'login', 'signin', 'secure', 'bank', 'update', 'verify', 'alert',
        'confirm', 'account', 'password', 'reset', 'click', 'confirm-account'
    ]
    
    @staticmethod
    def extract_features(url):
        """
        Extract all features from a given URL.
        
        Args:
            url (str): The URL to analyze
            
        Returns:
            dict: Feature vector with all extracted features
        """
        features = {}
        
        try:
            parsed = urlparse(url)
            
            # 1. URL Length
            features['url_length'] = len(url)
            
            # 2. HTTPS Presence (0 = HTTP, 1 = HTTPS)
            features['https_present'] = 1 if parsed.scheme == 'https' else 0
            
            # 3. Count of dots in URL
            features['dot_count'] = url.count('.')
            
            # 4. Count of special characters
            special_chars = ['@', '-', '_', '?', '=']
            features['special_char_count'] = sum(url.count(char) for char in special_chars)
            
            # 5. IP address presence (0 = No, 1 = Yes)
            features['ip_present'] = FeatureExtractor._has_ip_address(parsed.netloc)
            
            # 6. Suspicious words (0 = Not found, 1 = Found)
            features['suspicious_words'] = FeatureExtractor._has_suspicious_words(url)
            
            # 7. Subdomain count
            if parsed.netloc:
                subdomain_count = parsed.netloc.count('.') - 1
                features['subdomain_count'] = max(0, subdomain_count)
            else:
                features['subdomain_count'] = 0
            
            # 8. Domain age (mock - returns 1 for legitimate pattern)
            features['domain_age'] = FeatureExtractor._estimate_domain_age(parsed.netloc)
            
            # 9. URL entropy
            features['url_entropy'] = FeatureExtractor._calculate_entropy(url)
            
            # 10. Path length
            features['path_length'] = len(parsed.path) if parsed.path else 0
            
            # 11. Query string presence
            features['query_present'] = 1 if parsed.query else 0
            
            # 12. Fragment present
            features['fragment_present'] = 1 if parsed.fragment else 0
            
            return features
            
        except Exception as e:
            # Return default features on error
            return FeatureExtractor._default_features()
    
    @staticmethod
    def _has_ip_address(domain):
        """Check if domain contains IP address."""
        # Match IPv4 pattern
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}'
        return 1 if re.match(ipv4_pattern, domain) else 0
    
    @staticmethod
    def _has_suspicious_words(url):
        """Check if URL contains suspicious keywords."""
        url_lower = url.lower()
        for word in FeatureExtractor.SUSPICIOUS_WORDS:
            if word in url_lower:
                return 1
        return 0
    
    @staticmethod
    def _estimate_domain_age(domain):
        """
        Estimate domain age (simplified).
        Returns 1 if domain looks established, 0 if suspicious.
        """
        # Simple heuristic: very short domains might be suspicious
        if len(domain) < 3:
            return 0
        return 1
    
    @staticmethod
    def _calculate_entropy(text):
        """Calculate Shannon entropy of the URL."""
        if not text:
            return 0
        
        entropy = 0
        text_len = len(text)
        
        for char in set(text):
            probability = text.count(char) / text_len
            entropy -= probability * (probability ** 0.5)
        
        return min(entropy, 8)  # Cap entropy at 8
    
    @staticmethod
    def _default_features():
        """Return default feature vector in case of error."""
        return {
            'url_length': 0,
            'https_present': 0,
            'dot_count': 0,
            'special_char_count': 0,
            'ip_present': 0,
            'suspicious_words': 0,
            'subdomain_count': 0,
            'domain_age': 0,
            'url_entropy': 0,
            'path_length': 0,
            'query_present': 0,
            'fragment_present': 0,
        }
    
    @staticmethod
    def get_feature_names():
        """Return list of feature names in order."""
        return [
            'url_length',
            'https_present',
            'dot_count',
            'special_char_count',
            'ip_present',
            'suspicious_words',
            'subdomain_count',
            'domain_age',
            'url_entropy',
            'path_length',
            'query_present',
            'fragment_present',
        ]
    
    @staticmethod
    def features_to_array(features_dict):
        """
        Convert features dict to ordered array for ML model.
        
        Args:
            features_dict (dict): Features extracted from URL
            
        Returns:
            list: Ordered feature values
        """
        feature_names = FeatureExtractor.get_feature_names()
        return [features_dict.get(name, 0) for name in feature_names]
