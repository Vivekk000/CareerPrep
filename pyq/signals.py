from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import PYQPDFUpload
from .pdf_handler import extract_questions_from_pdf


@receiver(post_save, sender=PYQPDFUpload)
def process_pdf_after_upload(sender, instance, created, **kwargs):
    """
    Upload hone ke baad PDF parse karo.
    Dubara save par duplicate parse na ho.
    """
    if not created:
        return

    if not instance.question_pdf:
        return

    if instance.questions.exists():
        return

    extract_questions_from_pdf(instance)