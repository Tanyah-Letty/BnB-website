from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Booking, Property
from extensions import db

bookings = Blueprint('bookings', __name__)

@bookings.route('/book/<int:property_id>', methods=['GET', 'POST'])
@login_required
def create(property_id):
    prop = Property.query.get_or_404(property_id)

    if request.method == 'POST':
        check_in_str  = request.form.get('check_in')
        check_out_str = request.form.get('check_out')
        guests        = request.form.get('guests', type=int)
        special_req   = request.form.get('special_requests', '')

        try:
            check_in  = datetime.strptime(check_in_str,  '%Y-%m-%d').date()
            check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Please provide valid dates.', 'danger')
            return render_template('bookings/create.html', property=prop)

        if check_in < date.today():
            flash('Check in date cannot be in the past.', 'danger')
            return render_template('bookings/create.html', property=prop)

        if check_out <= check_in:
            flash('Check out must be after check in.', 'danger')
            return render_template('bookings/create.html', property=prop)

        if guests > prop.max_guests:
            flash(f'Maximum guests for this property is {prop.max_guests}.', 'danger')
            return render_template('bookings/create.html', property=prop)

        conflict = Booking.query.filter(
            Booking.property_id == property_id,
            Booking.status == 'confirmed',
            Booking.check_in < check_out,
            Booking.check_out > check_in
        ).first()

        if conflict:
            flash('Sorry those dates are not available. Please choose different dates.', 'danger')
            return render_template('bookings/create.html', property=prop)

        nights      = (check_out - check_in).days
        total_price = nights * prop.price_per_night

        booking = Booking(
            user_id=current_user.id,
            property_id=property_id,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            total_price=total_price,
            special_requests=special_req,
            status='confirmed'
        )
        db.session.add(booking)
        db.session.commit()

        flash(f'Booking confirmed! Reference: {booking.reference}', 'success')
        return redirect(url_for('bookings.confirmation', booking_id=booking.id))

    return render_template('bookings/create.html', property=prop)


@bookings.route('/bookings/<int:booking_id>')
@login_required
def confirmation(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))
    return render_template('bookings/confirmation.html', booking=booking)


@bookings.route('/my-bookings')
@login_required
def my_bookings():
    today = date.today()
    all_bookings = Booking.query.filter_by(
        user_id=current_user.id
    ).order_by(Booking.created_at.desc()).all()

    upcoming = [b for b in all_bookings if b.check_in >= today and b.status == 'confirmed']
    past     = [b for b in all_bookings if b.check_in < today  or  b.status != 'confirmed']

    return render_template(
        'bookings/my_bookings.html',
        upcoming=upcoming,
        past=past
    )


@bookings.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))

    if booking.status != 'confirmed':
        flash('This booking cannot be cancelled.', 'warning')
        return redirect(url_for('bookings.my_bookings'))

    booking.status = 'cancelled'
    db.session.commit()
    flash('Your booking has been cancelled.', 'info')
    return redirect(url_for('bookings.my_bookings'))