# TrekVista 🏔️

A lightweight, role-based trekking management and booking app built with **Flask** and **SQLite**.

Whether you're a trekker browsing upcoming Himalayan trails, a guide managing your assigned group, or an admin keeping an eye on bookings and slot counts, TrekVista keeps the whole workflow in one clean dashboard—no complicated setup required.

---

## What It Does

TrekVista separates the experience into three roles, each with its own dashboard and permissions:

- **Trekkers (`user`)**
  - Register a new account or sign in, and update profile details or password anytime.
  - Browse open treks and filter by name, location, or difficulty (`Easy`, `Moderate`, `Hard`).
  - Book spots for one or more people—with built-in overbooking protection and duplicate-booking checks.
  - View booking history and cancel confirmed trips (which automatically frees up slots and reopens full treks).

- **Staff / Trek Leads (`staff`)**
  - View only the treks assigned to them along with the trekkers booked on each trip.
  - Update trek status (`Open`, `Closed`, `Cancelled`) as conditions or availability change.
  - Mark individual bookings as `Completed` once a trek wraps up.

- **Admins (`admin`)**
  - Monitor total trekkers, staff, treks, and bookings from a dashboard with Chart.js visualizations.
  - Create, edit, assign staff to, or delete treks.
  - Add new staff accounts and manage users or cancel bookings (automatically restoring slots).

---

## Tech Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt
- **Database:** SQLite (`trekking.db`, auto-created and seeded on first run)
- **Frontend:** Jinja2 templates, Bootstrap 5, Bootstrap Icons, Chart.js

---

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/adityaavaidya-cpu/Trekking-App.git
   cd Trekking-App/trekking_app
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**
   ```bash
   python app.py
   ```

5. **Open it in your browser**
   Head to [http://127.0.0.1:5000](http://127.0.0.1:5000).

> On the very first launch, `app.py` automatically creates the SQLite database and seeds 5 sample treks (*Himalayan Base Camp*, *Valley of Flowers*, *Kedarkantha Peak*, *Roopkund Mystery Lake*, and *Hampta Pass Crossing*) along with the demo accounts below.

---

## Demo Accounts

Want to test every role right away? Use these seeded credentials:

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@trek.com` | `admin123` |
| **Staff** | `staff@trek.com` | `staff123` |
| **Trekker** | `user@trek.com` | `user123` |

---

## Project Structure

```text
Trekking-App/
├── .gitignore
├── README.md
└── trekking_app/
    ├── app.py                  # Flask app factory & database bootstrap
    ├── requirements.txt        # Python dependencies
    ├── models/
    │   └── models.py           # User, Trek, and Booking SQLAlchemy models
    ├── routes/
    │   ├── auth.py             # Login, registration, logout
    │   ├── admin.py            # Admin dashboard, CRUD, and admin JSON APIs
    │   ├── staff.py            # Assigned treks & booking completion
    │   └── user.py             # Trek discovery, booking, cancellation, profile
    ├── utils/
    │   └── seed.py             # Initial users and sample treks
    ├── static/
    │   ├── css/style.css
    │   └── js/main.js
    └── templates/
        ├── base.html
        ├── auth/               # login, register
        ├── admin/              # dashboard, treks, trek_form, users, add_staff, bookings
        ├── staff/              # dashboard, trek_detail
        └── user/               # dashboard, treks, trek_detail, bookings, profile
```

---

## JSON API Endpoints

All API routes require an authenticated session with the matching role:

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/admin/api/treks` | Admin | Returns all treks with slot counts, pricing, and status |
| `GET` | `/admin/api/bookings` | Admin | Returns all bookings with user, trek, headcount, and total price |
| `GET` | `/user/api/treks` | Trekker | Returns all currently `Open` treks |

---

## Note Before Deploying

The default `SECRET_KEY` in `trekking_app/app.py` is meant for local development. If you host this anywhere publicly, swap it out for an environment variable and turn off `debug=True`.
