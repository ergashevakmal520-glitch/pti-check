import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
ESKIZ_URL = "https://notify.eskiz.uz/api"
_token = None


def _eskiz_login():
    global _token
    r = requests.post(
        f"{ESKIZ_URL}/auth/login",
        data={"email": settings.ESKIZ_EMAIL, "password": settings.ESKIZ_PASSWORD},
        timeout=15,
    )
    r.raise_for_status()
    _token = r.json()["data"]["token"]
    return _token


def send_sms(phone, text):
    """phone: 998901234567 formatida. Xato bo'lsa False qaytaradi, sayt to'xtamaydi."""
    if settings.SMS_BACKEND != "eskiz":
        print(f"[SMS -> {phone}] {text}")  # test rejimi: terminalga chiqadi
        return True
    try:
        token = _token or _eskiz_login()
        payload = {"mobile_phone": phone, "message": text, "from": settings.ESKIZ_SENDER}
        r = requests.post(
            f"{ESKIZ_URL}/message/sms/send",
            headers={"Authorization": f"Bearer {token}"},
            data=payload,
            timeout=15,
        )
        if r.status_code == 401:  # token eskirgan bo'lsa qayta kiramiz
            token = _eskiz_login()
            r = requests.post(
                f"{ESKIZ_URL}/message/sms/send",
                headers={"Authorization": f"Bearer {token}"},
                data=payload,
                timeout=15,
            )
        r.raise_for_status()
        return True
    except Exception:
        logger.exception("SMS yuborishda xato: %s", phone)
        return False
