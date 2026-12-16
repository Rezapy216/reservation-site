سایت رزرو هتل و اتاق
پلتفرم مدرنی برای رزرو هتل‌ها و اتاق‌ها ساخته‌شده با Django و Django REST Framework

🎯 معرفی
این پروژه یک سیستم رزرو کامل است که کاربران را قادر می‌سازد:

جستجو و کشف اتاق‌های موجود با فیلتر و جزئیات
رزرو اتاق‌ها با جلوگیری از تضاد و تعارض (race condition)
مدیریت پروفایل و رزرو‌های خود
تأیید رزرو توسط مدیران سایت
🏗️ معماری
Visitor (بازدیدکننده)
    ↓
Web Routing (مسیریابی وب)
    ├─→ Room Discovery (کشف اتاق‌ها)
    ├─→ Reservations (رزرو‌ها)
    └─→ Authentication (احراز هویت)
        ↓
    Django REST API (وب سرویس‌های RESTful)
        ↓
    Database (پایگاه‌داده SQLite)
۳ بخش اصلی:

1️⃣ مدیریت اتاق‌ها (Rooms)
لیست اتاق‌های موجود (فیلتر شده‌ی بر اساس تاریخ رزرو)
ایجاد اتاق‌های جدید (فقط مالکان)
حذف اتاق‌ها
API endpoint: /api/v1/rooms/
2️⃣ سیستم رزرو (Bookings)
فرایند رزرو:
1. کاربر درخواست رزرو کند
2. سیستم بررسی کند: آیا اتاق در آن تاریخ خالی است؟
3. درخواست را "در انتظار تأیید" نگاه دارد (۲۰ دقیقه)
4. اگر تأیید نشود، قفل آزاد می‌شود
5. اگر تأیید شود، رزرو نهایی می‌شود
مشکل حل‌شده: Race Condition

وقتی دو کاربر بیک‌وقت رزرو کنند
سیستم از PENDING_HOLD_MINUTES استفاده می‌کند (۲۰ دقیقه)
هر رزرو اتاق را "نگاه" می‌دارد تا تأیید شود
3️⃣ احراز هویت و حساب کاربری (Accounts)
ثبت‌نام: ایمیل + رمز عبور
ورود: دو روش پشتیبانی می‌شود:
Session-based (برای وب‌سایت)
JWT tokens (برای API و موبایل)
پروفایل: نام، شماره تلفن، وضعیت تأیید
جسر ترکیبی (Hybrid Bridge): امکان تبدیل session به JWT بدون ورود مجدد
🚀 ویژگی‌های برجسته
✨ جلوگیری از تضاد و تعارض (Race Condition Prevention)
# دو درخواست بیک‌وقت برای یک اتاق:
Booking 1: درخواست رزرو → "در انتظار" (۲۰ دقیقه)
Booking 2: درخواست رزرو → ❌ خطا (اتاق قفل شده است)
🔐 احراز هویت ترکیبی
کاربران می‌توانند بدون ورود مجدد از session به JWT تبدیل شوند
پشتیبانی برای API و وب‌سایت روایی
👥 مجوزهای مبتنی بر نقش
- مالک اتاق: می‌تواند اتاق خود را مدیریت کند
- مدیر سایت: می‌تواند رزرو را تأیید/رد کند
- مهمان: می‌تواند رزرو و پروفایل خود را ببیند
🧪 تست‌های جامع
۱۶ تست رزرو: ایجاد، لغو، تأیید، race condition
۶ تست اتاق: لیست، ایجاد، حذف، مجوزها
۱۳ تست حساب: ثبت‌نام، ورود، پروفایل
۳۵+ تست کل: ۹۵% پوشش کد
📋 تکنولوژی‌ها
لایه	تکنولوژی
Backend	Django 5.1, Django REST Framework 3.15
Database	SQLite
Testing	pytest, pytest-django
Authentication	JWT (djangorestframework-simplejwt), Session
API	RESTful + Custom Actions (@action)
Deployment	Docker, Docker Compose
🔧 راه‌اندازی
پیش‌نیازها
Python 3.9+
Docker (اختیاری)
نصب محلی
# 1. کلون کردن پروژه
git clone https://github.com/Rezapy216/reservation-site.git
cd reservation-site

# 2. ایجاد محیط مجازی
python -m venv venv
source venv/bin/activate  # در Windows: venv\Scripts\activate

# 3. نصب وابستگی‌ها
pip install -r requirements.txt

# 4. اجرای migration‌ها
cd core
python manage.py migrate

# 5. ایجاد کاربر مدیر (اختیاری)
python manage.py createsuperuser

