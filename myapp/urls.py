from django.urls import path
from . import views
from .views import home

urlpatterns = [
    path('', views.home, name='home'),
    path("download-template/", views.download_excel_template, name="download_excel_template"),
    # puedes agregar otras rutas aquí como: path("", views.home, name="home"),
]




