from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Property, Review
from extensions import db

properties = Blueprint('properties', __name__)

@properties.route('/properties')
def list_properties():
    location  = request.args.get('location', '')
    max_price = request.args.get('max_price', type=float)
    min_price = request.args.get('min_price', type=float)
    guests    = request.args.get('guests',    type=int)
    bedrooms  = request.args.get('bedrooms',  type=int)

    query = Property.query.filter_by(is_available=True)

    if location:
        query = query.filter(Property.location.ilike(f'%{location}%'))
    if max_price:
        query = query.filter(Property.price_per_night <= max_price)
    if min_price:
        query = query.filter(Property.price_per_night >= min_price)
    if guests:
        query = query.filter(Property.max_guests >= guests)
    if bedrooms:
        query = query.filter(Property.bedrooms >= bedrooms)

    all_properties = query.all()

    return render_template(
        'properties/list.html',
        properties=all_properties,
        filters={
            'location':  location,
            'max_price': max_price,
            'min_price': min_price,
            'guests':    guests,
            'bedrooms':  bedrooms
        }
    )


@properties.route('/properties/<int:property_id>')
def detail(property_id):
    prop    = Property.query.get_or_404(property_id)
    reviews = Review.query.filter_by(
        property_id=property_id
    ).order_by(Review.created_at.desc()).all()

    user_has_reviewed = False
    if current_user.is_authenticated:
        user_has_reviewed = Review.query.filter_by(
            user_id=current_user.id,
            property_id=property_id
        ).first() is not None

    return render_template(
        'properties/detail.html',
        property=prop,
        reviews=reviews,
        user_has_reviewed=user_has_reviewed
    )


@properties.route('/properties/<int:property_id>/review', methods=['POST'])
@login_required
def submit_review(property_id):
    rating  = request.form.get('rating',  type=int)
    comment = request.form.get('comment', '').strip()

    if not rating or not comment:
        flash('Please provide both a rating and a comment.', 'danger')
        return redirect(url_for('properties.detail', property_id=property_id))

    if rating < 1 or rating > 5:
        flash('Rating must be between 1 and 5.', 'danger')
        return redirect(url_for('properties.detail', property_id=property_id))

    existing = Review.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()

    if existing:
        flash('You have already reviewed this property.', 'warning')
        return redirect(url_for('properties.detail', property_id=property_id))

    review = Review(
        user_id=current_user.id,
        property_id=property_id,
        rating=rating,
        comment=comment
    )
    db.session.add(review)
    db.session.commit()

    flash('Your review has been posted. Thank you!', 'success')
    return redirect(url_for('properties.detail', property_id=property_id))