from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('update-payment/', views.update_payment, name='update_payment'),
    path('approve/<int:student_id>/<int:course_id>/', views.approve_payment, name='approve_payment'),
    path('mark_payment_done/<int:user_id>/', views.mark_payment_done, name='mark_payment_done'),
    path('manager_dashboard/', views.manager_dashboard, name='manager_dashboard'),
    path('payment/success/<int:course_id>/', views.payment_success, name='payment_success'),
    path('add_course/', views.add_course, name='add_course'),
    path('add_trainer/', views.add_trainer, name='add_trainer'),
    path('assign_trainer/', views.assign_trainer, name='assign_trainer'),
    path('feedback/', views.feedback_overview, name='feedback_overview'),
    path('analyze-progress/', views.analyze_progress, name='analyze_progress'),




    ]