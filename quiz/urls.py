from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('subjects/', views.subject_list, name='subjects'),
    path('topics/<int:subject_id>/', views.topic_list, name='topics'),
    path('quiz/<int:topic_id>/', views.start_quiz, name='quiz'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('progress/', views.progress_chart, name='progress'),
    path('profile/', views.user_profile, name='profile'),
    path('come.html', views.coming_soon, name='coming_soon'),
    path('', views.signup_view, name='signup'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('resend-otp/', views.resend_otp_view, name='resend_otp'),
    path('logout/', views.logout_view, name='logout'),

]


from django.conf import settings
from django.conf.urls.static import static

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)