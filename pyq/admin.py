from django.contrib import admin
from .models import (
    ExamCategory,
    PYQPDFUpload,
    Question,
    pyq_QuizAttempt,
    pyq_QuizAnswer,
)


@admin.register(ExamCategory)
class ExamCategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]


@admin.register(PYQPDFUpload)
class PYQPDFUploadAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "exam",
        "year",
        "tier",
        "shift",
        "contains_solutions",
        "uploaded_at",
    ]
    list_filter = ["exam", "year", "tier", "contains_solutions"]
    search_fields = ["title", "year", "shift", "exam__name"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "question_number",
        "exam",
        "year",
        "tier",
        "detected_subject",
        "correct_answer",
    ]
    list_filter = ["exam", "year", "tier", "detected_subject"]
    search_fields = ["question_text", "explanation"]
    readonly_fields = ["created_at"]


@admin.register(pyq_QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "source_pdf",
        "user",
        "total_questions",
        "answered_questions",
        "correct_answers",
        "wrong_answers",
        "unanswered",
        "score",
        "percentage",
        "started_at",
        "submitted_at",
    ]
    list_filter = ["source_pdf", "started_at", "submitted_at"]
    search_fields = ["source_pdf__title", "user__username"]


@admin.register(pyq_QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "attempt",
        "question",
        "selected_answer",
        "is_correct",
    ]
    list_filter = ["is_correct"]