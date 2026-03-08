from flask import Flask
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'bnb-secret-key-2025'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bnb.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    from routes.auth import auth
    from routes.main import main
    from routes.bookings import bookings
    from routes.properties import properties

    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(bookings)
    app.register_blueprint(properties)

    with app.app_context():
        db.create_all()
        seed_data()

    return app

def seed_data():
    from models import Property
    if Property.query.count() == 0:
        sample = [
            Property(
                title='Clifton Beachfront Villa',
                description='Stunning beachfront villa with private pool.',
                location='Clifton, Cape Town',
                price_per_night=1500,
                bedrooms=4, bathrooms=3, max_guests=8,
                amenities='Pool,WiFi,Pool Access,Kitchen,Braai',
                image_url='https://images.unsplash.com/photo-1499793983690-e29da59ef1c2?w=800'
            ),
            Property(
                title='Drakensberg Mountain Cabin',
                description='Cosy timber cabin with fireplace and mountain views.',
                location='Drakensberg, KwaZulu-Natal',
                price_per_night=980,
                bedrooms=2, bathrooms=1, max_guests=4,
                amenities='Fireplace,WiFi,Kitchen,Hiking,Braai',
                image_url='https://images.unsplash.com/photo-1449158743715-0a90ebb6d2d8?w=800'
            ),
            Property(
                title='Kruger Safari Lodge',
                description='Exclusive safari lodge with Big 5 game drives.',
                location='Greater Kruger, Limpopo',
                price_per_night=500,
                bedrooms=1, bathrooms=1, max_guests=2,
                amenities='Game Drives,All Meals,Pool,Spa,WiFi',
                image_url='https://images.unsplash.com/photo-1516426122078-c23e76319801?w=800'
            ),
            Property(
                title='Stellenbosch Wine Estate',
                description='Cape Dutch cottage surrounded by vineyards.',
                location='Stellenbosch, Western Cape',
                price_per_night=1450,
                bedrooms=3, bathrooms=2, max_guests=6,
                amenities='Wine Tasting,Pool,WiFi,Kitchen,Cycling',
                image_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800'
            ),
        ]
        for p in sample:
            db.session.add(p)
        db.session.commit()

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)