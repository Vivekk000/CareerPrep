from django.urls import path
from . import views

urlpatterns = [
    path("", views.current_affairs_list, name="current_affairs"),
    path("mcqs/", views.current_affairs_mcqs, name="current_affairs_mcqs"),
    path('govt-updates/', views.govt_updates, name='govt_updates'),
    path('update/<int:id>/', views.govt_update_detail, name='govt_update_detail'),
    path('save-update/<int:id>/', views.toggle_save_update, name='toggle_save_update'),
]