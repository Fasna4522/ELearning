from django.utils import timezone


from django.shortcuts import render,get_object_or_404, redirect
from django.urls import reverse
from .forms import VideoRatingForm, TrainerRatingForm
from .models import Course, Enrollment, Video, VideoProgress,VideoRating,TrainerRating,Trainer
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import stripe
from django.conf import settings
from datetime import timedelta

stripe.api_key = settings.STRIPE_SECRET_KEY


def course_list(request):
    courses = Course.objects.all()
    return render(request, 'student/course_list.html', {'courses': courses})

def student_dashboard(request):
    enrollments = Enrollment.objects.filter(student=request.user, is_paid=True)

    dashboard_data = []
    for enrollment in enrollments:
        course = enrollment.course
        trainer = course.trainer
        enrolled_at = enrollment.enrolled_at
        duration = course.duration_in_days
        expiry_date = enrolled_at + timedelta(days=duration)
        days_remaining = max((expiry_date - timezone.now()).days, 0)
        videos = Video.objects.filter(course=course)
        watched = VideoProgress.objects.filter(student=request.user, video__in=videos).count()
        total = videos.count()
        progress = int((watched / total) * 100) if total > 0 else 0

        dashboard_data.append({
            'course': course,
            'enrolled_at': enrolled_at,
            'progress': progress,
            'days_remaining': days_remaining,
            'expiry_date': expiry_date.date(),
            'trainer': enrollment.course.trainer,
            'is_enrolled_by_trainer': enrollment.is_enrolled_by_trainer,
        })

    return render(request, 'student/student_index.html', {'dashboard_data': dashboard_data, 'first_name': request.user.first_name,})

@login_required
def purchase_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'inr',
                'unit_amount': int(course.price * 100),  # Stripe uses paise
                'product_data': {
                    'name': course.title,
                },
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=request.build_absolute_uri(
            reverse('payment_success', args=[course.id])
        ),
        cancel_url=request.build_absolute_uri(
            reverse('course_list')
        ),
        metadata={
            'student_id': request.user.id,
            'course_id': course.id
        }
    )

    return redirect(session.url, code=303)


@login_required
def payment_success(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    student = request.user

    enrollment, created = Enrollment.objects.get_or_create(
        student=student,
        course=course,

    )

    enrollment.is_paid = True
    enrollment.payment_method = "stripe"
    enrollment.save()

    if not created:
        messages.info(request, "You had already purchased this course.")
    else:
        messages.success(request, f"You are now enrolled in {course.title}.")

    return redirect('my_courses')


@login_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(student=request.user, is_paid=True)

    course_progress = []
    for enrollment in enrollments:
        course = enrollment.course
        videos = Video.objects.filter(course=course)
        total = videos.count()
        watched = VideoProgress.objects.filter(student=request.user, video__in=videos).count()
        progress = int((watched / total) * 100) if total else 0
        course_progress.append({
            'course': course,
            'enrolled_at': enrollment.enrolled_at,
            'progress': progress,
        })

    return render(request, 'student/my_courses.html', {
        'course_progress': course_progress
    })
@login_required
def mark_video_watched(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    VideoProgress.objects.get_or_create(student=request.user, video=video)
    return redirect('view_course_videos', course_id=video.course.id)

@login_required
def view_course_videos(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrolled = Enrollment.objects.filter(student=request.user, course=course, is_paid=True).exists()
    if not enrolled:
        messages.error(request, "You must purchase this course to access the videos.")
        return redirect('course_list')

    videos = Video.objects.filter(course=course).order_by('created_at')

    if request.method == 'POST':
        video_id = request.POST.get('video_id')
        video = get_object_or_404(Video, id=video_id)
        VideoProgress.objects.get_or_create(student=request.user, video=video)

    watched_video_ids = VideoProgress.objects.filter(
        student=request.user, video__course=course
    ).values_list('video_id', flat=True)

    # Get existing ratings
    video_ratings = {
        r.video_id: r.rating for r in VideoRating.objects.filter(
            student=request.user, video__in=videos
        )
    }
    trainer = course.trainer
    trainer_rating_obj = TrainerRating.objects.filter(trainer=trainer, student=request.user).first()
    trainer_rating = trainer_rating_obj.rating if trainer_rating_obj else 0

    total = videos.count()
    watched = len(watched_video_ids)
    progress_percent = int((watched / total) * 100) if total else 0

    return render(request, 'student/course_videos.html', {
        'course': course,
        'trainer': trainer,
        'videos': videos,
        'watched_video_ids': watched_video_ids,
        'progress_percent': progress_percent,
        'video_ratings': video_ratings,
        'trainer_ratings': {trainer.id: trainer_rating},

    })


@login_required
def rate_video(request, video_id):
    video = get_object_or_404(Video, id=video_id)

    if request.method == 'POST':
        form = VideoRatingForm(request.POST)
        if form.is_valid():
            VideoRating.objects.update_or_create(
                student=request.user,
                video=video,
                defaults={'rating': form.cleaned_data['rating']}
            )
            messages.success(request, "Thanks for rating this video!")
            return redirect('view_course_videos', course_id=video.course.id)
    else:
        form = VideoRatingForm()

    return render(request, 'student/rate_video.html', {'form': form, 'video': video})


@login_required
def rate_trainer(request, trainer_id):
    if request.method == "POST":
        rating = int(request.POST.get("rating", 0))
        course_id = request.POST.get("course_id")  # Required for redirect
        trainer = Trainer.objects.get(id=trainer_id)
        student = request.user

        TrainerRating.objects.update_or_create(
            trainer=trainer,
            student=student,
            defaults={"rating": rating}
        )

        return redirect('view_course_videos', course_id=course_id)


@login_required
def show_purchase_options(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    return render(request, 'student/purchase_course.html', {'course': course})


@login_required
def offline_request(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    student = request.user

    if Enrollment.objects.filter(student=student, course=course).exists():
        messages.info(request, "You already requested or purchased this course.")
        return redirect('my_courses')

    Enrollment.objects.create(student=student, course=course, is_paid=False)
    messages.success(request, "Offline request submitted. Please wait for manager approval.")
    return redirect('my_courses')
