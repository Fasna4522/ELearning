from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import loginUser

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', loginUser,name='login'),
    path("accounts/",include("accounts.urls")),
    path('student/',include('student.urls')),
    path('trainer/',include('trainer.urls')),
    path('manager/',include('manager.urls')),

]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
