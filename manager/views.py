from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from .forms import UpdatePaymentForm, TrainerForm, TrainerAssignmentForm
from student.models import Enrollment, Course, Trainer, TrainerRating, VideoRating, VideoProgress
from accounts.models import Users
from django.contrib.auth import get_user_model
User = get_user_model()


@login_required
def update_payment(request):
    enrollments = Enrollment.objects.select_related('student', 'course').all()
    return render(request, 'manager/update_payment.html', {'enrollments': enrollments})


def mark_payment_done(request, user_id):
    student = get_object_or_404(User, id=user_id)
    student.payment_status = "Paid"
    student.payment_method = "offline"
    student.save()
    return redirect('update_payment')



@login_required
def payment_success(request, course_id):
    student = request.user
    course = get_object_or_404(Course, id=course_id)

    enrollment, created = Enrollment.objects.get_or_create(
        student=student,
        course=course
    )

    # Mark as paid via Stripe
    enrollment.is_paid = True
    enrollment.payment_method = "stripe"
    enrollment.save()
    messages.success(request, f"✅ Payment Successful! You have been successfully enrolled in: {course.title}")
    return redirect('my_courses')


@login_required
def approve_payment(request, student_id, course_id):
    try:
        enrollment = Enrollment.objects.get(student_id=student_id, course_id=course_id, is_paid=False)
        enrollment.is_paid = True
        enrollment.save()
        messages.success(request, f"✅ Payment approved for {enrollment.student.get_full_name()} - {enrollment.course.title}")
    except Enrollment.DoesNotExist:
        messages.error(request, "❌ Enrollment not found or already approved.")

    return redirect('update_payment')



def manager_dashboard(request):
    students = User.objects.filter(role='student')
    trainers = User.objects.filter(role='trainer')
    courses = Course.objects.all()
    pending_count = Enrollment.objects.filter(is_paid=False).count()

    context = {
        'manager_name': request.user.first_name,
        'student_count': students.count(),
        'trainer_count': trainers.count(),
        'course_count': courses.count(),
        'pending_count': pending_count,
    }
    return render(request, 'manager/manager_index.html', context)

def add_course(request):
    if request.method == 'POST':
        course_name = request.POST.get('title')
        course_fee = request.POST.get('price')
        duration = request.POST.get('duration_in_days')

        if course_name and course_fee and duration:
            Course.objects.create(
                title=course_name,
                price=course_fee,
                duration_in_days=duration
            )
            messages.success(request, 'Course added successfully!')
            return redirect('add_course')
        else:
            messages.error(request, 'Please fill out all fields.')

    return render(request, 'manager/add_course.html')


def add_trainer(request):
    trainer_users = User.objects.filter(role='trainer')

    if request.method == 'POST':
        user_id = request.POST.get('user')
        if user_id:
            try:
                user = User.objects.get(id=user_id)

                # ✅ Check user is trainer
                if user.role != 'trainer':
                    messages.error(request, "❌ Error: Selected user is not registered as a trainer.")
                    return redirect('add_trainer')

                # ✅ Check if Trainer exists
                try:
                    trainer = Trainer.objects.get(user=user)
                    form = TrainerForm(request.POST, instance=trainer)
                    created = False
                except Trainer.DoesNotExist:
                    trainer = Trainer(user=user)
                    form = TrainerForm(request.POST, instance=trainer)
                    created = True

                if form.is_valid():
                    form.save()
                    if created:
                        messages.success(request, "✅ Trainer added successfully.")
                    else:
                        messages.success(request, "✅ Trainer details updated successfully.")
                    return redirect('assign_trainer')
                else:
                    messages.error(request, "❌ Please correct the form errors.")

            except User.DoesNotExist:
                messages.error(request, "❌ Error: Selected user does not exist.")
                return redirect('add_trainer')

    else:
        form = TrainerForm()

    return render(request, 'manager/add_trainer.html', {
        'form': form,
        'trainer_users': trainer_users
    })


def assign_trainer(request):
    if request.method == 'POST':
        course_id = request.POST.get('course')
        trainer_id = request.POST.get('trainer')
        try:
            course = Course.objects.get(id=course_id)
            trainer = Trainer.objects.get(user_id=trainer_id)
            course.trainer = trainer
            course.save()
            messages.success(request, "Trainer assigned successfully.")
            return redirect('assign_trainer')
        except Exception as e:
            messages.error(request, f"Error assigning trainer: {e}")

    trainers = Users.objects.filter(role='trainer')
    courses = Course.objects.all()

    return render(request, 'manager/assign_trainer.html', {
        'courses': courses,
        'trainers': trainers,
    })


def is_manager(user):
    return user.is_authenticated and user.role == 'manager'

@login_required
@user_passes_test(is_manager)
def feedback_overview(request):
    trainer_feedback = TrainerRating.objects.select_related('trainer', 'student')
    video_feedback = VideoRating.objects.select_related('video', 'student')

    context = {
        'trainer_feedback': trainer_feedback,
        'video_feedback': video_feedback
    }
    return render(request, 'manager/feedback_overview.html', context)


@login_required
@user_passes_test(is_manager)
def analyze_progress(request):
    enrollments = Enrollment.objects.select_related('student', 'course')
    progress_data = []

    for enrollment in enrollments:
        student = enrollment.student
        course = enrollment.course
        total_videos = course.video_set.count()
        watched_videos = VideoProgress.objects.filter(
            student=student,
            video__course=course
        ).count()

        progress_percentage = 0
        if total_videos > 0:
            progress_percentage = round((watched_videos / total_videos) * 100)

        progress_data.append({
            'student': student.get_full_name(),
            'course': course.title,
            'watched': watched_videos,
            'total': total_videos,
            'progress': progress_percentage
        })

    return render(request, 'manager/analyze_progress.html', {'progress_data': progress_data})
