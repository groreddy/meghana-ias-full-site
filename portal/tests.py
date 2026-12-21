import re
from pathlib import Path
from tempfile import TemporaryDirectory
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django_otp.plugins.otp_totp.models import TOTPDevice
from django_otp.oath import totp
from .models import Course, Enrollment, Material, Exam, Question, Attempt


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class PortalTests(TestCase):
    def setUp(self):
        cache.clear()
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.docs = self.root / "documents"
        self.docs.mkdir()
        settings = override_settings(
            PUBLIC_DOCS=self.docs, MEDIA_ROOT=self.root / "private"
        )
        settings.enable()
        self.addCleanup(settings.disable)
        self.student = User.objects.create_user(
            "student", "student@example.org", "student-test-pass"
        )
        self.teacher = User.objects.create_user("teacher")
        self.course = Course.objects.create(title="History", fee=250)
        self.course.faculty.add(self.teacher)
        self.exam = Exam.objects.create(
            course=self.course, title="Mock", published=True
        )
        self.question = Question.objects.create(
            exam=self.exam, prompt="2+2", a="1", b="4", c="3", d="6", correct=2
        )
        self.url = f"/test/{self.exam.pk}/"
        self.enroll = f"/enroll/{self.course.pk}/"
        self.teach = f"/teach/{self.course.pk}/"

    def test_public(self):
        (self.docs / "free.pdf").write_bytes(b"sample")
        (self.docs / ".hidden.pdf").touch()
        (self.docs / "bad.exe").touch()
        items = self.client.get("/api/documents").json()
        self.assertEqual([i["name"] for i in items], ["free.pdf"])
        self.assertEqual(
            b"".join(self.client.get(items[0]["url"]).streaming_content), b"sample"
        )
        for path in [
            "/download/.hidden.pdf",
            "/download/bad.exe",
            "/private/",
            "/.local-key",
        ]:
            self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/portal/").status_code, 302)

    def test_signup_login_logout(self):
        self.client.post("/register/", {"email": "NEW@example.org"})
        code = re.search(r"\d{6}", mail.outbox[0].body)[0]
        password = "An-example-passphrase-123"
        data = dict(
            code=code, new_password1=password, new_password2=password, is_staff=True
        )
        self.client.post("/activate/", dict(data, code="invalid"))
        self.assertFalse(User.objects.filter(username="new@example.org").exists())
        self.assertRedirects(self.client.post("/activate/", data), "/login/")
        user = User.objects.get(username="new@example.org")
        self.assertFalse(user.is_staff)
        self.assertTrue(user.check_password(password))
        self.assertRedirects(
            self.client.post(
                "/login/", dict(username="NEW@example.org", password=password)
            ),
            "/portal/",
        )
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.client.post("/logout/")
        self.assertEqual(self.client.get("/portal/").status_code, 302)

    def test_recovery(self):
        self.client.post("/reset/", {"email": self.student.email})
        link = re.search(r"http://testserver(\S+)", mail.outbox[0].body)[1]
        location = self.client.get(link).url
        password = "Different-example-456!"
        self.assertRedirects(
            self.client.post(
                location, dict(new_password1=password, new_password2=password)
            ),
            "/reset/done/",
        )
        self.student.refresh_from_db()
        self.assertTrue(self.student.check_password(password))
        self.assertContains(self.client.get(link), "invalid")

    def test_staff_otp(self):
        admin = User.objects.create_superuser(
            "operator", password="admin-test-password"
        )
        device = TOTPDevice.objects.create(user=admin, name="test")
        self.client.force_login(admin)
        for url in ["/admin/", "/portal/", self.teach]:
            self.assertRedirects(self.client.get(url), "/verify/")
        code = f"{totp(device.bin_key):06}"
        self.assertRedirects(self.client.post("/verify/", {"code": code}), "/portal/")
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        self.client.post("/logout/")
        self.client.force_login(admin)
        self.assertContains(
            self.client.post("/verify/", {"code": code}), "Code rejected"
        )

    def test_approval_and_scoring(self):
        self.client.force_login(self.student)
        self.client.post(self.enroll, {"active": "on"})
        self.client.post(self.enroll)
        row = Enrollment.objects.get()
        self.assertFalse(row.active)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        row.active = True
        row.save()
        self.assertContains(self.client.get(self.url), "2+2")
        self.client.post(self.url, {"score": "100"})
        self.assertFalse(Attempt.objects.exists())
        self.client.post(self.url, {f"q{self.question.pk}": "2", "score": "100"})
        self.assertEqual(Attempt.objects.get().score, 1)
        self.assertContains(self.client.get("/portal/"), "1 / 1")
        self.client.force_login(self.teacher)
        self.assertNotContains(self.client.get("/portal/"), "1 / 1")

    def test_free_and_draft(self):
        self.client.force_login(self.student)
        self.course.fee = 0
        self.course.save()
        self.client.post(self.enroll)
        self.assertTrue(Enrollment.objects.get().active)
        self.exam.published = False
        self.exam.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertNotContains(self.client.get("/portal/"), self.url)

    def test_upload_and_revocation(self):
        self.client.force_login(self.teacher)
        self.client.post(
            self.teach,
            {"title": "bad", "file": SimpleUploadedFile("file.pdf", b"invalid")},
        )
        self.assertFalse(Material.objects.exists())
        self.client.post(
            self.teach,
            {"title": "lesson", "file": SimpleUploadedFile("file.pdf", b"%PDF-1.4")},
        )
        item = Material.objects.get()
        url = f"/material/{item.pk}/"
        self.assertEqual(self.client.get("/api/documents").json(), [])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(self.teach).status_code, 404)
        self.assertEqual(self.client.get(url).status_code, 404)
        row = Enrollment.objects.create(
            student=self.student, course=self.course, active=True
        )
        self.assertEqual(self.client.get(url).status_code, 200)
        row.active = False
        row.save()
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_editor(self):
        self.client.force_login(self.teacher)
        course = Course.objects.create(title="Other")
        self.assertEqual(self.client.get(f"/teach/{course.pk}/new/").status_code, 404)
        url = self.teach + "new/"
        self.assertContains(self.client.get(url), "questions-TOTAL_FORMS")
        data = {
            "title": "Paper",
            "published": "on",
            "questions-TOTAL_FORMS": "1",
            "questions-INITIAL_FORMS": "0",
        }
        data.update(
            {
                "questions-0-" + k: v
                for k, v in dict(
                    prompt="One?", a="1", b="2", c="3", d="4", correct="1"
                ).items()
            }
        )
        self.assertRedirects(self.client.post(url, data), self.teach)
        self.assertEqual(Exam.objects.get(title="Paper").questions.count(), 1)

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        self.assertEqual(client.post(self.enroll).status_code, 403)

    def test_lockout(self):
        for i in range(5):
            response = self.client.post(
                "/login/", {"username": "student", "password": "invalid"}
            )
        self.assertIn(response.status_code, [403, 429])

    def test_starter(self):
        from django.core.management import call_command

        call_command("starter_course")
        call_command("starter_course")
        self.assertEqual(Exam.objects.get(course__fee=0).questions.count(), 10)

    def test_registration_attempt_limit(self):
        self.client.post("/register/", {"email": "test@example.org"})
        for _ in range(5):
            self.client.post("/activate/", {"code": "invalid"})
        self.assertRedirects(self.client.get("/activate/"), "/register/")
