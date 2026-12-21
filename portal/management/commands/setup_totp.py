from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django_otp.plugins.otp_totp.models import TOTPDevice
from getpass import getpass
from urllib.parse import parse_qs, urlsplit


class Command(BaseCommand):
    help = "Pair an administrator with an authenticator on a trusted console."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, username, **kwargs):
        user = User.objects.get(username=username, is_staff=True)
        device = TOTPDevice(user=user, name="Authenticator", confirmed=False)
        self.stdout.write(
            "Manual setup key (keep private): "
            + parse_qs(urlsplit(device.config_url).query)["secret"][0]
        )
        device.save()
        if not device.verify_token(getpass("Current six-digit code: ")):
            device.delete()
            raise CommandError("Code rejected.")
        device.confirmed = True
        device.save()
        self.stdout.write("Device verified.")
