from django.contrib import admin
from accounts.models import Users
from .models import Course, Video, VideoProgress, VideoRating, Trainer, TrainerRating


class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')

class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'duration_in_days')

admin.site.register(Course)

try:
    admin.site.unregister(Trainer)
except admin.sites.NotRegistered:
    pass

@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            kwargs["queryset"] = Users.objects.filter(role='trainer')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(TrainerRating)
class TrainerRatingAdmin(admin.ModelAdmin):
    list_display = ['student', 'trainer', 'rating', 'rated_at']

admin.site.register(VideoProgress)
admin.site.register(VideoRating)
