# TrekVista – Trekking Management Application

## Setup & Run

1. **Install dependencies**
   ```
   pip install -r requirements.txt
   ```

2. **Run the app**
   ```
   python app.py
   ```

3. **Open in browser**: http://127.0.0.1:5000

## Demo Credentials
| Role  | Email            | Password  |
|-------|------------------|-----------|
| Admin | admin@trek.com   | admin123  |
| Staff | staff@trek.com   | staff123  |
| User  | user@trek.com    | user123   |

## Features
- Role-based access: Admin, Staff, Trekker
- Admin: manage treks, users, bookings, charts
- Staff: manage assigned treks, update status, complete bookings
- Users: register, browse/search/book treks, cancel bookings, edit profile
- Overbooking prevention
- Trek auto-closes when slots are full
- Booking history per user
- REST API endpoints (JSON) for treks and bookings
- Bootstrap 5 responsive UI

## Folder Structure
```
trekking_app/
├── app.py
├── requirements.txt
├── models/
│   └── models.py
├── routes/
│   ├── auth.py
│   ├── admin.py
│   ├── staff.py
│   └── user.py
├── utils/
│   └── seed.py
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/
    ├── base.html
    ├── auth/  (login, register)
    ├── admin/ (dashboard, treks, users, bookings)
    ├── staff/ (dashboard, trek_detail)
    └── user/  (dashboard, treks, trek_detail, bookings, profile)
```

## API Endpoints
| Method | URL                        | Role  | Description         |
|--------|----------------------------|-------|---------------------|
| GET    | /admin/api/treks           | Admin | List all treks JSON |
| GET    | /admin/api/bookings        | Admin | List all bookings   |
| GET    | /user/api/treks            | User  | Open treks JSON     |
