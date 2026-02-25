"""
URL routing for detector app.
"""

from django.urls import path
from detector import views, api_views

urlpatterns = [
    # Web views
    path('', views.index, name='index'),
    path('predict/<str:url>/', views.predict, name='predict'),
    path('predict/', views.predict, name='predict_form'),
    path('history/', views.history, name='history'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('about/', views.about, name='about'),
    
    # API endpoints
    path('api/predict/', api_views.predict_api, name='api_predict'),
    path('api/statistics/', api_views.statistics_api, name='api_statistics'),
    path('api/history/', api_views.history_api, name='api_history'),
]
