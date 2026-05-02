

from multiprocessing import context
import profile
from urllib import request
import time
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.db.models import Sum
from .models import Subject, Topic, Question, QuizAttempt
import random
# Create your views here

def dashboard(request):
    return render(request, 'dashboard.html')


def coming_soon(request):
    # Agar aapne alag se coming_soon.html banaya hai
    return render(request, 'come.html')

# Subject list
def subject_list(request):
    subjects = Subject.objects.all()
    return render(request, 'subjects.html', {'subjects': subjects})


# Topic list
from django.shortcuts import render, get_object_or_404
from .models import Subject, Topic

def topic_list(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)  
    topics = Topic.objects.filter(subject=subject)
    all_subjects = Subject.objects.all()

    return render(request, "topics.html", {
        "subject": subject,   
        "topics": topics,
        "all_subjects": all_subjects
    })






import random
import time
from django.shortcuts import render, get_object_or_404
from .models import Question, Topic, QuizAttempt

QUIZ_DURATION = 180  # seconds

def start_quiz(request, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)

    session_topic = request.session.get('quiz_topic_id')
    question_ids = request.session.get('questions')
    start_time = request.session.get('start_time')

    # new attempt only if no active session quiz
    if (
        session_topic != topic_id or
        not question_ids or
        not start_time
    ):
        all_q = list(Question.objects.filter(topic=topic))

        if not all_q:
            return render(request, 'quiz.html', {
                'questions': [],
                'coming_soon': True,
                'other_topics': Topic.objects.exclude(id=topic.id)[:5],
                'quiz_duration': QUIZ_DURATION,
                'remaining_time': QUIZ_DURATION,
                'topic': topic,
            })

        questions = random.sample(all_q, min(10, len(all_q)))
        request.session['quiz_topic_id'] = topic_id
        request.session['questions'] = [q.id for q in questions]
        request.session['start_time'] = time.time()

        question_ids = request.session['questions']
        start_time = request.session['start_time']

    # same quiz on refresh
    questions = Question.objects.filter(id__in=question_ids)

    # preserve random order
    question_map = {q.id: q for q in questions}
    ordered_questions = [question_map[qid] for qid in question_ids if qid in question_map]

    elapsed_time = int(time.time() - start_time)
    remaining_time = max(QUIZ_DURATION - elapsed_time, 0)

    if request.method == "POST":
        score = 0.0
        correct_count = 0
        wrong_count = 0
        unattempted_count = 0
        answer_review = []

        for q in ordered_questions:
            user_ans = request.POST.get(str(q.id))

            option_map = {
                "A": q.option1,
                "B": q.option2,
                "C": q.option3,
                "D": q.option4,
            }

            if not user_ans:
                unattempted_count += 1
                status = "Unattempted"
            elif user_ans == q.correct_answer:
                score += 1
                correct_count += 1
                status = "Correct"
            else:
                score -= 0.25
                wrong_count += 1
                status = "Wrong"

            answer_review.append({
                'question': q.question,
                'option1': q.option1,
                'option2': q.option2,
                'option3': q.option3,
                'option4': q.option4,
                'user_answer': user_ans,
                'user_answer_text': option_map.get(user_ans, "Not Attempted"),
                'correct_answer': q.correct_answer,
                'correct_answer_text': option_map.get(q.correct_answer, ""),
                'status': status,
            })

        time_taken = min(int(time.time() - start_time), QUIZ_DURATION)

        if request.user.is_authenticated:
            QuizAttempt.objects.create(
                user=request.user,
                topic=topic,
                score=score,
                time_taken=time_taken
            )

        # clear session after submit
        request.session.pop('quiz_topic_id', None)
        request.session.pop('questions', None)
        request.session.pop('start_time', None)

        return render(request, 'result.html', {
            'score': score,
            'total': len(ordered_questions),
            'correct': correct_count,
            'wrong': wrong_count,
            'unattempted': unattempted_count,
            'time_taken': time_taken,
            'answer_review': answer_review,
            'topic': topic,
        })

    return render(request, 'quiz.html', {
        'questions': ordered_questions,
        'quiz_duration': QUIZ_DURATION,
        'remaining_time': remaining_time,
        'topic': topic,
    })

from django.db.models import Sum, Value, FloatField
from django.db.models.functions import Coalesce, Greatest

def leaderboard(request):
    data = QuizAttempt.objects.values('user__username').annotate(
        total_score=Greatest(
            Coalesce(
                Sum('score'),
                Value(0.0),
                output_field=FloatField()
            ),
            Value(0.0),
            output_field=FloatField()
        )
    ).order_by('-total_score')

    return render(request, 'leaderboard.html', {'data': data})


def progress_chart(request):
    attempts = QuizAttempt.objects.all().order_by('date')

    dates = [a.date.strftime("%d-%m") for a in attempts]
    scores = [a.score for a in attempts]

    #print("DATES:", dates)
    #print("SCORES:", scores)

    return render(request, 'progress.html', {
        'dates': dates,
        'scores': scores
    })

