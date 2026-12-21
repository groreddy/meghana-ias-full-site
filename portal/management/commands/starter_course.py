from django.core.management.base import BaseCommand
from django.db import transaction
from portal.models import Course, Exam, Question

# Adapted from the ten public practice prompts on the homepage.
ITEMS = [
    ("What is 15% of 240?", ["24", "30", "36", "42"], 3),
    ("What comes next in 3, 6, 12, 24, …?", ["36", "48", "54", "72"], 2),
    ("Find the average of 12, 18 and 24.", ["18", "16", "20", "22"], 1),
    (
        "How far does a vehicle travel at 60 km/h in 45 minutes?",
        ["15 km", "30 km", "60 km", "45 km"],
        4,
    ),
    (
        "What is the probability of rolling an even number on a fair six-sided die?",
        ["1/6", "1/2", "1/3", "2/3"],
        2,
    ),
    (
        "Which gas do plants take in to make sugars during photosynthesis?",
        ["Oxygen", "Nitrogen", "Carbon dioxide", "Helium"],
        3,
    ),
    ("What is the SI unit of force?", ["Newton", "Joule", "Watt", "Pascal"], 1),
    (
        "Which organ pumps blood around the human body?",
        ["Lungs", "Kidney", "Liver", "Heart"],
        4,
    ),
    ("What is the latitude of the equator?", ["90°", "0°", "23.5° N", "66.5° S"], 2),
    ("Which planet is closest to the Sun?", ["Venus", "Earth", "Mercury", "Mars"], 3),
]


class Command(BaseCommand):
    help = "Add a free assessed version of the public quiz once, without overwriting content."

    @transaction.atomic
    def handle(self, **kwargs):
        course, created = Course.objects.get_or_create(
            title="APPSC & TGPSC · Foundation practice"
        )
        if not created:
            self.stdout.write("Starter course already exists. No changes made.")
            return
        exam = Exam.objects.create(
            course=course, title="Aptitude and general science", published=True
        )
        for prompt, (a, b, c, d), correct in ITEMS:
            Question.objects.create(
                exam=exam, prompt=prompt, a=a, b=b, c=c, d=d, correct=correct
            )
        self.stdout.write("Free foundation test created.")
