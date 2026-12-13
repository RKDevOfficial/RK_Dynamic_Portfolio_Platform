from django.urls import path
from . import dashboard as d
urlpatterns=[
    path('',d.overview,name='studio_home'),
    path('login/',d.StudioLogin.as_view(),name='studio_login'),
    path('logout/',d.logout_view,name='studio_logout'),
    path('password/',d.staff_only(d.StudioPassword.as_view()),name='studio_password'),
    path('profile/',d.edit_profile,name='studio_profile'),
    path('messages/',d.inbox,name='studio_inbox'),
    path('messages/<int:pk>/<str:action>/',d.message_action,name='studio_message_action'),
    path('content/<str:key>/',d.records,name='studio_records'),
    path('content/<str:key>/new/',d.edit_record,name='studio_create'),
    path('content/<str:key>/<int:pk>/edit/',d.edit_record,name='studio_edit'),
    path('content/<str:key>/<int:pk>/delete/',d.delete_record,name='studio_delete'),
]