#PREVENT MULTIPLE ATTEMPTS





from current_affairs.models import SavedGovtUpdate

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg

from .forms import SignupForm, OTPVerificationForm, LoginForm, ProfilePhotoForm
from .models import EmailOTP, UserProfile, QuizAttempt


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_active=True
            )

            UserProfile.objects.get_or_create(user=user)

            otp = EmailOTP.generate_otp()
            EmailOTP.objects.create(user=user, otp_code=otp)

            print("\n" + "=" * 40)
            print(f"OTP for {email}: {otp}")
            print("=" * 40 + "\n")

            request.session['verify_user_id'] = user.id
            messages.success(request, "Account created. OTP sent to terminal.")
            return redirect('verify_otp')
    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {'form': form})


def verify_otp_view(request):
    user_id = request.session.get('verify_user_id')

    if not user_id:
        messages.error(request, "Session expired. Please sign up again.")
        return redirect('signup')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('signup')

    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp']

            otp_record = EmailOTP.objects.filter(
                user=user,
                otp_code=entered_otp,
                is_used=False
            ).order_by('-created_at').first()

            if otp_record:
                if otp_record.is_expired():
                    messages.error(request, "OTP expired. Please request a new OTP.")
                else:
                    otp_record.is_used = True
                    otp_record.save()

                    profile, created = UserProfile.objects.get_or_create(user=user)
                    profile.is_email_verified = True
                    profile.save()

                    messages.success(request, "Email verified successfully. Please login.")
                    request.session.pop('verify_user_id', None)
                    return redirect('login')
            else:
                messages.error(request, "Invalid OTP.")
    else:
        form = OTPVerificationForm()

    return render(request, 'accounts/verify_otp.html', {'form': form, 'user': user})


def resend_otp_view(request):
    user_id = request.session.get('verify_user_id')

    if not user_id:
        messages.error(request, "Session expired.")
        return redirect('signup')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('signup')

    otp = EmailOTP.generate_otp()
    EmailOTP.objects.create(user=user, otp_code=otp)

    print("\n" + "=" * 40)
    print(f"Resent OTP for {user.email}: {otp}")
    print("=" * 40 + "\n")

    messages.success(request, "New OTP sent to terminal.")
    return redirect('verify_otp')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request, username=username, password=password)

            if user is not None:
                profile, created = UserProfile.objects.get_or_create(user=user)

                if not profile.is_email_verified:
                    request.session['verify_user_id'] = user.id
                    messages.warning(request, "Please verify your email first.")
                    return redirect('verify_otp')

                login(request, user)
                messages.success(request, "Login successful.")
                return redirect('profile')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum, Avg
from .models import UserProfile, QuizAttempt

@login_required
def user_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    # Dummy form (kyunki tum manual update kar rahe ho)
    form = None

    if request.method == "POST":
        if "photo" in request.FILES:
            profile.photo = request.FILES["photo"]
            profile.save()

        request.user.first_name = request.POST.get("first_name", request.user.first_name)
        request.user.last_name = request.POST.get("last_name", request.user.last_name)
        request.user.email = request.POST.get("email", request.user.email)
        request.user.save()

        messages.success(request, "Profile updated successfully.")
        return redirect("profile")

    attempts = QuizAttempt.objects.filter(user=request.user).order_by("-id")

    total_attempts = attempts.count()
    total_score = attempts.aggregate(Sum("score"))["score__sum"] or 0
    avg_score = attempts.aggregate(Avg("score"))["score__avg"] or 0

    # Recent attempts + chart data
    recent = attempts[:5]
    scores = [a.score for a in attempts]
    labels = [f"Test {i+1}" for i in range(len(scores))]

    # Badge
    if total_score < 50:
        badge = "Beginner"
    elif total_score < 150:
        badge = "Pro"
    else:
        badge = "Topper"

    # Profile completion
    completion = 40
    if request.user.first_name:
        completion += 15
    if request.user.last_name:
        completion += 15
    if request.user.email:
        completion += 15
    if profile.photo:
        completion += 15

    # Saved jobs
    saved_jobs = SavedGovtUpdate.objects.filter(
        user=request.user
    ).select_related('update').order_by('-saved_at')[:5]

    return render(request, 'accounts/profile.html', {
        'form': form,   # optional
        'profile': profile,
        'attempts': attempts,
        'total_attempts': total_attempts,
        'total_score': total_score,
        'avg_score': avg_score,
        'recent': recent,
        'scores': scores,
        'labels': labels,
        'badge': badge,
        'completion': completion,
        'saved_jobs': saved_jobs,
    })

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')
#users profile 

#login n logic




from django.shortcuts import render

def custom_404_view(request, exception):
    return render(request, '404.html', status=404)
