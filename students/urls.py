from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Dashboard & Courses
    path('dashboard/', views.dashboard, name='dashboard'),
    path('courses/', views.manage_courses, name='manage_courses'),

    # Active & Inactive Students
    path('students/', views.student_list, name='student_list'),
    path('students/inactive/', views.inactive_students, name='inactive_students'),
    path('register/', views.register_student, name='register_student'),
    
    path('student/<int:pk>/', views.student_detail, name='student_detail'),
    path('student/<int:pk>/delete/', views.delete_student, name='delete_student'),
    path('student/<int:pk>/restore/', views.restore_student, name='restore_student'),
]