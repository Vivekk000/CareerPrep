from django.contrib import admin
from .models import NewsCategory, CurrentAffair, CurrentAffairMCQ

# Register your models here.

@admin.register(NewsCategory)
class NewsCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(CurrentAffair)
class CurrentAffairAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "language", "source", "news_date", "is_active")
    list_filter = ("language", "category", "news_date", "is_active")
    search_fields = ("title", "description", "source")
    ordering = ("-news_date",)


@admin.register(CurrentAffairMCQ)
class CurrentAffairMCQAdmin(admin.ModelAdmin):
    list_display = ("question", "current_affair", "correct_answer")
    search_fields = ("question", "current_affair__title")





# Additional admin for GovtUpdate model

from django.contrib import admin
from .models import GovtUpdate, SavedGovtUpdate

@admin.register(GovtUpdate)
class GovtUpdateAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'organization', 'state', 'date')
    list_filter = ('category', 'organization', 'state')
    search_fields = ('title', 'organization')
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'category', 'organization', 'state')
        }),
        ('Links', {
            'fields': ('link', 'official_link')
        }),
        ('Job Details', {
            'fields': (
                'qualification',
                'age_limit',
                'total_posts',
                'application_fee',
                'important_dates',
                'selection_process',
            )
        }),
        ('Other Info', {
            'fields': ('date', 'source')
        }),
    )


@admin.register(SavedGovtUpdate)
class SavedGovtUpdateAdmin(admin.ModelAdmin):
    list_display = ('user', 'update', 'saved_at')
    search_fields = ('user__username', 'update__title')