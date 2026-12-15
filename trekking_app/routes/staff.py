from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.models import Trek, Booking
from app import db
from functools import wraps

staff = Blueprint('staff', __name__)

def staff_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ('staff', 'admin'):
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@staff.route('/dashboard')
@login_required
@staff_required
def dashboard():
    my_treks = Trek.query.filter_by(assigned_staff_id=current_user.id).all()
    my_trek_ids = [t.id for t in my_treks]
    my_bookings = Booking.query.filter(Booking.trek_id.in_(my_trek_ids)).order_by(Booking.booking_date.desc()).all()
    return render_template('staff/dashboard.html', treks=my_treks, bookings=my_bookings)

@staff.route('/trek/<int:trek_id>')
@login_required
@staff_required
def trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id and current_user.role != 'admin':
        flash('You are not assigned to this trek.', 'danger')
        return redirect(url_for('staff.dashboard'))
    bookings = Booking.query.filter_by(trek_id=trek_id).all()
    return render_template('staff/trek_detail.html', trek=trek, bookings=bookings)

@staff.route('/trek/<int:trek_id>/update_status', methods=['POST'])
@login_required
@staff_required
def update_status(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id and current_user.role != 'admin':
        flash('Not authorized.', 'danger')
        return redirect(url_for('staff.dashboard'))
    new_status = request.form.get('status')
    if new_status in ('Open', 'Closed', 'Cancelled'):
        trek.status = new_status
        db.session.commit()
        flash(f'Trek status updated to {new_status}.', 'success')
    return redirect(url_for('staff.trek_detail', trek_id=trek_id))

@staff.route('/booking/<int:booking_id>/complete', methods=['POST'])
@login_required
@staff_required
def complete_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.trek.assigned_staff_id != current_user.id and current_user.role != 'admin':
        flash('Not authorized.', 'danger')
        return redirect(url_for('staff.dashboard'))
    booking.status = 'Completed'
    db.session.commit()
    flash('Booking marked as completed.', 'success')
    return redirect(url_for('staff.trek_detail', trek_id=booking.trek_id))
