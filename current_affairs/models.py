
from django.db import models
from django.utils.text import slugify
# Create your models here.



class NewsCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)

    class Meta:
        verbose_name_plural = "News Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class CurrentAffair(models.Model):
    LANGUAGE_CHOICES = [
        ("en", "English"),
        ("hi", "Hindi"),
    ]

    category = models.ForeignKey(
        NewsCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    language = models.CharField(
        max_length=10,
        choices=LANGUAGE_CHOICES,
        default="en"
    )

    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    source = models.CharField(max_length=200, blank=True, null=True)
    url = models.URLField(max_length=500, blank=True, null=True)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    news_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-news_date", "-created_at"]
        unique_together = ("title", "language")

    def __str__(self):
        return self.title


class CurrentAffairMCQ(models.Model):
    ANSWER_CHOICES = [
        ("option1", "Option 1"),
        ("option2", "Option 2"),
        ("option3", "Option 3"),
        ("option4", "Option 4"),
    ]

    current_affair = models.ForeignKey(
        CurrentAffair,
        on_delete=models.CASCADE,
        related_name="mcqs"
    )

    question = models.TextField()
    option1 = models.CharField(max_length=250)
    option2 = models.CharField(max_length=250)
    option3 = models.CharField(max_length=250)
    option4 = models.CharField(max_length=250)
    correct_answer = models.CharField(max_length=20, choices=ANSWER_CHOICES)
    explanation = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question






# Model to store government updates like latest jobs, results, admit cards, etc.

from django.db import models
from django.contrib.auth.models import User

class GovtUpdate(models.Model):
    CATEGORY_CHOICES = (
        ('job', 'Latest Job'),
        ('result', 'Result'),
        ('admit_card', 'Admit Card'),
    )

    STATE_CHOICES = (
        ('all_india', 'All India'),
        ('up', 'Uttar Pradesh'),
        ('mp', 'Madhya Pradesh'),
        ('bihar', 'Bihar'),
        ('rajasthan', 'Rajasthan'),
        ('maharashtra', 'Maharashtra'),
        ('delhi', 'Delhi'),
        ('other', 'Other'),
    )

    title = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)

    link = models.URLField()
    official_link = models.URLField(blank=True, null=True)

    organization = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=30, choices=STATE_CHOICES, default='all_india')

    qualification = models.CharField(max_length=255, blank=True, null=True)
    age_limit = models.CharField(max_length=100, blank=True, null=True)
    total_posts = models.CharField(max_length=50, blank=True, null=True)
    application_fee = models.CharField(max_length=100, blank=True, null=True)
    selection_process = models.TextField(blank=True, null=True)
    important_dates = models.TextField(blank=True, null=True)

    date = models.CharField(max_length=100, blank=True, null=True)
    source = models.CharField(max_length=100, default="RapidAPI")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('title', 'category')

    def __str__(self):
        return self.title


class SavedGovtUpdate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    update = models.ForeignKey(GovtUpdate, on_delete=models.CASCADE, related_name='saved_by')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'update')

    def __str__(self):
        return f"{self.user.username} - {self.update.title}"