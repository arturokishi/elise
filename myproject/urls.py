from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),  # normal admin URLs
    path('', include('myapp.urls')),  # your app URLs
    path('accounts/', include('django.contrib.auth.urls')),  # auth URLs
]




