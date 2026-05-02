

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .models import ExamCategory, PYQPDFUpload, Question, pyq_QuizAttempt, pyq_QuizAnswer
   
from .pdf_handler import extract_questions_from_pdf




QUIZ_DURATION_MINUTES = 60

# Create your views here.
@staff_member_required
def pyq_upload_step1(request):
    """
    Page 1:
    Exam + Year + Tier + Shift + Title + Contains Solutions
    """
    exams = ExamCategory.objects.all().order_by("name")

    if request.method == "POST":
        exam_id = request.POST.get("exam")
        year = (request.POST.get("year") or "").strip()
        tier = (request.POST.get("tier") or "").strip()
        shift = (request.POST.get("shift") or "").strip()
        title = (request.POST.get("title") or "").strip()
        contains_solutions = request.POST.get("contains_solutions") == "on"

        errors = []

        if not exam_id:
            errors.append("Exam is required.")
        if not year:
            errors.append("Year is required.")
        if not tier:
            errors.append("Tier is required.")
        if not title:
            errors.append("Title is required.")

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            request.session["pyq_step1"] = {
                "exam_id": exam_id,
                "year": year,
                "tier": tier,
                "shift": shift,
                "title": title,
                "contains_solutions": contains_solutions,
            }
            return redirect("pyq_upload_step2")

    return render(request, "pyq/upload_step1.html", {
        "exams": exams
    })


@staff_member_required
def pyq_upload_step2(request):
    """
    Page 2:
    PDF upload
    """
    step1_data = request.session.get("pyq_step1")
    if not step1_data:
        messages.error(request, "Please complete Step 1 first.")
        return redirect("pyq_upload_step1")

    exam = get_object_or_404(ExamCategory, id=step1_data["exam_id"])

    if request.method == "POST":
        question_pdf = request.FILES.get("question_pdf")

        if not question_pdf:
            messages.error(request, "Question PDF is required.")
            return render(request, "pyq/upload_step2.html", {
                "step1_data": step1_data,
                "exam": exam,
            })

        paper = PYQPDFUpload.objects.create(
            exam=exam,
            year=step1_data["year"],
            tier=step1_data["tier"],
            shift=step1_data.get("shift", ""),
            title=step1_data["title"],
            contains_solutions=step1_data.get("contains_solutions", False),
            question_pdf=question_pdf,
        )

        # Signal already parse karega, but optional manual retry yahan kar sakte ho
        # Agar signal issue ho to uncomment:
        # extract_questions_from_pdf(paper)

        request.session.pop("pyq_step1", None)
        messages.success(request, "PYQ PDF uploaded successfully.")
        return redirect("pyq_detail", pk=paper.pk)

    return render(request, "pyq/upload_step2.html", {
        "step1_data": step1_data,
        "exam": exam,
    })


def pyq_list(request):
    papers = PYQPDFUpload.objects.select_related("exam").all()

    exam = request.GET.get("exam", "").strip()
    year = request.GET.get("year", "").strip()
    tier = request.GET.get("tier", "").strip()
    shift = request.GET.get("shift", "").strip()

    if exam:
        papers = papers.filter(exam__name__icontains=exam)
    if year:
        papers = papers.filter(year=year)
    if tier:
        papers = papers.filter(tier=tier)
    if shift:
        papers = papers.filter(shift__icontains=shift)

    exams = ExamCategory.objects.all().order_by("name")

    return render(request, "pyq/pyq_list.html", {
        "papers": papers,
        "exams": exams,
    })


def pyq_detail(request, pk):
    paper = get_object_or_404(
        PYQPDFUpload.objects.select_related("exam"),
        pk=pk
    )
    questions = paper.questions.all().order_by("question_number")

    return render(request, "pyq/pyq_detail.html", {
        "paper": paper,
        "questions": questions,
    })


from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import (
    ExamCategory,
    PYQPDFUpload,
    Question,
    pyq_QuizAttempt,
    pyq_QuizAnswer,
)
from .pdf_handler import extract_questions_from_pdf


QUIZ_DURATION_MINUTES = 60


