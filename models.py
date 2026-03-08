from datetime import datetime
from extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    first_name    = db.Column(db.String(60),  nullable=False)
    last_name     = db.Column(db.String(60),  nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    phone         = db.Column(db.String(25))
    is_host       = db.Column(db.Boolean, default=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    bookings   = db.relationship('Booking',  backref='guest',    lazy=True, foreign_keys='Booking.user_id')
    properties = db.relationship('Property', backref='owner',    lazy=True)
    reviews    = db.relationship('Review',   backref='reviewer', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def initials(self):
        return f'{self.first_name[0]}{self.last_name[0]}'.upper()

class Property(db.Model):
    __tablename__ = 'properties'
    id              = db.Column(db.Integer, primary_key=True)
    title           = db.Column(db.String(120), nullable=False)
    description     = db.Column(db.Text,        nullable=False)
    location        = db.Column(db.String(180), nullable=False)
    price_per_night = db.Column(db.Float,       nullable=False)
    bedrooms        = db.Column(db.Integer, default=1)
    bathrooms       = db.Column(db.Integer, default=1)
    max_guests      = db.Column(db.Integer, default=2)
    amenities       = db.Column(db.String(500))
    image_url       = db.Column(db.String(600))
    is_available    = db.Column(db.Boolean, default=True)
    owner_id        = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship('Booking', backref='property', lazy=True)
    reviews  = db.relationship('Review',  backref='property', lazy=True)

    def get_amenities_list(self):
        if not self.amenities:
            return []
        return [a.strip() for a in self.amenities.split(',')]

    def get_average_rating(self):
        if not self.reviews:
            return None
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 1)

    def get_location_city(self):
        parts = self.location.split(',')
        return parts[0].strip()

class Booking(db.Model):
    __tablename__ = 'bookings'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'),      nullable=False)
    property_id      = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    check_in         = db.Column(db.Date,    nullable=False)
    check_out        = db.Column(db.Date,    nullable=False)
    guests           = db.Column(db.Integer, default=1)
    total_price      = db.Column(db.Float,   nullable=False)
    status           = db.Column(db.String(20), default='confirmed')
    special_requests = db.Column(db.Text)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

    @property
    def reference(self):
        return f'BNB{self.id:05d}'

class Review(db.Model):
    __tablename__ = 'reviews'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'),      nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    rating      = db.Column(db.Integer, nullable=False)
    comment     = db.Column(db.Text,    nullable=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)