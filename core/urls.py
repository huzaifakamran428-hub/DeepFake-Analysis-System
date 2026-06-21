from django.urls import path
from . import views

urlpatterns = [
    path('', views.base_view, name='base'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('dataset/', views.dataset_explorer, name='dataset'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path('profile/', views.profile_view, name='profile'),
    path('graphs/', views.graphs_view, name='graphs'),
    path('reports/download/', views.download_report, name='download_report'),
    path('reports/', views.reports_view, name='reports'),
]