from django.urls import path
from . import views
urlpatterns = [path('',views.home,name='home'),path('projects/<slug:slug>/',views.project_detail,name='project_detail'),path('cv/',views.download_cv,name='download_cv')]
