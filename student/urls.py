from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    path('courses/', views.course_list, name='course_list'),
    path('purchase-options/<int:course_id>/', views.show_purchase_options, name='show_purchase_options'),
    path('purchase/<int:course_id>/', views.purchase_course, name='purchase_course'),
    path('offline-request/<int:course_id>/', views.offline_request, name='offline_request'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('success/<int:course_id>/', views.payment_success, name='payment_success'),
    path('video/<int:video_id>/watched/', views.mark_video_watched, name='mark_video_watched'),
    path('video/<int:video_id>/rate/', views.rate_video, name='rate_video'),
    path('trainer/<int:trainer_id>/rate/', views.rate_trainer, name='rate_trainer'),
    path('course/<int:course_id>/videos/', views.view_course_videos, name='view_course_videos'),
    path('rate-video/<int:video_id>/', views.rate_video, name='rate_video'),
    path('rate-trainer/<int:trainer_id>/', views.rate_trainer, name='rate_trainer'),




]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
