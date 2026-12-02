from datetime import datetime, timedelta, timezone
from django.conf import settings

import threading

import jwt


class EmailThread(threading.Thread):

    def __init__(self, email_obj):
        threading.Thread.__init__(self)
        self.email_obj = email_obj

    def run(self):
        self.email_obj.send()


ACTIVATION_LIFETIME = timedelta(hours=1)


def make_activation_token(user):
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "user_id": user.pk,
            "type": "activation",
            "iat": now,
            "exp": now + ACTIVATION_LIFETIME,
        },
        settings.SECRET_KEY,
        algorithm="HS256",
    )

    return token
