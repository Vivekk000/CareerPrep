import requests

import requests
from django.conf import settings
from .models import GovtUpdate
from .models import GovtUpdate
from django.utils import timezone
from datetime import timedelta

settings.RAPID_API_KEY1

HEADERS = {
    "Content-Type": "application/json",
    "x-rapidapi-host": "sarkari-result.p.rapidapi.com",
    "x-rapidapi-key": settings.RAPID_API_KEY1,
}

def delete_old_govt_updates(days=7):
    old_date = timezone.now() - timedelta(days=days)

    deleted_count, _ = GovtUpdate.objects.filter(
        created_at__lt=old_date
    ).delete()

    print(f"Old updates deleted: {deleted_count}")

def detect_organization(title):
    title_lower = title.lower()

    if "ssc" in title_lower:
        return "SSC"
    elif "upsc" in title_lower:
        return "UPSC"
    elif "railway" in title_lower or "rrb" in title_lower:
        return "Railway"
    elif "ibps" in title_lower or "bank" in title_lower:
        return "Banking"
    elif "police" in title_lower:
        return "Police"
    elif "bpsc" in title_lower:
        return "BPSC"
    elif "uppsc" in title_lower:
        return "UPPSC"
    elif "mpesb" in title_lower:
        return "MPESB"
    else:
        return "Other"


def detect_state(title):
    title_lower = title.lower()

    if "up " in title_lower or "uppsc" in title_lower or "uttar pradesh" in title_lower:
        return "up"
    elif "mp " in title_lower or "mpesb" in title_lower or "madhya pradesh" in title_lower:
        return "mp"
    elif "bihar" in title_lower or "bpsc" in title_lower:
        return "bihar"
    elif "rajasthan" in title_lower or "rssb" in title_lower:
        return "rajasthan"
    elif "maharashtra" in title_lower:
        return "maharashtra"
    elif "delhi" in title_lower:
        return "delhi"
    elif "ssc" in title_lower or "upsc" in title_lower or "rrb" in title_lower or "railway" in title_lower:
        return "all_india"
    else:
        return "other"


def detect_official_link(title):
    title_lower = title.lower()

    if "ssc" in title_lower:
        return "https://ssc.gov.in/"
    elif "upsc" in title_lower:
        return "https://upsc.gov.in/"
    elif "rrb" in title_lower or "railway" in title_lower:
        return "https://www.rrbcdg.gov.in/"
    elif "ibps" in title_lower:
        return "https://www.ibps.in/"
    elif "bpsc" in title_lower:
        return "https://bpsc.bihar.gov.in/"
    elif "uppsc" in title_lower:
        return "https://uppsc.up.nic.in/"
    elif "mpesb" in title_lower:
        return "https://esb.mp.gov.in/"
    elif "rssb" in title_lower or "rajasthan" in title_lower:
        return "https://rssb.rajasthan.gov.in/"
    else:
        return ""


def fetch_and_save_govt_updates():
    delete_old_govt_updates(days=7)
    endpoints = {
        "result": "https://sarkari-result.p.rapidapi.com/results/",
        "job": "https://sarkari-result.p.rapidapi.com/jobs/",
        "admit_card": "https://sarkari-result.p.rapidapi.com/admit-card/",
    }

    for category, url in endpoints.items():
        try:
            response = requests.get(url, headers=HEADERS, timeout=20)

            if response.status_code != 200:
                print(category, response.status_code, response.text[:300])
                continue

            data = response.json().get("data", [])

            for item in data:
                title = item.get("title")
                link = item.get("link")
                date = item.get("last_date") or item.get("date") or ""

                if not title or not link:
                    continue

                GovtUpdate.objects.get_or_create(
                    title=title,
                    category=category,
                    defaults={
                        "link": link,
                        "official_link": detect_official_link(title),
                        "organization": detect_organization(title),
                        "state": detect_state(title),
                        "date": date,
                        "source": "RapidAPI",
                    }
                )

        except Exception as e:
            print(category, "error:", e)


