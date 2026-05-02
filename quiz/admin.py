
from django.contrib import admin
from .models import PDFUpload, Subject, Topic, Question, QuizAttempt
# Register your models here.


admin.site.register(Subject)
admin.site.register(Topic)
admin.site.register(Question)
admin.site.register(QuizAttempt)





from .models import UserProfile
from .models import UserProfile, EmailOTP

admin.site.register(UserProfile)
admin.site.register(EmailOTP)


import pdfplumber
import re
from django.contrib import admin
from .models import PDFUpload, Question


@admin.register(PDFUpload)
class PDFUploadAdmin(admin.ModelAdmin):

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        text = ""

        with pdfplumber.open(obj.file.path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        count = 0

        # Math PDF format
        if "Math" in text:
            lines = text.split("Math")

            for line in lines:
                try:
                    if "A)" in line and "B)" in line and "C)" in line and "D)" in line:

                        question_part = line.split("A)")[0].strip()
                        options_part = line.split("A)")[1]

                        option1 = options_part.split("B)")[0].strip()
                        option2 = options_part.split("B)")[1].split("C)")[0].strip()
                        option3 = options_part.split("C)")[1].split("D)")[0].strip()
                        option4 = options_part.split("D)")[1].split("Ans")[0].strip()

                        answer_match = re.search(r"Ans[:\s]*([A-D])", line)
                        answer = answer_match.group(1) if answer_match else "A"

                        Question.objects.create(
                            topic=obj.topic,
                            question=question_part,
                            option1=option1,
                            option2=option2,
                            option3=option3,
                            option4=option4,
                            correct_answer=answer,
                            difficulty="medium"
                        )

                        count += 1

                except Exception as e:
                    print("Math PDF Error:", e)

        # Current Affairs / Q1 format PDF
        else:
            lines = re.split(r"\n?Q\d+\.", text)

            for line in lines:
                try:
                    if "A)" in line and "B)" in line and "C)" in line and "D)" in line and "Ans:" in line:

                        question_part = line.split("A)")[0].strip()
                        options_part = line.split("A)")[1]

                        option1 = options_part.split("B)")[0].strip()
                        option2 = options_part.split("B)")[1].split("C)")[0].strip()
                        option3 = options_part.split("C)")[1].split("D)")[0].strip()
                        option4 = options_part.split("D)")[1].split("Ans:")[0].strip()

                        answer_match = re.search(r"Ans:\s*([A-D])", line)
                        answer = answer_match.group(1) if answer_match else "A"

                        Question.objects.create(
                            topic=obj.topic,
                            question=question_part,
                            option1=option1,
                            option2=option2,
                            option3=option3,
                            option4=option4,
                            correct_answer=answer,
                            difficulty="medium"
                        )

                        count += 1

                except Exception as e:
                    print("Current Affairs PDF Error:", e)

        print(f"{count} Questions Imported")