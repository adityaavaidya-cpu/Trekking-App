from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models.models import User, Trek, Booking
from app import db, bcrypt
from functools import wraps
from datetime import datetime, date

admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.filter_by(role='user').count()
    total_staff = User.query.filter_by(role='staff').count()
    total_treks = Trek.query.count()
    total_bookings = Booking.query.count()
    open_treks = Trek.query.filter_by(status='Open').count()
    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(5).all()
    # Chart data
    treks = Trek.query.all()
    trek_names = [t.name[:20] for t in treks]
    trek_bookings = [Booking.query.filter_by(trek_id=t.id).count() for t in treks]
    return render_template('admin/dashboard.html',
        total_users=total_users, total_staff=total_staff,
        total_treks=total_treks, total_bookings=total_bookings,
        open_treks=open_treks, recent_bookings=recent_bookings,
        trek_names=trek_names, trek_bookings=trek_bookings)

@admin.route('/treks')
@login_required
@admin_required
def treks():
    all_treks = Trek.query.order_by(Trek.created_at.desc()).all()
    staff_list = User.query.filter_by(role='staff').all()
    return render_template('admin/treks.html', treks=all_treks, staff_list=staff_list)

@admin.route('/treks/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_trek():
    staff_list = User.query.filter_by(role='staff').all()
    if request.method == 'POST':
        slots = int(request.form.get('total_slots', 0))
        trek = Trek(
            name=request.form.get('name'),
            description=request.form.get('description'),
            location=request.form.get('location'),
            difficulty=request.form.get('difficulty'),
            duration_days=int(request.form.get('duration_days', 1)),
            price=float(request.form.get('price', 0)),
            total_slots=slots,
            available_slots=slots,
            start_date=datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date() if request.form.get('start_date') else None,
            end_date=datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date() if request.form.get('end_date') else None,
            status=request.form.get('status', 'Open'),
            image_url=request.form.get('image_url', ''),
            assigned_staff_id=request.form.get('assigned_staff_id') or None
        )
        db.session.add(trek)
        db.session.commit()
        flash('Trek added successfully!', 'success')
        return redirect(url_for('admin.treks'))
    return render_template('admin/trek_form.html', trek=None, staff_list=staff_list)

@admin.route('/treks/edit/<int:trek_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    staff_list = User.query.filter_by(role='staff').all()
    if request.method == 'POST':
        trek.name = request.form.get('name')
        trek.description = request.form.get('description')
        trek.location = request.form.get('location')
        trek.difficulty = request.form.get('difficulty')
        trek.duration_days = int(request.form.get('duration_days', 1))
        trek.price = float(request.form.get('price', 0))
        trek.total_slots = int(request.form.get('total_slots', trek.total_slots))
        trek.status = request.form.get('status')
        trek.image_url = request.form.get('image_url', '')
        trek.assigned_staff_id = request.form.get('assigned_staff_id') or None
        if request.form.get('start_date'):
            trek.start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        if request.form.get('end_date'):
            trek.end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date()
        db.session.commit()
        flash('Trek updated successfully!', 'success')
        return redirect(url_for('admin.treks'))
    return render_template('admin/trek_form.html', trek=trek, staff_list=staff_list)

@admin.route('/treks/delete/<int:trek_id>', methods=['POST'])
@login_required
@admin_required
def delete_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    db.session.delete(trek)
    db.session.commit()
    flash('Trek deleted.', 'success')
    return redirect(url_for('admin.treks'))

@admin.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)

@admin.route('/users/add_staff', methods=['GET', 'POST'])
@login_required
@admin_required
def add_staff():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone')
        if User.query.filter_by(email=email).first():
            flash('Email already exists.', 'danger')
            return render_template('admin/add_staff.html')
        hashed = bcrypt.generate_password_hash(password).decode('utf-8')
        staff = User(name=name, email=email, password=hashed, phone=phone, role='staff')
        db.session.add(staff)
        db.session.commit()
        flash('Staff member added!', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/add_staff.html')

@admin.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete admin.', 'danger')
        return redirect(url_for('admin.users'))
    db.session.delete(user)
    db.session.commit()
    flash('User removed.', 'success')
    return redirect(url_for('admin.users'))

@admin.route('/bookings')
@login_required
@admin_required
def bookings():
    all_bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('admin/bookings.html', bookings=all_bookings)

@admin.route('/bookings/cancel/<int:booking_id>', methods=['POST'])
@login_required
@admin_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status != 'Cancelled':
        booking.status = 'Cancelled'
        booking.trek.available_slots += booking.num_persons
        db.session.commit()
        flash('Booking cancelled and slots restored.', 'success')
    return redirect(url_for('admin.bookings'))

# --- API Endpoints ---
@admin.route('/api/treks', methods=['GET'])
@login_required
@admin_required
def api_treks():
    treks = Trek.query.all()
    return jsonify([{
        'id': t.id, 'name': t.name, 'location': t.location,
        'status': t.status, 'available_slots': t.available_slots,
        'price': t.price, 'difficulty': t.difficulty
    } for t in treks])

@admin.route('/api/bookings', methods=['GET'])
@login_required
@admin_required
def api_bookings():
    bookings = Booking.query.all()
    return jsonify([{
        'id': b.id, 'user': b.trekker.name, 'trek': b.trek.name,
        'status': b.status, 'date': b.booking_date.strftime('%Y-%m-%d'),
        'persons': b.num_persons, 'total_price': b.total_price
    } for b in bookings])