@staff_member_required
def pyq_upload_step1(request):
    exams = ExamCategory.objects.all().order_by("name")

    if request.method == "POST":
        exam_id = request.POST.get("exam")
        year = (request.POST.get("year") or "").strip()
        tier = (request.POST.get("tier") or "").strip()
        shift = (request.POST.get("shift") or "").strip()
        title = (request.POST.get("title") or "").strip()
        contains_solutions = request.POST.get("contains_solutions") == "on"

        errors = []

        if not exam_id:
            errors.append("Exam is required.")
        if not year:
            errors.append("Year is required.")
        if not tier:
            errors.append("Tier is required.")
        if not title:
            errors.append("Title is required.")

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            request.session["pyq_step1"] = {
                "exam_id": exam_id,
                "year": year,
                "tier": tier,
                "shift": shift,
                "title": title,
                "contains_solutions": contains_solutions,
            }
            return redirect("pyq_upload_step2")

    return render(request, "pyq/upload_step1.html", {"exams": exams})


@staff_member_required
def pyq_upload_step2(request):
    step1_data = request.session.get("pyq_step1")
    if not step1_data:
        messages.error(request, "Please complete Step 1 first.")
        return redirect("pyq_upload_step1")

    exam = get_object_or_404(ExamCategory, id=step1_data["exam_id"])

    if request.method == "POST":
        question_pdf = request.FILES.get("question_pdf")

        if not question_pdf:
            messages.error(request, "Question PDF is required.")
            return render(request, "pyq/upload_step2.html", {
                "step1_data": step1_data,
                "exam": exam,
            })

        paper = PYQPDFUpload.objects.create(
            exam=exam,
            year=step1_data["year"],
            tier=step1_data["tier"],
            shift=step1_data.get("shift", ""),
            title=step1_data["title"],
            contains_solutions=step1_data.get("contains_solutions", False),
            question_pdf=question_pdf,
        )

        request.session.pop("pyq_step1", None)
        messages.success(request, "PYQ PDF uploaded successfully.")
        return redirect("pyq_detail", pk=paper.pk)

    return render(request, "pyq/upload_step2.html", {
        "step1_data": step1_data,
        "exam": exam,
    })


def pyq_list(request):
    papers = PYQPDFUpload.objects.select_related("exam").all()

    exam = request.GET.get("exam", "").strip()
    year = request.GET.get("year", "").strip()
    tier = request.GET.get("tier", "").strip()
    shift = request.GET.get("shift", "").strip()

    if exam:
        papers = papers.filter(exam__name__icontains=exam)
    if year:
        papers = papers.filter(year=year)
    if tier:
        papers = papers.filter(tier=tier)
    if shift:
        papers = papers.filter(shift__icontains=shift)

    exams = ExamCategory.objects.all().order_by("name")

    return render(request, "pyq/pyq_list.html", {
        "papers": papers,
        "exams": exams,
    })


def pyq_detail(request, pk):
    paper = get_object_or_404(
        PYQPDFUpload.objects.select_related("exam"),
        pk=pk
    )
    questions = paper.questions.all().order_by("question_number")

    return render(request, "pyq/pyq_detail.html", {
        "paper": paper,
        "questions": questions,
    })


def start_pyq_quiz(request, pk):
    paper = get_object_or_404(
        PYQPDFUpload.objects.select_related("exam"),
        pk=pk
    )
    questions = Question.objects.filter(source_pdf=paper).order_by("question_number")

    if not questions.exists():
        messages.error(request, "No questions available for this paper.")
        return redirect("pyq_detail", pk=paper.pk)

    request.session["quiz_start_time"] = timezone.now().isoformat()
    request.session["quiz_paper_id"] = paper.id

    return render(request, "pyq/start_pyq_quiz.html", {
        "paper": paper,
        "questions": questions,
        "quiz_duration_minutes": QUIZ_DURATION_MINUTES,
    })