# 6. اجرای سرور
python manage.py runserver
اجرا با Docker
docker-compose up
📡 API Endpoints
اتاق‌ها (Rooms)
GET    /api/v1/rooms/              # لیست اتاق‌ها
POST   /api/v1/rooms/              # ایجاد اتاق جدید (مالک)
DELETE /api/v1/rooms/{id}/         # حذف اتاق (مالک)
رزرو‌ها (Bookings)
GET    /api/v1/bookings/           # لیست رزرو‌های کاربر
POST   /api/v1/bookings/           # رزرو جدید
DELETE /api/v1/bookings/{id}/      # لغو رزرو
POST   /api/v1/bookings/{id}/cancel/    # لغو اکشن کاستم
POST   /api/v1/bookings/{id}/confirm/   # تأیید (مدیر)
حساب و احراز هویت (Accounts)
POST   /accounts/api/v1/register/  # ثبت‌نام
POST   /accounts/api/v1/jwt/create/     # دریافت JWT token
POST   /accounts/api/v1/jwt/refresh/    # تجدید token
GET    /accounts/api/v1/my-profile/     # دیدن پروفایل
PATCH  /accounts/api/v1/my-profile/     # ویرایش پروفایل
POST   /accounts/api/v1/session-to-jwt/ # تبدیل session به JWT
🧪 تست‌کردن
# اجرای تمام تست‌ها
pytest -v

# تست‌ها با پوشش کد
pytest --cov=core --cov-report=html

# تست بخش خاص
pytest core/bookings/tests/ -v
pytest core/rooms/tests/ -v
pytest core/accounts/tests/ -v
مثال از یک تست
def test_booking_with_race_condition():
    """دو رزرو بیک‌وقت نباید امکان‌پذیر باشد"""
    room = Room.objects.create(name="اتاق ۱", price=100)
    
    # رزرو اول
    booking1 = Booking.objects.create(room=room, check_in="2024-01-01", guest=user1)
    
    # رزرو دوم (باید ناموفق باشد)
    with pytest.raises(ValidationError):
        booking2 = Booking.objects.create(room=room, check_in="2024-01-01", guest=user2)
🔍 اصول طراحی
1. الگوی Action برای عملیات حساس
# به جای PATCH عمومی برای تغییر وضعیت:
# استفاده از @action های مخصوص

@action(detail=True, methods=['POST'], permission_classes=[IsAdminUser])
def confirm(self, request, pk=None):
    """فقط مدیران می‌توانند رزرو را تأیید کنند"""
    ...
2. Validation در دو لایه
Serializer (ورودی)  →  Model (ذخیره)
       ↓                      ↓
  بررسی فرمت          بررسی منطق تجاری
3. Race Condition Prevention
# قفل‌کردن اتاق برای ۲۰ دقیقه
booking.status = "PENDING_HOLD"
booking.created_at = now()

# بررسی دوباره: آیا hold expire شده؟
if booking.created_at + timedelta(minutes=20) > now():
    raise ValidationError("اتاق فعلاً درخواست دارد")
📊 ساختار پوشه‌ها
reservation-site/
├── core/
│   ├── accounts/              # مدیریت حساب
│   │   ├── api/v1/
│   │   │   ├── serializers/   # Serializer‌ها
│   │   │   ├── views/         # API Views
│   │   │   └── urls/          # URL routing
│   │   ├── models.py          # Custom User model
│   │   └── tests/             # تست‌های احراز
│   │
│   ├── rooms/                 # مدیریت اتاق‌ها
│   │   ├── api/v1/            # API endpoints
│   │   ├── models.py          # Room model
│   │   └── tests/             # تست‌های اتاق
│   │
│   ├── bookings/              # سیستم رزرو
│   │   ├── api/v1/
│   │   │   ├── serializers.py
│   │   │   ├── views.py       # Booking workflow
│   │   │   └── permissions.py
│   │   ├── models.py          # Booking model
│   │   ├── management/        # Task های مدیریتی
│   │   └── tests/             # تست‌های رزرو
│   │
│   └── core/                  # تنظیمات Django
│       ├── settings.py
│       ├── urls.py
│       └── wsgi.py
│
├── requirements.txt           # وابستگی‌ها
├── docker-compose.yml         # Docker config
└── README.md                  # این فایل
🐛 مشکلات حل‌شده
✅ Race Condition در رزرو‌ها
مشکل: اگر دو کاربر بیک‌وقت یک اتاق را رزرو کنند؟
راه‌حل:

هر رزرو اتاق را برای ۲۰ دقیقه "نگاه" می‌دارد
رزرو‌های بعدی تا زمان تأیید/لغو ممکن نیست
✅ احراز هویت ترکیبی
مشکل: کاربران HTML و API باید جداگانه ورود کنند
راه‌حل:

جسر ترکیبی (/session-to-jwt/)
کاربران session می‌توانند JWT بگیرند بدون ورود مجدد
✅ مجوزهای غیرمنطقی
مشکل: هر کسی می‌تواند رزرو را تأیید یا حذف کند؟
راه‌حل:

مجوزهای سطح action (@action)
مالک اتاق و مدیر فقط می‌توانند تأیید کنند
👨‍💻 نویسندگان
رضا دادگر - توسعه دهنده اصلی
📄 لایسنس
MIT License - برای جزئیات LICENSE را ببینید

🤝 کمک به پروژه
پیشنهادها و bug report‌ها خوشایند است! لطفاً یک issue یا pull request باز کنید.