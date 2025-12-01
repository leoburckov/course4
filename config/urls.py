from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from mailing.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('', include('mailing.urls')),
    path('users/', include('users.urls')),  # Добавьте эту строку
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
