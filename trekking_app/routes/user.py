from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models.models import Trek, Booking
from app import db, bcrypt
from functools import wraps

user = Blueprint('user', __name__)

def user_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'user':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@user.route('/dashboard')
@login_required
@user_required
def dashboard():
    my_bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    available_treks = Trek.query.filter_by(status='Open').filter(Trek.available_slots > 0).limit(4).all()
    return render_template('user/dashboard.html', bookings=my_bookings, treks=available_treks)

@user.route('/treks')
@login_required
@user_required
def treks():
    query = request.args.get('q', '')
    difficulty = request.args.get('difficulty', '')
    base = Trek.query.filter_by(status='Open')
    if query:
        base = base.filter(Trek.name.ilike(f'%{query}%') | Trek.location.ilike(f'%{query}%'))
    if difficulty:
        base = base.filter_by(difficulty=difficulty)
    all_treks = base.all()
    return render_template('user/treks.html', treks=all_treks, query=query, difficulty=difficulty)

@user.route('/treks/<int:trek_id>')
@login_required
@user_required
def trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    already_booked = Booking.query.filter_by(user_id=current_user.id, trek_id=trek_id, status='Confirmed').first()
    return render_template('user/trek_detail.html', trek=trek, already_booked=already_booked)

@user.route('/book/<int:trek_id>', methods=['POST'])
@login_required
@user_required
def book_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.status != 'Open':
        flash('This trek is not open for booking.', 'danger')
        return redirect(url_for('user.treks'))
    num_persons = int(request.form.get('num_persons', 1))
    if num_persons < 1 or num_persons > trek.available_slots:
        flash(f'Only {trek.available_slots} slot(s) available.', 'danger')
        return redirect(url_for('user.trek_detail', trek_id=trek_id))
    already = Booking.query.filter_by(user_id=current_user.id, trek_id=trek_id, status='Confirmed').first()
    if already:
        flash('You have already booked this trek.', 'warning')
        return redirect(url_for('user.my_bookings'))
    booking = Booking(
        user_id=current_user.id,
        trek_id=trek_id,
        num_persons=num_persons,
        total_price=trek.price * num_persons,
        status='Confirmed'
    )
    trek.available_slots -= num_persons
    if trek.available_slots == 0:
        trek.status = 'Closed'
    db.session.add(booking)
    db.session.commit()
    flash(f'Trek booked successfully! Total: ₹{booking.total_price:.0f}', 'success')
    return redirect(url_for('user.my_bookings'))

@user.route('/bookings')
@login_required
@user_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/bookings.html', bookings=bookings)

@user.route('/bookings/cancel/<int:booking_id>', methods=['POST'])
@login_required
@user_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('user.my_bookings'))
    if booking.status != 'Confirmed':
        flash('Only confirmed bookings can be cancelled.', 'warning')
        return redirect(url_for('user.my_bookings'))
    booking.status = 'Cancelled'
    booking.trek.available_slots += booking.num_persons
    if booking.trek.status == 'Closed':
        booking.trek.status = 'Open'
    db.session.commit()
    flash('Booking cancelled successfully.', 'info')
    return redirect(url_for('user.my_bookings'))

@user.route('/profile', methods=['GET', 'POST'])
@login_required
@user_required
def profile():
    from models.models import User
    from app import db
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name)
        current_user.phone = request.form.get('phone', current_user.phone)
        new_password = request.form.get('new_password', '')
        if new_password:
            current_user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('user.profile'))
    return render_template('user/profile.html')

# API
@user.route('/api/treks')
@login_required
@user_required
def api_treks():
    treks = Trek.query.filter_by(status='Open').all()
    return jsonify([{
        'id': t.id, 'name': t.name, 'location': t.location,
        'price': t.price, 'available_slots': t.available_slots,
        'difficulty': t.difficulty, 'duration_days': t.duration_days
    } for t in treks])
