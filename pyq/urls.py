from django.urls import path
from . import views

urlpatterns = [
    path("upload/step1/", views.pyq_upload_step1, name="pyq_upload_step1"),
    path("upload/step2/", views.pyq_upload_step2, name="pyq_upload_step2"),

    path("", views.pyq_list, name="pyq_list"),
    path("<int:pk>/", views.pyq_detail, name="pyq_detail"),
    path("<int:pk>/quiz/", views.start_pyq_quiz, name="start_pyq_quiz"),
    path("<int:pk>/quiz/submit/", views.submit_pyq_quiz, name="submit_pyq_quiz"),
    path("result/<int:attempt_id>/", views.pyq_result, name="pyq_result"),
    path("<int:pk>/reprocess/", views.reprocess_pyq_pdf, name="reprocess_pyq_pdf"),

]