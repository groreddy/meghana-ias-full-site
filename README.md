# Meghana IAS Academy

The homepage remains public. **My portal** opens the Django application for student accounts, assigned faculty and administrators. Use the Python service for the whole site. Static hosting alone cannot run the portal.

## Run on Windows

Install Python 3.12 with pip. Double-click **run-site.bat** in the extracted repository. It creates a virtual environment, installs requirements, applies migrations and launches the site at http://127.0.0.1:8765/. Leave that window open. The first local launch with no SQLite database creates a free ten-question foundation test.

On macOS or Linux, run these commands in the project folder.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python serve.py
```

### Try a student account

1. Select **My portal → Create a student account**. Enter your email. In local mode, read the six-digit code from the server console. No email is sent locally.
2. Enter the code in the same browser within ten minutes and choose a password of 12 or more characters. Sign in using the email address.
3. Enrol in the free foundation course, submit the test and check **My results**. Each correct answer earns one mark. Retakes create new results. The public reveal-answer quiz stays ungraded.
4. Use **Forgot password** for a time-limited recovery link. In local mode this also appears in the console. Keep the terminal and logs private.

### Set up an administrator

Open a second terminal in the project folder. On Windows run the following commands. On Linux or macOS use the activated environment's `python` instead of `.venv\Scripts\python.exe`.

```bat
.venv\Scripts\python.exe manage.py createsuperuser
.venv\Scripts\python.exe manage.py setup_totp YOUR_USERNAME
```

Use a unique staff username and email. Pair the manual key with an authenticator app on a trusted device. Confirm the current code, then wait for the next code before signing in. Staff accounts require this second factor, including when accessing the portal. There are no default passwords. To recover a lost device, verify the person's identity offline, remove the lost TOTPDevice through a trusted Django shell and pair again. Protect database backups because they contain authenticator keys.

### Operate the academy

- **Courses** — Open /admin/ and add a course. A zero fee enables instant enrolment. A positive rupee fee creates a pending request. Changing the fee does not change earlier approvals.
- **Faculty** — Have the teacher register, verify their identity, then assign that account in the course's Faculty field. Leave staff and superuser off for ordinary teachers. They can upload PDFs, create tests and edit questions only for assigned courses through My portal. Use separate roles for administrators and teachers.
- **Payments** — Collect payment separately. Verify the receipt independently, then open Enrollments, record only a receipt reference and tick Active. Untick Active to withdraw future access. A new request cannot override this decision. There is no online checkout, automatic settlement or refund integration.
- **Files** — Place only public resources in documents/. Everything eligible there is listed for guests. Move any restricted legacy content out of that folder and upload it through the course workspace. Private files live under private/. Never expose this directory through a web server or public bucket. Faculty uploads accept PDFs up to 10 MB. Check trusted materials for malware before upload. Revocation cannot recall downloaded copies.
- **Tests** — Save drafts, add questions with four options and one correct answer, then select Published. Create a new test for a new version. Results preserve scores and totals, not a copy of each question. Students see their own scores. Administrators can filter attempts.
- **Starter content** — Run `python manage.py starter_course` after migrations to add the optional foundation course to an existing database. Existing courses with the same title are left alone.

## Production checklist

Use a separate production environment. Do not publish the development server, SQLite file, .local-key, repository directory or console mail output. Keep the following variables in the host's secret manager. This project reads process environment variables directly.

| Variable | Required value |
|---|---|
| ACADEMY_ENV | production |
| DJANGO_SECRET_KEY | Unique, high-entropy Django secret |
| ACADEMY_HOST | Exact domain without scheme or path |
| DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD | PostgreSQL connection details |
| EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, DEFAULT_FROM_EMAIL | STARTTLS SMTP server and verified sender, port defaults to 587 |

1. Install requirements and a production WSGI server. Run `python manage.py migrate`, `python manage.py collectstatic --noinput` and `python manage.py check --deploy` in the production environment. Pair the first administrator on that database.
2. Serve academy.wsgi:application over HTTPS. Serve /static/ only from staticfiles/ for Django admin. Ensure the WSGI server recognizes HTTPS correctly behind a trusted proxy. Forward the real host and client IP safely. Set request body limits for uploads and rate limits on authentication, registration and recovery. In-process email throttling is per worker. Exclude recovery tokens, credentials and personal data from logs.
3. Schedule `python manage.py clearsessions`, back up PostgreSQL and private files, and test restoration. Test SMTP, HTTPS, staff verification, upload limits and access revocation on staging before releasing. Never use production credentials in tests.
4. Run `python manage.py test` locally for registration, password recovery, OTP, CSRF, lockout, content access, tests and results. Use `python manage.py makemigrations --check --dry-run` to detect model drift.

## Request handling

Django sessions store identity server-side. Argon2 hashes new passwords. Production enables secure cookies and HTTPS redirection. Login failures use django-axes. Staff pass a paired TOTP challenge. Public files use /api/documents and /download/. Private /material/ and /test/ routes enforce database membership independently of the UI. The WhatsApp enquiry still transfers form information in the destination URL when the visitor continues.
