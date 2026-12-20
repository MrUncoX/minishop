# MiniShop

MiniShop is an educational bilingual e-commerce application built with Django. It demonstrates common online-store workflows while keeping the architecture small and suitable for learning.

## Features

- Persian (default, RTL) and English (LTR) interfaces.
- Account registration, login, logout, and user profiles.
- Bilingual categories, brands, and product information.
- Product images, search, filters, pagination, discounts, and stock management.
- Session-based shopping cart for anonymous and authenticated visitors.
- Authenticated checkout, order history, and order-item snapshots.
- Simulated payment flow; no real payment gateway or card data is used.
- Staff-only custom dashboard for managing store data and orders.

## Technology stack

- Python 3.15.2
- Django 6.1.3
- Pillow 13.0.0
- SQLite for local development
- HTML, CSS, Bootstrap 5.3, and minimal vanilla JavaScript

Dependencies are pinned in `requirements.txt`.

## Project structure

```text
minishop/
├── apps/
│   ├── accounts/
│   ├── cart/
│   ├── categories/
│   ├── orders/
│   └── products/
├── config/                  # Django settings, URLs, and dashboard configuration
├── locale/                  # Persian and English gettext catalogs
├── static/                  # Shared static assets
├── templates/               # Shared templates
├── .env.example             # Environment-variable template
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

The local SQLite database, uploaded media, virtual environment, and secret environment files are intentionally excluded from Git.

## Run locally

### Windows (PowerShell)

```powershell
git clone <REPOSITORY_URL>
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

### macOS / Linux

```bash
git clone <REPOSITORY_URL>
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

Open the application at:

- Persian: <http://127.0.0.1:8000/>
- English: <http://127.0.0.1:8000/en/>
- Custom staff dashboard: <http://127.0.0.1:8000/dashboard/>
- Django admin: <http://127.0.0.1:8000/admin/>

The custom dashboard requires a user with `is_staff=True`. Create one with `createsuperuser` or grant the permission through Django admin.

## Environment variables

| Variable | Purpose | Local development default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django cryptographic signing key | An explicitly local-only fallback is used if omitted |
| `DJANGO_DEBUG` | Enables/disables debug mode | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed host names | `localhost,127.0.0.1,[::1]` |

`config/settings.py` reads these variables directly; it does not automatically load a `.env` file. Never commit real secrets. When `DJANGO_DEBUG=False`, both `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS` must be set.

## Database and uploaded files

The project uses SQLite by default. Run `python manage.py migrate` to create a fresh local database. Product uploads are stored under `media/`; both the database and uploaded files are local data and are not tracked by Git.

## Translations

Translation catalogs are stored in `locale/fa/` and `locale/en/`. To update them, install GNU gettext and run:

```bash
python manage.py makemessages -l fa -l en
python manage.py compilemessages
```

## Checks and tests

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The current test suite contains 138 tests.

## Security and project scope

MiniShop is an educational project, not a production-ready commerce platform. Payment is simulated and the application does not collect card details. Before deployment, configure a strong private secret key, set `DJANGO_DEBUG=False`, configure allowed hosts and HTTPS/security settings, choose and secure a production database, configure static/media hosting, and perform a deployment security review. Do not use real customer data in a public demo.

See `agents.md` for the project's development conventions and educational workflow.
