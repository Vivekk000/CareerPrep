import requests
from datetime import date

from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime

from current_affairs.models import NewsCategory, CurrentAffair, CurrentAffairMCQ
from current_affairs.ai_mcq import generate_mcq_from_news
from quiz_project.quiz_project import settings


settings.API_KEY    # API key for gnews.io, used in fetch_news command to fetch current affairs news and create MCQs.


from datetime import date, timedelta

today = date.today()
keep_days = today - timedelta(days=1)


CurrentAffair.objects.filter(news_date__lt=keep_days).delete()




class Command(BaseCommand):
    help = "Fetch daily current affairs news in Hindi and English and generate MCQs"

    def handle(self, *args, **kwargs):
        languages = ["en", "hi"]
        categories = ["general", "nation", "business", "sports", "science"]

        total_saved = 0
        total_mcq_created = 0

        for lang in languages:
            for api_category in categories:
                url = "https://gnews.io/api/v4/top-headlines"

                params = {
                    "category": api_category,
                    "lang": lang,
                    "country": "in",
                    "max": 5,
                    "apikey": settings.API_KEY,
                }

                response = requests.get(url, params=params)

                if response.status_code != 200:
                    self.stdout.write(
                        self.style.ERROR(f"API Error: {response.status_code} | {response.text}")
                    )
                    continue

                data = response.json()
                articles = data.get("articles", [])

                category_obj, _ = NewsCategory.objects.get_or_create(
                    name=api_category.title()
                )

                for item in articles:
                    title = item.get("title")
                    description = item.get("description")
                    news_url = item.get("url")
                    image_url = item.get("image")
                    published_at = item.get("publishedAt")
                    source = item.get("source", {}).get("name")

                    if not title:
                        continue

                    if published_at:
                        dt = parse_datetime(published_at)
                        news_date = dt.date() if dt else date.today()
                    else:
                        news_date = date.today()

                    obj, created = CurrentAffair.objects.update_or_create(
                        title=title,
                        language=lang,
                        defaults={
                            "category": category_obj,
                            "description": description,
                            "source": source,
                            "url": news_url,
                            "image_url": image_url,
                            "news_date": news_date,
                            "is_active": True,
                        }
                    )

                    if created:
                        total_saved += 1

                    # MCQ auto generate
                    if description and not obj.mcqs.exists():
                        try:
                            mcq_data = generate_mcq_from_news(
                                title=title,
                                description=description,
                                language=lang
                            )

                            CurrentAffairMCQ.objects.create(
                                current_affair=obj,
                                question=mcq_data["question"],
                                option1=mcq_data["option1"],
                                option2=mcq_data["option2"],
                                option3=mcq_data["option3"],
                                option4=mcq_data["option4"],
                                correct_answer=mcq_data["correct_answer"],
                                explanation=mcq_data.get("explanation", ""),
                            )

                            total_mcq_created += 1

                            self.stdout.write(
                                self.style.SUCCESS(f"MCQ created for: {title}")
                            )

                        except Exception as e:
                            self.stdout.write(
                                self.style.WARNING(
                                    f"MCQ not generated for {title}: {e}"
                                )
                            )

        if total_saved > 0:
         self.stdout.write(
         self.style.SUCCESS(
            f"{total_saved} news saved successfully. {total_mcq_created} MCQs created."
         )
    )