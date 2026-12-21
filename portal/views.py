from django import forms
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST, require_safe
from .models import Course, Enrollment, Material, Exam, Question, Attempt


def teaching(user):
    return Course.objects.all() if user.is_superuser else user.teaching.all()


def courses(user):
    return Course.objects.filter(enrollment__student=user, enrollment__active=True)


@login_required
def dashboard(request):
    user = request.user
    enrolled = courses(user)
    pending = Enrollment.objects.filter(student=user, active=False).select_related(
        "course"
    )
    available = Course.objects.exclude(enrollment__student=user).exclude(
        pk__in=teaching(user)
    )
    return render(
        request,
        "dashboard.html",
        {
            "courses": enrolled.prefetch_related("materials", "exams"),
            "pending": pending,
            "available": available,
            "teaching": teaching(user),
            "attempts": user.attempt_set.select_related("exam__course"),
        },
    )


@login_required
@require_POST
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk)
    Enrollment.objects.get_or_create(
        student=request.user, course=course, defaults={"active": course.fee == 0}
    )
    return redirect("portal")


@login_required
@require_safe
def material(request, pk):
    allowed = courses(request.user) | teaching(request.user)
    item = get_object_or_404(Material, pk=pk, course__in=allowed)
    try:
        return FileResponse(
            item.file.open("rb"),
            as_attachment=True,
            content_type="application/octet-stream",
        )
    except FileNotFoundError:
        raise Http404


@login_required
@transaction.atomic
def take(request, pk):
    exam = get_object_or_404(
        Exam, pk=pk, published=True, course__in=courses(request.user)
    )
    questions = list(exam.questions.order_by("pk"))
    if not questions:
        raise Http404
    error = None
    if request.method == "POST":
        answers = [request.POST.get(f"q{q.pk}") for q in questions]
        if all(value in ("1", "2", "3", "4") for value in answers):
            score = sum(value == str(q.correct) for value, q in zip(answers, questions))
            Attempt.objects.create(
                student=request.user, exam=exam, score=score, total=len(questions)
            )
            return redirect("/portal/#results")
        error = "Choose one answer for every question."
    return render(
        request, "exam.html", dict(exam=exam, questions=questions, error=error)
    )


class Upload(forms.ModelForm):
    class Meta:
        model = Material
        fields = ["title", "file"]

    def clean_file(self):
        file = self.cleaned_data["file"]
        header = file.read(5)
        file.seek(0)
        if file.size > 10 * 1024 * 1024 or header != b"%PDF-":
            raise forms.ValidationError("Choose a PDF of up to 10 MB.")
        return file


Questions = forms.inlineformset_factory(
    Exam,
    Question,
    fields=["prompt", "a", "b", "c", "d", "correct"],
    extra=1,
    min_num=1,
    validate_min=True,
    max_num=150,
    validate_max=True,
)


@login_required
def manage(request, pk):
    course = get_object_or_404(teaching(request.user), pk=pk)
    form = Upload(request.POST if request.method == "POST" else None, request.FILES)
    if form.is_valid():
        form.instance.course = course
        form.save()
        return redirect("manage", pk)
    return render(request, "manage.html", dict(course=course, form=form))


@login_required
@transaction.atomic
def edit_exam(request, pk, exam_id=None):
    course = get_object_or_404(teaching(request.user), pk=pk)
    exam = (
        get_object_or_404(course.exams, pk=exam_id) if exam_id else Exam(course=course)
    )
    data = request.POST if request.method == "POST" else None
    form = forms.modelform_factory(Exam, fields=["title", "published"])(
        data, instance=exam
    )
    questions = Questions(data, instance=exam)
    if form.is_valid() and questions.is_valid():
        form.save()
        questions.save()
        return redirect("manage", pk)
    return render(
        request, "edit.html", dict(form=form, questions=questions, course=course)
    )
