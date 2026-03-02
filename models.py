from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# Define User model
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # User preferences
    preferred_price_min = db.Column(db.Integer, default=1)
    preferred_price_max = db.Column(db.Integer, default=5)
    preferred_cuisines = db.Column(db.String(200), default='')
    preferred_location = db.Column(db.String(200), default='')
    preferred_radius = db.Column(db.Float, default=10.0)  # in kilometers
    
    # Relationship with Review
    reviews = db.relationship('Review', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

# Define Restaurant model
class Restaurant(db.Model):
    __tablename__ = 'restaurants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    cuisine = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Integer, nullable=False)  # 1-5 scale
    location = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    profile = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(200), nullable=True)  # Store the restaurant image URL/path
    dish_tags = db.Column(db.Text, nullable=True)  # Store dish tags for image recognition
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with Review
    reviews = db.relationship('Review', backref='restaurant', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Restaurant {self.name}>'

# Define Review model
class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # Integer rating
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Review {self.id} by User {self.user_id} for Restaurant {self.restaurant_id}>'

# Define CuisineImage model
class CuisineImage(db.Model):
    __tablename__ = 'cuisine_images'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    image_url = db.Column(db.String(200), nullable=False)
    image_type = db.Column(db.String(50), default='cuisine')  # 'cuisine', 'dish', 'interior', etc.
    description = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with Restaurant
    restaurant = db.relationship('Restaurant', backref=db.backref('cuisine_images', lazy=True, cascade='all, delete-orphan'))
    
    def __repr__(self):
        return f'<CuisineImage {self.id} for {self.restaurant_id}>' 