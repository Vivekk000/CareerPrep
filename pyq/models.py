from django.db import models
from django.contrib.auth.models import User


class ExamCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Exam Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PYQPDFUpload(models.Model):
    TIER_CHOICES = [
        ("tier1", "Tier 1"),
        ("tier2", "Tier 2"),
        ("mixed", "Mixed"),
    ]

    exam = models.ForeignKey(
        ExamCategory,
        on_delete=models.CASCADE,
        related_name="papers"
    )
    year = models.CharField(max_length=10)
    shift = models.CharField(max_length=100, blank=True, null=True)
    title = models.CharField(max_length=255)
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default="tier1")

    question_pdf = models.FileField(upload_to="pyq/questions/")
    contains_solutions = models.BooleanField(default=False)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.exam.name} - {self.year} - {self.title}"


class Question(models.Model):
    SUBJECT_CHOICES = [
        ("reasoning", "Reasoning"),
        ("gk", "General Awareness"),
        ("maths", "Maths"),
        ("english", "English"),
        ("unknown", "Unknown"),
    ]

    TIER_CHOICES = [
        ("tier1", "Tier 1"),
        ("tier2", "Tier 2"),
    ]

    exam = models.ForeignKey(
        ExamCategory,
        on_delete=models.CASCADE,
        related_name="questions"
    )
    source_pdf = models.ForeignKey(
        PYQPDFUpload,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    year = models.CharField(max_length=10, blank=True, null=True)
    shift = models.CharField(max_length=100, blank=True, null=True)
    tier = models.CharField(max_length=10, choices=TIER_CHOICES, default="tier1")

    question_number = models.IntegerField(blank=True, null=True)
    detected_subject = models.CharField(
        max_length=20,
        choices=SUBJECT_CHOICES,
        default="unknown"
    )

    question_text = models.TextField()
    option1 = models.TextField(blank=True, null=True)
    option2 = models.TextField(blank=True, null=True)
    option3 = models.TextField(blank=True, null=True)
    option4 = models.TextField(blank=True, null=True)

    correct_answer = models.CharField(max_length=20, blank=True, null=True)
    explanation = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["question_number", "id"]
        unique_together = ("source_pdf", "question_number")

    def __str__(self):
        q_no = self.question_number if self.question_number else "?"
        return f"Q{q_no} - {self.question_text[:60]}"


class pyq_QuizAttempt(models.Model):
    source_pdf = models.ForeignKey(
        PYQPDFUpload,
        on_delete=models.CASCADE,
        related_name="attempts"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pyq_attempts"
    )

    total_questions = models.IntegerField(default=0)
    answered_questions = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    wrong_answers = models.IntegerField(default=0)
    unanswered = models.IntegerField(default=0)

    score = models.FloatField(default=0)
    percentage = models.FloatField(default=0)

    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Attempt #{self.id} - {self.source_pdf.title}"


class pyq_QuizAnswer(models.Model):
    attempt = models.ForeignKey(
        pyq_QuizAttempt,
        on_delete=models.CASCADE,
        related_name="answers"
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="attempt_answers"
    )

    selected_answer = models.CharField(max_length=20, blank=True, null=True)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"Attempt {self.attempt.id} - Q{self.question.question_number}"