# سامانه رزرو اتاق هتل

پروژه بک‌اند با Django و Django REST Framework برای مدیریت اتاق‌ها و رزروها. مهمان می‌تواند اتاق را برای یک بازه زمانی درخواست کند و مالک اتاق یا مدیر می‌تواند درخواست را تأیید کند. پروژه هم صفحات HTML دارد و هم API نسخه‌بندی‌شده.

## منطق رزرو

- رزرو جدید با وضعیت `pending` ثبت می‌شود و تا ۳۰ دقیقه مانع ثبت رزرو متداخل است. رزرو `confirmed` نیز بازه اقامت را مسدود می‌کند.
- تاریخ خروج جزو شب‌های اقامت نیست؛ مهمان بعدی می‌تواند در روز خروج مهمان قبلی وارد شود.
- ظرفیت اتاق و ترتیب تاریخ‌ها بررسی می‌شوند. دیتابیس نیز با `CheckConstraint` تضمین می‌کند که تاریخ خروج بعد از ورود باشد.
- قیمت هر شب هنگام ثبت رزرو ذخیره می‌شود تا تغییر بعدی قیمت اتاق، هزینه رزرو قبلی را تغییر ندهد.
- مهمان، مالک اتاق یا مدیر می‌توانند رزرو در انتظار یا تأییدشده را لغو کنند.

## راه‌اندازی محلی

دستورهای زیر برای Linux و macOS هستند:

```bash
git clone https://github.com/Rezapy216/reservation-site.git
cd reservation-site
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd core
```

در کنار `manage.py` فایل `.env` بسازید. برای توسعه محلی، مقدار `SECRET_KEY` را با یک رشته تصادفی و خصوصی جایگزین کنید. این فایل را در Git ثبت نکنید.

```dotenv
SECRET_KEY=replace-with-a-random-local-secret
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

از پوشه `core/` اجرا کنید:

```bash
python manage.py migrate
python manage.py runserver
```

[صفحه اصلی](http://127.0.0.1:8000/) · [مستندات Swagger](http://127.0.0.1:8000/swagger/)

## مسیرهای منتخب API

| متد | مسیر | کاربرد |
|---|---|---|
| `GET` | `/api/v1/room/` | فهرست، جست‌وجو و فیلتر اتاق‌ها |
| `POST` | `/api/v1/room/` | ایجاد اتاق توسط کاربر واردشده |
| `GET` | `/bookings/api/v1/booking/` | رزروهای قابل مشاهده براساس نقش کاربر |
| `POST` | `/bookings/api/v1/booking/` | درخواست رزرو |
| `POST` | `/bookings/api/v1/booking/{id}/confirm/` | تأیید توسط مالک اتاق یا مدیر |
| `POST` | `/bookings/api/v1/booking/{id}/cancel/` | لغو رزرو |
| `POST` | `/accounts/api/v1/jwt/create/` | دریافت توکن JWT |
| `POST` | `/accounts/api/v1/jwt/refresh/` | تمدید توکن دسترسی |

## انقضای رزروهای موقت

هنگام بررسی تداخل، رزروهای موقت خارج از مهلت در نظر گرفته نمی‌شوند. برای ثبت وضعیت `expired` در دیتابیس، از پوشه `core/` فرمان زیر را اجرا کنید:

```bash
python manage.py expire_bookings
```

برای به‌روزرسانی دوره‌ای وضعیت‌ها، اجرای این فرمان را زمان‌بندی کنید.

## تست‌ها

از پوشه `core/`، همه تست‌ها یا فقط تست‌های رزرو را اجرا کنید:

```bash
pytest -v
pytest bookings/tests/ -v
```

تست‌های API شامل ثبت‌نام و ورود، دسترسی به اتاق‌ها، تداخل تاریخ‌ها، ظرفیت اتاق، تأیید و لغو رزرو هستند. گردش‌کار GitHub Actions برای اجرای pytest در Docker Compose تعریف شده است.

## ساختار پروژه

- `core/accounts/` — کاربر سفارشی، احراز هویت و پروفایل
- `core/rooms/` — اتاق‌ها، امکانات، تصاویر و جست‌وجو
- `core/bookings/` — قوانین رزرو، تغییر وضعیت و فرمان انقضا
- `core/core/` — تنظیمات Django و مسیریابی اصلی

## محدودیت‌های فعلی

- نسخه فعلی از SQLite استفاده می‌کند. بررسی تداخل تاریخ‌ها به‌تنهایی مانع قطعی ثبت دو درخواست هم‌زمان نیست. گام بعدی، کنترل هم‌زمانی در PostgreSQL و افزودن تست تراکنشی است.
- مسیر تأیید باید مهلت رزرو را مستقل از اجرای فرمان انقضا بررسی کند.

## فناوری‌ها

Django 5.1 · Django REST Framework 3.15 · SQLite · Simple JWT · django-filter · drf-yasg · pytest-django · Docker Compose · GitHub Actions

## نویسنده

[رضا دادگر](https://github.com/Rezapy216)
