from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/v1/section-a/', views.section_a_collection, name='section_a_collection'),
    path('api/v1/section-a/<uuid:id>/', views.section_a_detail, name='section_a_detail'),
    path('api/v1/section-b/scale/', views.section_b_scale_collection, name='section_b_scale_collection'),
    path('api/v1/section-b/scale/<int:score>/', views.section_b_scale_detail, name='section_b_scale_detail'),
    path('api/v1/section-b/scores/', views.section_b_score_collection, name='section_b_score_collection'),
    path('api/v1/section-b/scores/summary/<uuid:evaluation_id>/', views.section_b_score_summary, name='section_b_score_summary'),
    path('api/v1/section-b/scores/<uuid:id>/', views.section_b_score_detail, name='section_b_score_detail'),
    path('api/v1/section-c/', views.section_c_collection, name='section_c_collection'),
    path('api/v1/section-c/<uuid:id>/', views.section_c_detail, name='section_c_detail'),
    path('api/v1/section-d/indicators/', views.section_d_indicators, name='section_d_indicators'),
    path('api/v1/section-d/entries/', views.section_d_collection, name='section_d_collection'),
    path('api/v1/section-d/summary/<uuid:evaluation_id>/', views.section_d_summary, name='section_d_summary'),
    path('api/v1/section-d/entries/<uuid:id>/', views.section_d_detail, name='section_d_detail'),
]
