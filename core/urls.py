from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('', views.home, name='home'),
    path('add-lesson/', views.add_lesson, name='add_lesson'),
    path('reports/', views.reports, name='reports'),
    path('profile/', views.profile, name='profile'),
    path('lesson-type/<int:pk>/delete/', views.delete_lesson_type, name='delete_lesson_type'),
    path('lesson-conducted/<int:pk>/delete/', views.delete_lesson_conducted, name='delete_lesson_conducted'),
]