def submit_pyq_quiz(request, pk):
    if request.method != "POST":
        return redirect("start_pyq_quiz", pk=pk)

    paper = get_object_or_404(PYQPDFUpload, pk=pk)
    questions = Question.objects.filter(source_pdf=paper).order_by("question_number")

    quiz_start_time_str = request.session.get("quiz_start_time")
    quiz_paper_id = request.session.get("quiz_paper_id")

    if not quiz_start_time_str or quiz_paper_id != paper.id:
        messages.error(request, "Quiz session expired or invalid.")
        return redirect("start_pyq_quiz", pk=paper.pk)

    start_time = timezone.datetime.fromisoformat(quiz_start_time_str)
    if timezone.is_naive(start_time):
        start_time = timezone.make_aware(start_time, timezone.get_current_timezone())

    now = timezone.now()
    elapsed_seconds = int((now - start_time).total_seconds())
    duration_seconds = QUIZ_DURATION_MINUTES * 60
    time_over = elapsed_seconds > duration_seconds

    user = request.user if request.user.is_authenticated else None

    attempt = pyq_QuizAttempt.objects.create(
        source_pdf=paper,
        user=user,
        total_questions=questions.count(),
    )

    answered_count = 0
    correct_count = 0
    wrong_count = 0

    subject_stats = {
        "reasoning": {"total": 0, "correct": 0},
        "gk": {"total": 0, "correct": 0},
        "maths": {"total": 0, "correct": 0},
        "english": {"total": 0, "correct": 0},
        "unknown": {"total": 0, "correct": 0},
    }

    for question in questions:
        selected_answer = request.POST.get(f"question_{question.id}", "").strip()

        subject_key = question.detected_subject if question.detected_subject in subject_stats else "unknown"
        subject_stats[subject_key]["total"] += 1

        is_correct = selected_answer == question.correct_answer and selected_answer != ""

        if selected_answer:
            answered_count += 1
            if is_correct:
                correct_count += 1
                subject_stats[subject_key]["correct"] += 1
            else:
                wrong_count += 1

        pyq_QuizAnswer.objects.create(
            attempt=attempt,
            question=question,
            selected_answer=selected_answer if selected_answer else None,
            is_correct=is_correct,
        )

    unanswered_count = questions.count() - answered_count
    percentage = (correct_count / questions.count() * 100) if questions.count() else 0

    attempt.answered_questions = answered_count
    attempt.correct_answers = correct_count
    attempt.wrong_answers = wrong_count
    attempt.unanswered = unanswered_count
    attempt.score = correct_count
    attempt.percentage = round(percentage, 2)
    attempt.submitted_at = now
    attempt.save()

    request.session.pop("quiz_start_time", None)
    request.session.pop("quiz_paper_id", None)

    return redirect("pyq_result", attempt_id=attempt.id)


def pyq_result(request, attempt_id):
    attempt = get_object_or_404(
        pyq_QuizAttempt.objects.select_related("source_pdf", "source_pdf__exam"),
        pk=attempt_id
    )

    answers = pyq_QuizAnswer.objects.select_related("question").filter(
        attempt=attempt
    ).order_by("question__question_number")

    subject_summary = {
        "reasoning": {"total": 0, "correct": 0},
        "gk": {"total": 0, "correct": 0},
        "maths": {"total": 0, "correct": 0},
        "english": {"total": 0, "correct": 0},
        "unknown": {"total": 0, "correct": 0},
    }

    for item in answers:
        subject_key = item.question.detected_subject
        if subject_key not in subject_summary:
            subject_key = "unknown"

        subject_summary[subject_key]["total"] += 1
        if item.is_correct:
            subject_summary[subject_key]["correct"] += 1

    return render(request, "pyq/pyq_result.html", {
        "attempt": attempt,
        "answers": answers,
        "subject_summary": subject_summary,
    })




@staff_member_required
def reprocess_pyq_pdf(request, pk):
    """
    Agar parser fail ho gaya ho to admin manually reprocess kar sake.
    """
    paper = get_object_or_404(PYQPDFUpload, pk=pk)

    # old questions delete karke dubara parse
    paper.questions.all().delete()
    extract_questions_from_pdf(paper)

    messages.success(request, "PDF reprocessed successfully.")
    return redirect("pyq_detail", pk=paper.pk)