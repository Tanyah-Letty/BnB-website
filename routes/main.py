from flask import Blueprint, render_template, request, flash, redirect, url_for
from models import Property
from extensions import db

main = Blueprint('main', __name__)

@main.route('/')
def home():
    featured = Property.query.filter_by(is_available=True).limit(6).all()
    types = db.session.query(Property.property_type if hasattr(Property, 'property_type') else Property.title).distinct().all()
    return render_template('main/home.html', properties=featured)

@main.route('/about')
def about():
    stats = {
        'properties': Property.query.filter_by(is_available=True).count(),
        'guests': 12000,
        'rating': 4.9
    }
    return render_template('main/about.html', stats=stats)

@main.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name    = request.form.get('name',    '').strip()
        email   = request.form.get('email',   '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not all([name, email, subject, message]):
            flash('Please fill in all fields.', 'danger')
            return render_template('main/contact.html')

        flash('Thank you! We will get back to you within 24 hours.', 'success')
        return redirect(url_for('main.contact'))

    return render_template('main/contact.html')

@main.route('/services')
def services():
    return render_template('main/services.html')

@main.route('/blog')
def blog():
    posts = [
        {
            'id': 1,
            'title': '10 Tips for Finding the Perfect Rental Home',
            'excerpt': 'Finding the right rental property can be challenging. Here are the top tips to help you make the best choice when booking your next stay.',
            'author': 'Staicey Murandu',
            'date': 'February 20, 2026',
            'category': 'Travel Tips',
            'image': 'https://images.unsplash.com/photo-1499793983690-e29da59ef1c2?w=600'
        },
        {
            'id': 2,
            'title': 'Zimbabwe in Winter: Why Its Better Than You Think',
            'excerpt': 'With its mild weather, incredible wildlife viewing, fewer crowds, scenic landscapes, festivals, and value for money, Zimbabwe is an ideal winter destination .',
            'author': 'Mhlon Farnahando',
            'date': 'January 29, 2026',
            'category': 'Destination Guide',
            'image': 'https://cdn.getyourguide.com/image/format=auto,fit=crop,gravity=auto,quality=60,width=535,height=400,dpr=1/tour_img/37ce7c81a57f55539e8f1e77319e0ff35b46de9c40bb5e1fd1dcc2ca5121040c.jpeg'
        },
        {
            'id': 3,
            'title': 'How to Be a 5 Star BnB Host',
            'excerpt': 'From welcome baskets to perfect check in experiences, our most loved hosts share the small details that earn glowing reviews every time.',
            'author': 'Tanyah Murinda',
            'date': 'January 15, 2026',
            'category': 'Hosting Tips',
            'image': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600'
        },
        {
            'id': 4,
            'title': 'Safari Packing List: What to Bring',
            'excerpt': 'Bush plane weight limits are strict. Our definitive packing guide ensures you are perfectly equipped for the African wilderness.',
            'author': 'Tariro Mbiri',
            'date': 'December 10, 2025',
            'category': 'Travel Tips',
            'image': 'https://cdn.getyourguide.com/image/format=auto,fit=crop,gravity=auto,quality=60,height=490,dpr=1/tour_img/cba0c49665aa40df4a03b54c52aef92ebb7984a1a08a2b4a0d0afc8eb455a22d.jpeg'
        },
        {
            'id': 5,
            'title': 'Garden Route Road Trip: 7 Day Itinerary',
            'excerpt': 'Needless to say, the Garden Route offers something for everyone and its accommodation is equally varied.The most popular route is the Victoria Falls to Harare route, passing through Hwange National Park, the Eastern Highlands, and Great Zimbabwe. Here is our day by day guide.',
            'author': 'Mahlon Faranhando',
            'date': 'November 28, 2025',
            'category': 'Itinerary',
            'image': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600'
        },
        {
            'id': 6,
            'title': 'Hwange National Park vs Matobo National Park: Zimbabwe is a country rich in natural beauty and historical significance, how do you decide which to visit first?',
            'excerpt': 'Two of Zimbabwes greatest destinations. If its worth doing, we have got it. Find the best tours and activities for your trip. Spend your trip making memories, not missing out while you are waiting in line.. We help you decide.',
            'author': 'Tanyah Murinda',
            'date': 'October 15, 2025',
            'category': 'Destination Guide',
            'image': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600'
        },
    ]
    return render_template('main/blog.html', posts=posts)

@main.route('/blog/<int:post_id>')
def blog_post(post_id):
    return render_template('main/blog_post.html', post_id=post_id)