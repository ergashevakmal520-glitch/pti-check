# PTI Check (Django)

## Run locally (VS Code)
    python -m venv venv
    venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    python manage.py makemigrations inspections
    python manage.py migrate
    python manage.py createsuperuser   # username: 998901234567
    python manage.py runserver

Open http://127.0.0.1:8000/ and the admin at http://127.0.0.1:8000/admin/

## Approval flow
1. User signs up (account is inactive, cannot log in).
2. Admin opens Admin → Users, selects the user, runs "Approve selected users and send SMS".
3. User receives an SMS and can log in to their account.

## Real SMS (Eskiz.uz)
    set SMS_BACKEND=eskiz
    set ESKIZ_EMAIL=your_email
    set ESKIZ_PASSWORD=your_password
Without these, SMS messages are printed in the terminal (test mode).

## Deploy (summary)
- DJANGO_DEBUG=0, DJANGO_SECRET_KEY=<long random string>, DJANGO_ALLOWED_HOSTS=yourdomain.uz
- CSRF_TRUSTED_ORIGINS=https://yourdomain.uz
- python manage.py collectstatic
- Run with gunicorn behind Nginx with HTTPS (Let's Encrypt).
- Never serve /media/ publicly; photos are served only through the protected view.
