from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import User
from extensions import db

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    if request.method == 'POST':
        first_name       = request.form.get('first_name', '').strip()
        last_name        = request.form.get('last_name',  '').strip()
        email            = request.form.get('email',      '').strip().lower()
        phone            = request.form.get('phone',      '').strip()
        password         = request.form.get('password',   '')
        confirm_password = request.form.get('confirm_password', '')
        is_host          = request.form.get('is_host') == 'on'

        if not all([first_name, last_name, email, password]):
            flash('Please fill in all required fields.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
            return render_template('auth/register.html')

        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            is_host=is_host
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash(f'Welcome {first_name}! Your account has been created.', 'success')
        return redirect(url_for('main.home'))

    return render_template('auth/register.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    if request.method == 'POST':
        email    = request.form.get('email',    '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back {user.first_name}!', 'success')
            return redirect(request.args.get('next') or url_for('main.home'))

        flash('Incorrect email or password.', 'danger')

    return render_template('auth/login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))


@auth.route('/profile')
@login_required
def profile():
    from models import Booking
    my_bookings = Booking.query.filter_by(
        user_id=current_user.id
    ).order_by(Booking.created_at.desc()).all()
    return render_template('auth/profile.html', my_bookings=my_bookings)