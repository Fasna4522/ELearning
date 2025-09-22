from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404

from .forms import TrainerContactForm, EnrollStudentForm
from .models import Video, VideoWatch
from student.models import Course, Trainer, Enrollment, VideoProgress
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist

from django.http import HttpResponseForbidden
from functools import wraps
User = get_user_model()

def view_students(request):
    trainer = request.user.trainer
    enrollments = Enrollment.objects.filter(course__trainer=trainer, is_paid=True).select_related('student', 'course')

    student_data = []
    for enrollment in enrollments:
        videos = enrollment.course.video_set.all().count()
        watched = enrollment.student.videoprogress_set.filter(video__course=enrollment.course).count()
        progress = int((watched / videos) * 100) if videos > 0 else 0

        student_data.append({
            'student': enrollment.student,
            'course': enrollment.course,
            'enrolled_at': enrollment.enrolled_at,
            'progress': progress,
            'is_paid': enrollment.is_paid,  # ✅ include this
        })

    return render(request, 'trainer/view_students.html', {'student_data': student_data})


def trainer_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if hasattr(request.user, 'trainer'):
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Only trainers can access this page.")
    return _wrapped_view




def trainer_student_progress(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role != 'trainer':
        messages.error(request, "Access denied. Only trainers can view this page.")
        return redirect('login')  # or manager/student homepage

    try:
        trainer = request.user.trainer
    except ObjectDoesNotExist:
        messages.error(request, "Trainer profile not found.")
        return redirect('login')

    courses = Course.objects.filter(trainer=trainer)
    student_progress_data = []

    for course in courses:
        enrollments = Enrollment.objects.filter(course=course, is_paid=True).select_related('student')
        videos = Video.objects.filter(course=course)
        video_count = videos.count()

        for enrollment in enrollments:
            student = enrollment.student
            watched_count = VideoWatch.objects.filter(
                video__in=videos,
                student=student,
                watched=True
            ).count()

            progress_percentage = (watched_count / video_count) * 100 if video_count else 0

            student_progress_data.append({
                'student': student,
                'course': course,
                'progress': round(progress_percentage, 2),
            })

    return render(request, 'trainer/student_progress.html', {
        'student_progress_data': student_progress_data
    })


def trainer_dashboard(request):
    trainer = request.user.trainer
    courses = Course.objects.filter(trainer=trainer)
    course_count = courses.count()
    student_count = Enrollment.objects.filter(course__in=courses, is_paid=True).count()
    pending_enrollments = Enrollment.objects.filter(course__in=courses, is_paid=True, is_enrolled_by_trainer=False).count()

    return render(request, 'trainer/trainer_index.html', {
        'first_name': request.user.first_name,
        'course_count': course_count,
        'student_count': student_count,
        'pending_enrollments': pending_enrollments,
    })


@login_required
def update_trainer_contact(request):
    if request.user.role != 'trainer':
        return redirect('home')

    if request.method == 'POST':
        form = TrainerContactForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('trainer_dashboard')  # or success message
    else:
        form = TrainerContactForm(instance=request.user)

    return render(request, 'trainer/update_contact.html', {'form': form})

def enroll_single_student(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        course_id = request.POST.get('course_id')

        student = get_object_or_404(User, id=student_id, role='student')
        course = get_object_or_404(Course, id=course_id)

        enrollment = get_object_or_404(Enrollment, student=student, course=course)

        if enrollment.is_paid and not enrollment.is_enrolled_by_trainer:
            enrollment.is_enrolled_by_trainer = True
            enrollment.save()
            messages.success(request, f"{student.get_full_name()} enrolled by trainer.")
        else:
            messages.info(request, "Already enrolled or not paid.")

    return redirect('view_students')

#
# def enroll_students_pending(request):
#     trainer = request.user.trainer
#     pending_enrollments = Enrollment.objects.filter(course__trainer=trainer, is_paid=True, is_enrolled_by_trainer=False)
#     return render(request, 'trainer/enroll_pending_students.html', {'enrollments': pending_enrollments})

def enroll_by_trainer(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        course_id = request.POST.get('course_id')
        student = get_object_or_404(User, id=student_id)
        course = get_object_or_404(Course, id=course_id)

        enrollment = Enrollment.objects.get(student=student, course=course)
        enrollment.is_enrolled_by_trainer = True
        enrollment.save()
        messages.success(request, f"{student.get_full_name()} enrolled by trainer successfully.")

    return redirect('view_students')

@login_required
def enroll_students_pending(request):
    trainer = request.user.trainer
    # Students who paid but not yet enrolled by trainer
    pending_enrollments = Enrollment.objects.filter(
        course__trainer=trainer,
        is_paid=True,
        is_enrolled_by_trainer=False
    )
    return render(request, 'trainer/enroll_pending_students.html', {'enrollments': pending_enrollments})


@login_required
def mark_student_enrolled(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment,
        id=enrollment_id,
        course__trainer=request.user.trainer
    )

    enrollment.is_enrolled_by_trainer = True
    enrollment.save()
    messages.success(request, f"{enrollment.student.get_full_name()} successfully enrolled.")
    return redirect('enroll_students_pending')


def add_video(request):
    try:
        trainer = request.user.trainer
    except:
        messages.error(request, "Only trainers can add videos.")
        return redirect('trainer_dashboard')

    courses = Course.objects.filter(trainer=request.user.trainer)

    if request.method == 'POST':
        title = request.POST.get('title')
        course_id = request.POST.get('course')
        order = request.POST.get('order', 0)
        video_file = request.FILES.get('video_file')

        if not (title and course_id and video_file):
            messages.error(request, "All fields are required.")
            return redirect('add_video')

        course = get_object_or_404(Course, id=course_id, trainer=trainer)

        Video.objects.create(
            title=title,
            course=course,
            video_file=video_file,
            order=order
        )
        messages.success(request, "Video uploaded successfully!")
        return redirect('trainer_dashboard')

    return render(request, 'trainer/add_video.html', {'courses': courses})