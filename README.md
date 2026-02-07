# IP/MAC Address Validator

A **Computer Networks** web application for validating **IPv4**, **IPv6**, and **MAC** addresses. Built with Django, it provides RFC-compliant validation, helpful error messages, optional corrections, and a dark-themed UI.

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Usage](#usage)
- [Validation Details](#validation-details)
- [Technical Overview](#technical-overview)
- [Configuration](#configuration)
- [Deployment Notes](#deployment-notes)

---

## Features

- **IPv4 validation** — Full RFC 791–style validation: 4 octets, 0–255 per octet, with optional normalization (e.g. leading zeros removed).
- **IPv6 validation** — RFC 2460–style validation using Python’s `ipaddress` module; supports compressed notation (`::`).
- **MAC address validation** — Supports common formats:
  - Colon-separated: `AA:BB:CC:DD:EE:FF`
  - Hyphen-separated: `AA-BB-CC-DD-EE-FF`
  - Period-separated (Cisco): `AAAA.BBBB.CCCC`
  - No separators: `AABBCCDDEEFF`
- **Error analysis** — For invalid input, the app explains what’s wrong (e.g. wrong octet count, out-of-range values, invalid characters).
- **Correction suggestions** — For some invalid IPv4/MAC inputs, a suggested corrected form is shown; users can apply it with one click.
- **Address metadata** — For valid addresses:
  - **IPv4:** Private (RFC 1918), multicast, reserved, loopback.
  - **IPv6:** Multicast, link-local, unique local, loopback.
  - **MAC:** Unicast/multicast/broadcast; optional vendor hint from a small OUI list.
- **Dark theme** — Purple-accented dark UI with clear valid/invalid styling and basic animations.
- **No database models** — Validation is stateless; no address history is stored (SQLite is present for Django admin/sessions only).

---

## Project Structure

```
MyNetworkProject/
├── address_validator/          # Django project package
│   ├── __init__.py
│   ├── settings.py              # Project settings (DB, apps, static, etc.)
│   ├── urls.py                  # Root URL config: admin + validator app
│   ├── wsgi.py                  # WSGI entry point
│   └── asgi.py                  # ASGI entry point
├── validator/                   # Main validation app
│   ├── __init__.py
│   ├── apps.py                  # AppConfig for 'validator'
│   ├── models.py                # Empty (no DB models for validation)
│   ├── views.py                 # Single view: home (GET/POST, calls service)
│   ├── forms.py                 # AddressValidationForm (single text field)
│   ├── services.py              # Core logic: validate_address, IP/MAC helpers
│   ├── urls.py                  # URL pattern: '' -> home
│   ├── admin.py                 # Empty (no model registration)
│   ├── tests.py                 # Placeholder for tests
│   ├── migrations/              # Django migrations (none for validator models)
│   └── templates/
│       └── validator/
│           └── index.html       # Single page: form + result panel + examples
├── static/
│   └── css/
│       └── style.css            # Dark theme, purple accents, result panels
├── manage.py                    # Django CLI entry point
├── db.sqlite3                   # SQLite DB (Django admin/sessions)
├── README.md                    # This file
└── requirements.txt             # Python dependencies (e.g. Django)
```

---

## Requirements

- **Python** 3.8+ (project uses `pathlib`, `ipaddress`; tested with Python 3.14 in structure).
- **Django** 4.x or 5.x (adjust version in `requirements.txt` as needed).
- No extra system libraries; only Python standard library plus Django.

---

## Installation

1. **Clone or download** the project and go to the project root:
   ```bash
   cd d:\Project\MyNetworkProject
   ```

2. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations** (for admin/sessions):
   ```bash
   python manage.py migrate
   ```

5. **(Optional) Create a superuser** for Django admin:
   ```bash
   python manage.py createsuperuser
   ```
   Then open `/admin/` to log in.

---

## Running the Application

From the project root (with virtualenv activated):

```bash
python manage.py runserver
```

- **Local URL:** http://127.0.0.1:8000/  
- **Django admin:** http://127.0.0.1:8000/admin/

To listen on all interfaces (e.g. for LAN access):

```bash
python manage.py runserver 0.0.0.0:8000
```

Ensure `ALLOWED_HOSTS` in `address_validator/settings.py` is set appropriately for your environment (see [Configuration](#configuration)).

---

## Usage

1. Open the app in a browser (e.g. http://127.0.0.1:8000/).
2. Enter an **IP or MAC address** in the text field (e.g. `192.168.1.1`, `2001:db8::1`, `00:1A:2B:3C:4D:5E`).
3. Click **Validate Address** (or submit with Enter).
4. Read the result:
   - **Valid:** Type (IPv4 / IPv6 / MAC), status, optional metadata (private, multicast, vendor hint, etc.), and normalized form if applicable.
   - **Invalid:** Error explanation and, when available, a suggested correction with a “Use This Corrected Version” button.
5. Use **Clear** to reset the form and show the example addresses again.

**Example inputs:**

- **IPv4:** `192.168.1.1`, `10.0.0.1`, `8.8.8.8`, `255.255.255.0`
- **IPv6:** `2001:db8::1`, `fe80::1`, `::1`, `2001:0db8:85a3::8a2e:0370:7334`
- **MAC:** `00:1A:2B:3C:4D:5E`, `AA-BB-CC-DD-EE-FF`, `AABB.CCDD.EEFF`, `001a2b3c4d5e`

---

## Validation Details

### IPv4 (RFC 791)

- Exactly 4 decimal octets separated by `.`.
- Each octet in range 0–255; no leading-zero semantics (validation accepts them; normalized form may strip them).
- Error messages mention octet count, non-numeric characters, and out-of-range values.
- For invalid but “fixable” inputs (e.g. values > 255), a suggested corrected address may be shown.

### IPv6 (RFC 2460)

- Validated via Python’s `ipaddress.IPv6Address`.
- Supports compressed form with `::` (only one `::` allowed).
- Invalid characters or structure produce clear errors; in some cases a suggested fix (e.g. `:::` → `::`) is attempted.

### MAC

- 12 hexadecimal digits; optional separators: `:`, `-`, or `.` (Cisco 4-4-4).
- Case-insensitive; output normalized to colon-separated uppercase.
- Unicast/multicast/broadcast indicated; a small built-in OUI list provides optional vendor hints (e.g. VMware, Dell, Apple).

---

## Technical Overview

| Layer        | File(s)              | Role |
|-------------|----------------------|------|
| **Project** | `address_validator/` | Settings, root URLs, WSGI/ASGI. |
| **Routing** | `validator/urls.py`  | Maps `/` to `home` view. |
| **View**    | `validator/views.py` | `home`: GET shows form; POST reads `address`, calls `validate_address`, renders template with `result` and `address_input`. |
| **Form**    | `validator/forms.py` | `AddressValidationForm`: one required `CharField` (max 100 chars), used for server-side structure (template currently uses raw `input` + POST). |
| **Logic**   | `validator/services.py` | `validate_address()` → `validate_ip_address()` or `validate_mac_address()`; helpers for error analysis and suggestions. |
| **UI**      | `validator/templates/validator/index.html` | Form, examples, result panel (valid/invalid styling, corrected suggestion, Clear / Use corrected). |
| **Styles**  | `static/css/style.css` | Dark theme, purple accents, result panels, responsive and scrollbar tweaks. |

The **home** view does not use the form’s bound instance for rendering the input; it preserves `address_input` in context so the field is repopulated after POST. CSRF is included in the template.

---

## Configuration

- **`address_validator/settings.py`**
  - **SECRET_KEY:** Change for production; do not commit a real secret.
  - **DEBUG:** Set to `False` in production.
  - **ALLOWED_HOSTS:** Set to your domain(s) and/or IPs when not in development (e.g. `['127.0.0.1', 'localhost', 'yourdomain.com']`).
  - **DATABASES:** Default is SQLite (`db.sqlite3`); can be switched to PostgreSQL/MySQL for production.
  - **STATIC_URL / STATICFILES_DIRS:** Static files are served from `static/`; for production, run `collectstatic` and serve via your web server.

- **Static files (production)**  
  Run:
  ```bash
  python manage.py collectstatic
  ```
  and point your web server (e.g. Nginx, Apache) at the collected static root.

---

## Deployment Notes

- Use a production WSGI/ASGI server (e.g. Gunicorn, uWSGI, Daphne) instead of `runserver`.
- Set a strong `SECRET_KEY` and ensure it is not in version control.
- Turn off `DEBUG` and set `ALLOWED_HOSTS` correctly.
- Serve static and media files via the web server or a CDN.
- For HTTPS, configure your reverse proxy (e.g. Nginx) and consider `SECURE_*` and `SESSION_COOKIE_SECURE` in Django settings.

---

## License and Purpose

This project is intended as a **Computer Networks** assignment or demo. It validates IPv4 (RFC 791), IPv6 (RFC 2460), and MAC addresses with a simple, self-contained Django app and a detailed, dark-themed UI.
