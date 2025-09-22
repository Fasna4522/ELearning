from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('trainer_student_progress/', views.trainer_student_progress, name='trainer_student_progress'),
    path('trainer_dashboard/',views.trainer_dashboard,name='trainer_dashboard'),
    path('students/', views.view_students, name='view_students'),
    path('update_contact/', views.update_trainer_contact, name='update_trainer_contact'),
    path('enroll_student/', views.enroll_single_student, name='enroll_single_student'),
    path('enroll_pending/', views.enroll_students_pending, name='enroll_students_pending'),
    path('enroll_confirm/<int:enrollment_id>/', views.mark_student_enrolled, name='mark_student_enrolled'),
    path('add-video/', views.add_video, name='add_video'),


]