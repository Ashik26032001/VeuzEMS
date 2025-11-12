from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
   
    path('', views.dashboard, name='dashboard'),
    path('login/', views.web_login, name='web_login'),
    path('register/', views.web_register, name='web_register'),
    path('logout/', views.web_logout, name='web_logout'),
    path('profile/', views.profile_view, name='profile'),
    path('change-password/', views.change_password_view, name='change_password'),
    path('update-profile/', views.update_profile, name='update_profile'),
    

    path('forms/', views.form_builder, name='form_builder'),
    path('forms/create-ajax/', views.create_form_ajax, name='create_form_ajax'),
    path('forms/<int:form_id>/update-ajax/', views.update_form_ajax, name='update_form_ajax'),
    path('forms/<int:form_id>/delete-ajax/', views.delete_form_ajax, name='delete_form_ajax'),
    path('forms/<int:form_id>/get-ajax/', views.get_form_ajax, name='get_form_ajax'),
    
   
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/create-ajax/', views.create_employee_ajax, name='create_employee_ajax'),
    path('employees/<int:employee_id>/', views.employee_detail, name='employee_detail'),
    path('employees/<int:employee_id>/edit/', views.employee_edit, name='employee_edit'),
    path('employees/<int:employee_id>/update-ajax/', views.update_employee_ajax, name='update_employee_ajax'),
    path('employees/<int:employee_id>/delete-ajax/', views.delete_employee_ajax, name='delete_employee_ajax'),
    
   
    path('api/register/', views.api_register, name='api_register'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/change-password/', views.api_change_password, name='api_change_password'),
    path('api/profile/', views.api_profile, name='api_profile'),
    path('api/forms/', views.api_form_list_create, name='api_form_list_create'),
    path('api/forms/<int:pk>/', views.api_form_detail, name='api_form_detail'),
    path('api/employees/', views.api_employee_list_create, name='api_employee_list_create'),
    path('api/employees/<int:pk>/', views.api_employee_detail, name='api_employee_detail'),
]
