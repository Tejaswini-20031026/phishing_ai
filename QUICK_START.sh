#!/bin/bash
# Quick Start Guide

echo "=========================================="
echo "AI-Powered Phishing Detection System"
echo "Quick Start"
echo "=========================================="
echo ""

echo "1. Navigate to project directory:"
echo "   cd phishing_ai"
echo ""

echo "2. Activate virtual environment (Windows):"
echo "   venv\Scripts\activate"
echo ""

echo "3. If you need to train ML models:"
echo "   python train_model.py"
echo ""

echo "4. Run migrations (if database is new):"
echo "   python manage.py migrate"
echo "   python manage.py makemigrations detector"
echo "   python manage.py migrate"
echo ""

echo "5. Start the development server:"
echo "   python manage.py runserver"
echo ""

echo "6. Access the application:"
echo "   Home Page:      http://localhost:8000/"
echo "   Dashboard:      http://localhost:8000/dashboard/"
echo "   History:        http://localhost:8000/history/"
echo "   About:          http://localhost:8000/about/"
echo "   Admin Panel:    http://localhost:8000/admin/"
echo ""

echo "7. API Endpoints:"
echo "   POST /api/predict/       - Make prediction"
echo "   GET  /api/statistics/    - Get stats"
echo "   GET  /api/history/       - Get history"
echo ""

echo "=========================================="
echo "✅ Project is ready to use!"
echo "=========================================="
