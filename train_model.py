"""
Model training script for phishing detection.
Trains multiple ML models and selects the best performer.
"""

import os
import sys
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

# Setup path for imports
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from detector.feature_extraction import FeatureExtractor


def generate_sample_dataset():
    """
    Generate sample phishing/legitimate URL dataset.
    In production, use real labeled dataset (e.g., from UCI ML Repository).
    """
    
    # Sample legitimate URLs
    legitimate_urls = [
        'https://www.google.com/search?q=python',
        'https://www.github.com/user/repo',
        'https://www.stackoverflow.com/questions',
        'https://www.wikipedia.org/wiki/Python',
        'https://www.amazon.com/s?k=books',
        'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
        'https://www.reddit.com/r/programming/',
        'https://www.twitter.com/username',
        'https://www.facebook.com/profile',
        'https://www.linkedin.com/in/user',
        'https://www.medium.com/@author/article',
        'https://www.kaggle.com/datasets',
        'https://www.coursera.org/learn/course',
        'https://www.udemy.com/course/name',
        'https://www.github.com/trending',
        'https://www.pypi.org/project/django',
        'https://www.docs.djangoproject.com',
        'https://www.python.org/downloads',
        'https://www.npm.org/package/react',
        'https://www.rust-lang.org',
    ] * 5  # Repeat for more data
    
    # Sample phishing URLs
    phishing_urls = [
        'http://secure-login-google.com/verify-account',
        'https://accounts-google-com.verificar.net',
        'http://172.31.24.12/admin/login',
        'https://www.amazon-update-confirm.net/special-offer',
        'http://verify-paypa1-account.com/login',
        'https://secure-bank-alert-now.net/update-password',
        'http://confirm-apple-id.us/verify',
        'https://fb-update-verify.ru/click-here-now',
        'http://199.83.117.25/phishing',
        'https://verify-email-now-com.ml/login',
        'http://secure-signin-account.net',
        'https://alert-urgent-action-required.com/click',
        'http://update-profile-verify.xyz',
        'https://bank-account-locked.net/update-now',
        'http://paypal-resolve-issue.com/signin',
        'https://urgent-confirm-account.net',
        'http://click-verify-now.net/secure',
        'https://update-payment-method.net',
        'http://confirm-identity-check.net',
        'https://reset-password-verify.net/signin',
    ] * 5  # Repeat for more data
    
    # Extract features
    legitimate_features = [FeatureExtractor.extract_features(url) for url in legitimate_urls]
    phishing_features = [FeatureExtractor.extract_features(url) for url in phishing_urls]
    
    # Create dataframe
    feature_names = FeatureExtractor.get_feature_names()
    
    legitimate_df = pd.DataFrame(legitimate_features)
    legitimate_df['label'] = 0  # 0 = Legitimate
    
    phishing_df = pd.DataFrame(phishing_features)
    phishing_df['label'] = 1  # 1 = Phishing
    
    # Combine and shuffle
    df = pd.concat([legitimate_df, phishing_df], ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df


def train_models(df):
    """
    Train multiple models and compare performance.
    
    Args:
        df (pd.DataFrame): Training dataset with features and labels
        
    Returns:
        tuple: (best_model, results_df, scaler)
    """
    
    # Prepare data
    feature_names = FeatureExtractor.get_feature_names()
    X = df[feature_names]
    y = df['label']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Initialize models
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'SVM': SVC(kernel='rbf', probability=True, random_state=42),
    }
    
    # Train and evaluate
    results = []
    trained_models = {}
    best_accuracy = 0
    best_model_name = None
    
    print("\n" + "="*80)
    print("MODEL TRAINING AND EVALUATION")
    print("="*80 + "\n")
    
    for name, model in models.items():
        print(f"Training {name}...")
        
        # Train
        model.fit(X_train_scaled, y_train)
        trained_models[name] = model
        
        # Predict
        y_pred = model.predict(X_test_scaled)
        
        # Evaluate
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        
        results.append({
            'Model': name,
            'Accuracy': f'{accuracy:.4f}',
            'Precision': f'{precision:.4f}',
            'Recall': f'{recall:.4f}',
            'F1-Score': f'{f1:.4f}',
        })
        
        # Track best model
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model_name = name
        
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall: {recall:.4f}")
        print(f"  F1-Score: {f1:.4f}\n")
    
    # Print comparison table
    results_df = pd.DataFrame(results)
    print("\n" + "="*80)
    print("MODEL COMPARISON TABLE")
    print("="*80)
    print(results_df.to_string(index=False))
    print("="*80 + "\n")
    
    print(f"Best Model: {best_model_name} (Accuracy: {best_accuracy:.4f})\n")
    
    return trained_models[best_model_name], results_df, scaler, best_model_name


def save_model(model, scaler, model_name):
    """
    Save trained model and scaler to disk.
    
    Args:
        model: Trained model
        scaler: Feature scaler
        model_name (str): Name of the model for reference
    """
    
    model_dir = BASE_DIR / 'trained_model'
    model_dir.mkdir(exist_ok=True)
    
    # Save model
    model_path = model_dir / 'phishing_model.pkl'
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")
    
    # Save scaler
    scaler_path = model_dir / 'scaler.pkl'
    joblib.dump(scaler, scaler_path)
    print(f"Scaler saved to {scaler_path}")
    
    # Save model info
    info_path = model_dir / 'model_info.txt'
    with open(info_path, 'w') as f:
        f.write(f"Model Type: {model_name}\n")
        f.write(f"Features: {', '.join(FeatureExtractor.get_feature_names())}\n")


def main():
    """Main training pipeline."""
    
    print("Phishing Detection Model Training Pipeline")
    print("="*80)
    
    # Generate dataset
    print("\nGenerating sample dataset...")
    df = generate_sample_dataset()
    print(f"Dataset generated: {len(df)} samples")
    print(f"  Legitimate: {(df['label'] == 0).sum()}")
    print(f"  Phishing: {(df['label'] == 1).sum()}\n")
    
    # Train models
    print("Training multiple models...\n")
    best_model, results_df, scaler, best_model_name = train_models(df)
    
    # Save best model
    print("Saving best model...")
    save_model(best_model, scaler, best_model_name)
    
    print("\n" + "="*80)
    print("Training Complete!")
    print("="*80 + "\n")
    
    return best_model, scaler


if __name__ == '__main__':
    main()
