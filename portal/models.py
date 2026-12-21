from django.contrib.auth.models import User
from django.core.validators import (
    FileExtensionValidator,
    MinValueValidator,
    MaxValueValidator,
)
from django.db import models


class Course(models.Model):
    title = models.CharField(max_length=160, unique=True)
    fee = models.PositiveIntegerField(
        default=0, help_text="INR. Zero allows instant enrolment."
    )
    faculty = models.ManyToManyField(User, blank=True, related_name="teaching")

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    active = models.BooleanField(default=False)
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        help_text="Offline receipt ID only. Never enter card details.",
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("course", "student")


class Material(models.Model):
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="materials"
    )
    title = models.CharField(max_length=160)
    file = models.FileField(
        upload_to="lessons/%Y/%m/", validators=[FileExtensionValidator(["pdf"])]
    )


class Exam(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="exams")
    title = models.CharField(max_length=160)
    published = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.course} / {self.title}"


class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="questions")
    prompt = models.TextField()
    a = models.CharField(max_length=300)
    b = models.CharField(max_length=300)
    c = models.CharField(max_length=300)
    d = models.CharField(max_length=300)
    correct = models.PositiveSmallIntegerField(
        choices=list(enumerate("ABCD", 1)),
        validators=[MinValueValidator(1), MaxValueValidator(4)],
    )

    @property
    def options(self):
        return [self.a, self.b, self.c, self.d]


class Attempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT)
    score = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    submitted = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted"]
