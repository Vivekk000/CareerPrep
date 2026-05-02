
from django.shortcuts import render
from .models import CurrentAffair, NewsCategory
# Create your views here.


def current_affairs_list(request):
    lang = request.GET.get("lang", "en")
    category_slug = request.GET.get("category")

    news = CurrentAffair.objects.filter(
        language=lang,
        is_active=True
    )

    if category_slug:
        news = news.filter(category__slug=category_slug)

    news = news.order_by("-news_date", "-created_at")

    categories = NewsCategory.objects.all()

    return render(request, "current_affairs/current_affairs.html", {
        "news": news,
        "categories": categories,
        "selected_lang": lang,
        "selected_category": category_slug,
    })

from django.shortcuts import render
from .models import CurrentAffairMCQ, NewsCategory


def current_affairs_mcqs(request):
    lang = request.GET.get("lang", "hi")
    category_slug = request.GET.get("category")

    mcqs = CurrentAffairMCQ.objects.filter(
        current_affair__language=lang,
        current_affair__is_active=True
    ).select_related("current_affair", "current_affair__category").order_by("-created_at")

    if category_slug:
        mcqs = mcqs.filter(current_affair__category__slug=category_slug)

    categories = NewsCategory.objects.all()

    return render(request, "current_affairs/mcqs.html", {
        "mcqs": mcqs,
        "categories": categories,
        "selected_lang": lang,
        "selected_category": category_slug,
    })




# Additional view for GovtUpdate

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib import messages

from .models import GovtUpdate, SavedGovtUpdate
from .utils import fetch_and_save_govt_updates


def govt_updates(request):
    fetch_and_save_govt_updates()

    updates = GovtUpdate.objects.all().order_by('-id')

    search = request.GET.get('search')
    category = request.GET.get('category')
    organization = request.GET.get('organization')
    state = request.GET.get('state')

    if search:
        updates = updates.filter(
            Q(title__icontains=search) |
            Q(organization__icontains=search)
        )

    if category:
        updates = updates.filter(category=category)

    if organization:
        updates = updates.filter(organization=organization)

    if state:
        updates = updates.filter(state=state)

    saved_ids = []
    if request.user.is_authenticated:
        saved_ids = SavedGovtUpdate.objects.filter(
            user=request.user
        ).values_list('update_id', flat=True)

    return render(request, 'current_affairs/govt_updates.html', {
        'updates': updates,
        'saved_ids': saved_ids,
        'search': search,
        'category': category,
        'organization': organization,
        'state': state,
    })


def govt_update_detail(request, id):
    item = get_object_or_404(GovtUpdate, id=id)

    is_saved = False
    if request.user.is_authenticated:
        is_saved = SavedGovtUpdate.objects.filter(user=request.user, update=item).exists()

    return render(request, 'current_affairs/detail.html', {
        'item': item,
        'is_saved': is_saved,
    })


@login_required
def toggle_save_update(request, id):
    item = get_object_or_404(GovtUpdate, id=id)

    saved, created = SavedGovtUpdate.objects.get_or_create(
        user=request.user,
        update=item
    )

    if not created:
        saved.delete()
        messages.success(request, "Removed from saved updates.")
    else:
        messages.success(request, "Saved successfully.")

    return redirect(request.META.get('HTTP_REFERER', 'govt_updates'))


@login_required
def saved_updates(request):
    saved_items = SavedGovtUpdate.objects.filter(
        user=request.user
    ).select_related('update').order_by('-saved_at')

    return render(request, 'current_affairs/saved_updates.html', {
        'saved_items': saved_items
    })