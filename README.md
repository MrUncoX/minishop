# MiniShop | مینی‌شاپ

**[فارسی](#فارسی) · [English](#english)**

---

## فارسی

مینی‌شاپ یک فروشگاه اینترنتی آموزشی و دوزبانه است که با **Python** و **Django** توسعه داده شده است. این پروژه با حفظ ساختاری ساده و قابل‌فهم، جریان‌های اصلی یک فروشگاه آنلاین را پیاده‌سازی می‌کند و برای یادگیری عملی توسعه وب مناسب است.

### امکانات

- رابط کاربری فارسی (زبان پیش‌فرض و راست‌چین) و انگلیسی (چپ‌چین)
- ثبت‌نام، ورود، خروج و پروفایل کاربران
- مدیریت دوزبانه دسته‌بندی‌ها، برندها و اطلاعات محصولات
- تصویر محصول، جست‌وجو، فیلتر، صفحه‌بندی، تخفیف و مدیریت موجودی
- سبد خرید مبتنی بر Session برای کاربران مهمان و واردشده
- ثبت سفارش ویژه کاربران واردشده و مشاهده تاریخچه سفارش‌ها
- پرداخت شبیه‌سازی‌شده؛ بدون اتصال به درگاه واقعی و بدون دریافت اطلاعات کارت بانکی
- داشبورد مدیریتی اختصاصی با دسترسی محدود به کاربران دارای مجوز کارکنان

### فناوری‌ها

- Python 3.15.2
- Django 6.1.3
- Pillow 13.0.0
- SQLite برای توسعه محلی
- HTML، CSS، Bootstrap 5.3 و JavaScript ساده

نسخه وابستگی‌ها در فایل `requirements.txt` مشخص شده است.

### ساختار پروژه

```text
minishop/
├── apps/
│   ├── accounts/
│   ├── cart/
│   ├── categories/
│   ├── orders/
│   └── products/
├── config/                  # تنظیمات، آدرس‌ها و پیکربندی داشبورد Django
├── locale/                  # فایل‌های ترجمه فارسی و انگلیسی
├── static/                  # فایل‌های استاتیک مشترک
├── templates/               # قالب‌های مشترک
├── .env.example             # الگوی متغیرهای محیطی
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

پایگاه داده محلی SQLite، فایل‌های بارگذاری‌شده، محیط مجازی و فایل‌های حاوی اطلاعات محرمانه عمداً در Git قرار نمی‌گیرند.

### راه‌اندازی در محیط محلی

#### ویندوز (PowerShell)

```powershell
git clone https://github.com/MrUncoX/minishop.git
cd minishop
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

# ساخت کلید محرمانه مخصوص محیط توسعه
$env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
$env:DJANGO_DEBUG = "True"
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,[::1]"

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

#### لینوکس و macOS

```bash
git clone https://github.com/MrUncoX/minishop.git
cd minishop
python3.15 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=True
export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1,[::1]"

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

پس از اجرای سرور، نشانی‌های زیر در دسترس هستند:

- فروشگاه فارسی: <http://127.0.0.1:8000/>
- فروشگاه انگلیسی: <http://127.0.0.1:8000/en/>
- داشبورد اختصاصی کارکنان: <http://127.0.0.1:8000/dashboard/>
- پنل پیش‌فرض Django: <http://127.0.0.1:8000/admin/>

برای ورود به داشبورد اختصاصی، کاربر باید مجوز `is_staff=True` داشته باشد. می‌توانید هنگام ساخت superuser این دسترسی را ایجاد کنید یا آن را از پنل مدیریت Django اختصاص دهید.

### متغیرهای محیطی

| متغیر | کاربرد | مقدار پیش‌فرض در توسعه محلی |
|---|---|---|
| `DJANGO_SECRET_KEY` | کلید امضای رمزنگاری Django | در صورت نبود، فقط از مقدار جایگزین محلی استفاده می‌شود |
| `DJANGO_DEBUG` | فعال یا غیرفعال‌کردن حالت اشکال‌زدایی | `True` |
| `DJANGO_ALLOWED_HOSTS` | فهرست نام میزبان‌های مجاز با جداکننده ویرگول | `localhost,127.0.0.1,[::1]` |

فایل `config/settings.py` این متغیرها را مستقیماً از محیط سیستم می‌خواند و فایل `.env` را به‌صورت خودکار بارگذاری نمی‌کند. اطلاعات محرمانه واقعی را هرگز در مخزن قرار ندهید. هنگام تنظیم `DJANGO_DEBUG=False`، تعیین هر دو متغیر `DJANGO_SECRET_KEY` و `DJANGO_ALLOWED_HOSTS` الزامی است.

### پایگاه داده و فایل‌های بارگذاری‌شده

پروژه به‌صورت پیش‌فرض از SQLite استفاده می‌کند. برای ساخت پایگاه داده محلی، دستور `python manage.py migrate` را اجرا کنید. تصاویر محصولات در پوشه `media/` ذخیره می‌شوند. پایگاه داده و فایل‌های بارگذاری‌شده، داده‌های محلی هستند و در Git نگهداری نمی‌شوند.

### ترجمه‌ها

فایل‌های ترجمه در مسیرهای `locale/fa/` و `locale/en/` قرار دارند. برای به‌روزرسانی ترجمه‌ها، ابتدا GNU gettext را نصب کنید و سپس دستورات زیر را اجرا کنید:

```bash
python manage.py makemessages -l fa -l en
python manage.py compilemessages
```

### بررسی و اجرای تست‌ها

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

مجموعه تست فعلی پروژه شامل ۱۳۸ تست است.

### امنیت و محدوده پروژه

مینی‌شاپ یک پروژه آموزشی است و نباید بدون آماده‌سازی‌های لازم به‌عنوان فروشگاه عملیاتی استفاده شود. پرداخت صرفاً شبیه‌سازی شده و برنامه اطلاعات کارت بانکی دریافت نمی‌کند. پیش از استقرار، یک کلید محرمانه قوی و خصوصی تنظیم کنید، `DJANGO_DEBUG=False` قرار دهید، میزبان‌های مجاز و تنظیمات HTTPS و امنیت را پیکربندی کنید، پایگاه داده عملیاتی و میزبانی فایل‌های static/media را ایمن‌سازی کنید و بررسی امنیتی استقرار را انجام دهید. در نسخه نمایشی عمومی از اطلاعات واقعی مشتریان استفاده نکنید.

برای آشنایی با اصول توسعه و قراردادهای پروژه، فایل `agents.md` را ببینید.

---

## English

MiniShop is an educational, bilingual e-commerce application built with **Python** and **Django**. It demonstrates the core workflows of an online store while keeping the codebase small, readable, and suitable for hands-on learning.

### Features

- Persian (default, RTL) and English (LTR) user interfaces
- User registration, login, logout, and profiles
- Bilingual categories, brands, and product information
- Product images, search, filters, pagination, discounts, and stock management
- Session-based shopping cart for anonymous and authenticated visitors
- Authenticated checkout and user-specific order history
- Simulated payment flow; no real payment gateway or card data is used
- Custom staff dashboard with server-side access control

### Technology stack

- Python 3.15.2
- Django 6.1.3
- Pillow 13.0.0
- SQLite for local development
- HTML, CSS, Bootstrap 5.3, and minimal vanilla JavaScript

Dependencies are pinned in `requirements.txt`.

### Project structure

```text
minishop/
├── apps/
│   ├── accounts/
│   ├── cart/
│   ├── categories/
│   ├── orders/
│   └── products/
├── config/                  # Django settings, URLs, and dashboard configuration
├── locale/                  # Persian and English translation catalogs
├── static/                  # Shared static assets
├── templates/               # Shared templates
├── .env.example             # Environment-variable template
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

The local SQLite database, uploaded media, virtual environment, and secret environment files are intentionally excluded from Git.

### Run locally

#### Windows (PowerShell)

```powershell
git clone https://github.com/MrUncoX/minishop.git
cd minishop
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

# Generate a local development secret key.
$env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
$env:DJANGO_DEBUG = "True"
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,[::1]"

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

#### Linux / macOS

```bash
git clone https://github.com/MrUncoX/minishop.git
cd minishop
python3.15 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=True
export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1,[::1]"

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

After starting the development server, open:

- Persian storefront: <http://127.0.0.1:8000/>
- English storefront: <http://127.0.0.1:8000/en/>
- Custom staff dashboard: <http://127.0.0.1:8000/dashboard/>
- Django admin: <http://127.0.0.1:8000/admin/>

The custom dashboard requires a user with `is_staff=True`. Create one with `createsuperuser` or grant the permission through Django admin.

### Environment variables

| Variable | Purpose | Local development default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django cryptographic signing key | A local-only fallback is used if omitted |
| `DJANGO_DEBUG` | Enables or disables debug mode | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed host names | `localhost,127.0.0.1,[::1]` |

`config/settings.py` reads these variables directly; it does not automatically load a `.env` file. Never commit real secrets. When `DJANGO_DEBUG=False`, both `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS` must be set.

### Database and uploaded files

The project uses SQLite by default. Run `python manage.py migrate` to create a fresh local database. Product uploads are stored under `media/`. The database and uploaded files are local data and are not tracked by Git.

### Translations

Translation catalogs are stored in `locale/fa/` and `locale/en/`. Install GNU gettext, then run:

```bash
python manage.py makemessages -l fa -l en
python manage.py compilemessages
```

### Checks and tests

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The current test suite contains 138 tests.

### Security and project scope

MiniShop is an educational project, not a production-ready commerce platform. Payment is simulated and the application does not collect card details. Before deployment, configure a strong private secret key, set `DJANGO_DEBUG=False`, configure allowed hosts and HTTPS/security settings, choose and secure a production database, configure static/media hosting, and perform a deployment security review. Do not use real customer data in a public demo.

See `agents.md` for the project's development conventions and educational workflow.
