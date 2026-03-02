from flask import Flask, render_template, request, redirect, url_for, flash, session, g, jsonify, send_from_directory
from flask_session import Session
from models import db, User, Restaurant, Review, CuisineImage
from werkzeug.security import check_password_hash
from functools import wraps
import os
from datetime import timedelta, datetime
from sentiment_analyzer import analyze_sentiment
from recommender import init_recommender
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
from sqlalchemy import func
from werkzeug.utils import secure_filename

# Initialize Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant_recommender.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key')

# Configure server-side sessions
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['SESSION_FILE_DIR'] = os.path.join(app.root_path, 'flask_session')
Session(app)

# Initialize SQLAlchemy with the app
db.init_app(app)

# Create all database tables
with app.app_context():
    db.create_all()
    
    # Create session directory if it doesn't exist
    if not os.path.exists(app.config['SESSION_FILE_DIR']):
        os.makedirs(app.config['SESSION_FILE_DIR'])

# Initialize recommender system
recommender = None

# Custom Jinja2 filters
@app.template_filter('has_attr')
def has_attr_filter(obj, attr_name):
    """Check if an object has a specific attribute"""
    return hasattr(obj, attr_name)

# Initialize recommender on startup
def initialize_recommender():
    global recommender
    with app.app_context():
        recommender = init_recommender(db)

# Call initialize_recommender when the app starts
with app.app_context():
    initialize_recommender()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page', 'danger')
            return redirect(url_for('login', next=request.url))
        
        # Check if user exists in database
        user_id = session.get('user_id')
        user = User.query.get(user_id)
        if not user:
            # Clear invalid session
            session.clear()
            flash('User not found. Please log in again.', 'danger')
            return redirect(url_for('login', next=request.url))
            
        return f(*args, **kwargs)
    return decorated_function

# Sentiment analysis function to generate rating from review text
def analyze_review_sentiment(text, method='textblob'):
    """
    Analyze the sentiment of the review text and return a rating from 1-5.
    This is a wrapper around the sentiment_analyzer module.
    """
    return analyze_sentiment(text, method=method)

# Geocoding function
def geocode_address(address):
    """Convert address to latitude and longitude"""
    try:
        geolocator = Nominatim(user_agent="restaurant_recommender")
        location = geolocator.geocode(address, timeout=10)
        if location:
            return location.latitude, location.longitude
        return None, None
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"Error geocoding {address}: {e}")
        return None, None

# Reverse geocoding function
def reverse_geocode(lat, lon):
    """Convert latitude and longitude to address"""
    try:
        geolocator = Nominatim(user_agent="restaurant_recommender")
        location = geolocator.reverse((lat, lon), timeout=10)
        if location:
            return location.address
        return None
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"Error reverse geocoding ({lat}, {lon}): {e}")
        return None

# Configure upload folder
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

# Ensure upload directories exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    # Get a few random restaurants to display on the homepage
    restaurants = Restaurant.query.order_by(db.func.random()).limit(3).all()
    return render_template('index.html', restaurants=restaurants)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Form validation
        error = None
        if not username:
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'
        elif password != confirm_password:
            error = 'Passwords do not match.'
        
        # Check if username already exists
        if error is None:
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                error = f'Username {username} is already taken.'
        
        # Create new user if no errors
        if error is None:
            new_user = User(username=username)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        
        flash(error, 'danger')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Form validation
        error = None
        if not username:
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'
        
        # Authenticate user
        if error is None:
            user = User.query.filter_by(username=username).first()
            if user is None:
                error = 'Invalid username.'
            elif not user.check_password(password):
                error = 'Invalid password.'
        
        # Log in user if no errors
        if error is None:
            # Clear the session and add user_id
            session.clear()
            session['user_id'] = user.id
            session['username'] = user.username
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        
        flash(error, 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    # Clear the session
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get the current user
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    
    # Get user's reviews
    user_reviews = Review.query.filter_by(user_id=user_id).all()
    
    # Get personalized recommendations
    recommended_restaurants = []
    if recommender:
        recommended_restaurants = recommender.get_user_based_recommendations(user_id, top_n=3)
    
    return render_template('dashboard.html', 
                          user=user, 
                          reviews=user_reviews,
                          recommended_restaurants=recommended_restaurants)

@app.route('/profile')
@login_required
def profile():
    # Get the current user
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    
    return render_template('profile.html', user=user)

@app.route('/preferences', methods=['GET', 'POST'])
@login_required
def preferences():
    """Update user preferences for recommendations"""
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    
    if request.method == 'POST':
        # Get form data
        preferred_price_min = request.form.get('preferred_price_min', type=int)
        preferred_price_max = request.form.get('preferred_price_max', type=int)
        preferred_cuisines = request.form.get('preferred_cuisines', '')
        preferred_location = request.form.get('preferred_location', '')
        preferred_radius = request.form.get('preferred_radius', type=float)
        
        # Validate data
        if preferred_price_min and preferred_price_max and preferred_price_min > preferred_price_max:
            flash('Minimum price cannot be greater than maximum price', 'danger')
            return redirect(url_for('preferences'))
        
        # Update user preferences
        if preferred_price_min:
            user.preferred_price_min = preferred_price_min
        if preferred_price_max:
            user.preferred_price_max = preferred_price_max
        if preferred_cuisines:
            user.preferred_cuisines = preferred_cuisines
        if preferred_location:
            # Check if the location already contains coordinates
            if ',' in preferred_location and preferred_location.count(',') >= 2:
                # Format is already "lat,lon,address"
                user.preferred_location = preferred_location
            else:
                # Try to geocode the location
                lat, lon = geocode_address(preferred_location)
                if lat and lon:
                    user.preferred_location = f"{lat},{lon},{preferred_location}"
                else:
                    user.preferred_location = preferred_location
                    flash('Could not geocode your location. Some location-based features may not work properly.', 'warning')
        if preferred_radius:
            user.preferred_radius = preferred_radius
        
        db.session.commit()
        flash('Preferences updated successfully', 'success')
        return redirect(url_for('dashboard'))
    
    # Get all available cuisines for the form
    cuisines = db.session.query(Restaurant.cuisine).distinct().all()
    cuisines = [c[0] for c in cuisines]
    
    return render_template('preferences.html', user=user, cuisines=cuisines)

# Restaurant routes
@app.route('/restaurants')
def restaurants_list():
    """Display a list of all restaurants"""
    # Get query parameters for filtering
    cuisine = request.args.get('cuisine')
    price = request.args.get('price')
    
    # Base query
    query = Restaurant.query
    
    # Apply filters if provided
    if cuisine:
        query = query.filter(Restaurant.cuisine == cuisine)
    if price:
        query = query.filter(Restaurant.price == int(price))
    
    # Get all restaurants with filters applied
    restaurants = query.order_by(Restaurant.name).all()
    
    # Get unique cuisines for filter dropdown
    cuisines = db.session.query(Restaurant.cuisine).distinct().all()
    cuisines = [c[0] for c in cuisines]
    
    return render_template('restaurants/list.html', 
                          restaurants=restaurants, 
                          cuisines=cuisines,
                          selected_cuisine=cuisine,
                          selected_price=price)

@app.route('/restaurants/<int:restaurant_id>')
def restaurant_profile(restaurant_id):
    """Show restaurant profile"""
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    reviews = Review.query.filter_by(restaurant_id=restaurant_id).order_by(Review.created_at.desc()).all()
    
    # Get cuisine images for the restaurant
    cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant_id).all()
    
    # Calculate average rating
    avg_rating = 0
    if reviews:
        avg_rating = sum([review.rating for review in reviews]) / len(reviews)
    
    # Get similar restaurants
    similar_restaurants = []
    if recommender:
        similar_ids = recommender.find_similar_restaurants(restaurant_id, top_n=3)
        for rid in similar_ids:
            similar = Restaurant.query.get(rid)
            if similar:
                similar_restaurants.append(similar)
    
    return render_template('restaurants/profile.html', 
                           restaurant=restaurant, 
                           reviews=reviews, 
                           avg_rating=avg_rating,
                           cuisine_images=cuisine_images,
                           similar_restaurants=similar_restaurants)

@app.route('/restaurants/<int:restaurant_id>/review', methods=['GET', 'POST'])
@login_required
def add_review(restaurant_id):
    """Add a review for a restaurant"""
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    
    if request.method == 'POST':
        review_text = request.form.get('review_text')
        
        if not review_text:
            flash('Review text is required', 'danger')
            return redirect(url_for('add_review', restaurant_id=restaurant_id))
        
        # Generate rating from sentiment analysis
        rating = analyze_review_sentiment(review_text)
        
        # Check if user already reviewed this restaurant
        existing_review = Review.query.filter_by(
            user_id=session['user_id'], 
            restaurant_id=restaurant_id
        ).first()
        
        if existing_review:
            # Update existing review
            existing_review.text = review_text
            existing_review.rating = rating
            existing_review.created_at = datetime.utcnow()
            flash('Your review has been updated! Our system analyzed your review and assigned a rating of ' + str(rating) + ' stars.', 'success')
        else:
            # Create new review
            new_review = Review(
                user_id=session['user_id'],
                restaurant_id=restaurant_id,
                text=review_text,
                rating=rating
            )
            db.session.add(new_review)
            flash('Your review has been added! Our system analyzed your review and assigned a rating of ' + str(rating) + ' stars.', 'success')
        
        db.session.commit()
        
        # Retrain the recommender system with the new review
        if recommender:
            recommender.train()
            
        return redirect(url_for('restaurant_profile', restaurant_id=restaurant_id))
    
    # Check if user already has a review for this restaurant
    existing_review = Review.query.filter_by(
        user_id=session['user_id'], 
        restaurant_id=restaurant_id
    ).first()
    
    return render_template('restaurants/review_form.html', 
                          restaurant=restaurant,
                          existing_review=existing_review)

@app.route('/restaurants/<int:restaurant_id>/review/<int:review_id>/delete', methods=['POST'])
@login_required
def delete_review(restaurant_id, review_id):
    """Delete a review"""
    review = Review.query.get_or_404(review_id)
    
    # Check if the review belongs to the current user
    if review.user_id != session['user_id']:
        flash('You can only delete your own reviews', 'danger')
        return redirect(url_for('restaurant_profile', restaurant_id=restaurant_id))
    
    db.session.delete(review)
    db.session.commit()
    
    # Retrain the recommender system after deleting the review
    if recommender:
        recommender.train()
    
    flash('Your review has been deleted', 'success')
    return redirect(url_for('restaurant_profile', restaurant_id=restaurant_id))

# Recommendation routes
@app.route('/recommendations')
@login_required
def recommendations():
    """Show restaurant recommendations based on user preferences"""
    # Get current user and their reviews
    user = User.query.get(session['user_id'])
    user_reviews = Review.query.filter_by(user_id=user.id).all()
    
    # Get all restaurants
    restaurants = Restaurant.query.all()
    
    # Get top-rated restaurants (average rating >= 4.0)
    top_rated = []
    for restaurant in restaurants:
        reviews = Review.query.filter_by(restaurant_id=restaurant.id).all()
        if reviews:
            avg_rating = sum([review.rating for review in reviews]) / len(reviews)
            if avg_rating >= 4.0:
                restaurant.avg_rating = avg_rating
                top_rated.append(restaurant)
    
    # Sort top-rated restaurants by average rating (highest first)
    top_rated.sort(key=lambda x: x.avg_rating, reverse=True)
    
    # Get cuisine images for each restaurant
    for restaurant in restaurants:
        restaurant.cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
    
    for restaurant in top_rated:
        restaurant.cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
    
    return render_template('recommendations.html', 
                           restaurants=restaurants, 
                           top_rated=top_rated, 
                           user=user)

@app.route('/recommendations/location', methods=['GET', 'POST'])
def location_recommendations():
    """Show restaurant recommendations based on location"""
    # Get all cuisines for the form
    cuisines = db.session.query(Restaurant.cuisine).distinct().all()
    cuisines = [c[0] for c in cuisines]
    
    # Default values for GET request
    min_price = 1
    max_price = 5
    
    # If user is logged in, use their preferences
    if 'user_id' in session:
        user_id = session.get('user_id')
        user = User.query.get(user_id) if user_id else None
        if user:
            min_price = user.preferred_price_min if hasattr(user, 'preferred_price_min') and user.preferred_price_min is not None else 1
            max_price = user.preferred_price_max if hasattr(user, 'preferred_price_max') and user.preferred_price_max is not None else 5
    
    if request.method == 'POST':
        # Get form data
        location = request.form.get('location')
        radius = request.form.get('radius', type=float, default=10.0)
        min_price = request.form.get('min_price', type=int, default=1)
        max_price = request.form.get('max_price', type=int, default=5)
        cuisine = request.form.get('cuisine')
        
        # Validate price range
        min_price = max(1, min(5, min_price))
        max_price = max(1, min(5, max_price))
        
        if min_price > max_price:
            min_price, max_price = max_price, min_price
        
        # Get coordinates from form or geocode the location
        lat = request.form.get('latitude', type=float)
        lon = request.form.get('longitude', type=float)
        
        if not lat or not lon:
            lat, lon = geocode_address(location)
        
        if not lat or not lon:
            flash('Could not find the specified location. Please try again.', 'danger')
            return redirect(url_for('location_recommendations'))
        
        # Get recommendations
        restaurants = []
        if recommender:
            restaurants = recommender.get_location_based_recommendations(
                lat, lon, radius_km=radius, min_price=min_price, 
                max_price=max_price, cuisine=cuisine, top_n=10
            )
        
        return render_template('location_recommendations.html',
                              restaurants=restaurants,
                              cuisines=cuisines,
                              location=location,
                              lat=lat,
                              lon=lon,
                              radius=radius,
                              min_price=min_price,
                              max_price=max_price,
                              selected_cuisine=cuisine)
    
    return render_template('location_recommendations.html',
                          restaurants=[],
                          cuisines=cuisines,
                          min_price=min_price,
                          max_price=max_price)

@app.route('/recommendations/price', methods=['GET'])
@login_required
def price_recommendations():
    """Show restaurant recommendations filtered by price range"""
    user_id = session.get('user_id')
    
    # Initialize default values
    min_price = 1
    max_price = 5
    
    # Get query parameters for filtering
    min_price_param = request.args.get('min_price', type=int)
    max_price_param = request.args.get('max_price', type=int)
    
    # Get user object safely
    user = User.query.get(user_id) if user_id else None
    
    # Check if user exists before accessing attributes
    if user is not None:
        # Use user preferences if no specific price range is provided
        if min_price_param is None:
            min_price = user.preferred_price_min if hasattr(user, 'preferred_price_min') and user.preferred_price_min is not None else 1
        else:
            min_price = min_price_param
            
        if max_price_param is None:
            max_price = user.preferred_price_max if hasattr(user, 'preferred_price_max') and user.preferred_price_max is not None else 5
        else:
            max_price = max_price_param
    else:
        # Use query parameters or defaults if user doesn't exist
        min_price = min_price_param if min_price_param is not None else 1
        max_price = max_price_param if max_price_param is not None else 5
    
    # Validate price range
    min_price = max(1, min(5, min_price))
    max_price = max(1, min(5, max_price))
    
    if min_price > max_price:
        min_price, max_price = max_price, min_price
    
    # Get all restaurants in the specified price range
    price_filtered_restaurants = Restaurant.query.filter(
        Restaurant.price >= min_price,
        Restaurant.price <= max_price
    ).all()
    
    # Sort restaurants based on user preferences if user exists
    recommended_restaurants = price_filtered_restaurants
    if recommender and user is not None and price_filtered_restaurants:
        # Get user-based recommendations
        user_recommendations = recommender.get_user_based_recommendations(user_id, top_n=100)
        
        # Create a dictionary of restaurant IDs from user recommendations for quick lookup
        user_recommendation_ids = {r.id: i for i, r in enumerate(user_recommendations)}
        
        # Sort price-filtered restaurants based on user preferences
        recommended_restaurants = sorted(
            price_filtered_restaurants,
            key=lambda r: user_recommendation_ids.get(r.id, float('inf'))
        )
    
    return render_template('price_recommendations.html', 
                          user=user,
                          restaurants=recommended_restaurants,
                          min_price=min_price,
                          max_price=max_price)

# API routes for recommendations
@app.route('/api/recommendations', methods=['GET'])
def api_recommendations():
    """API endpoint for getting recommendations"""
    # Get query parameters
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius = request.args.get('radius', type=float, default=10.0)
    min_price = request.args.get('min_price', type=int, default=1)
    max_price = request.args.get('max_price', type=int, default=5)
    cuisine = request.args.get('cuisine')
    limit = request.args.get('limit', type=int, default=10)
    
    # Validate parameters
    if not lat or not lon:
        return jsonify({'error': 'Latitude and longitude are required'}), 400
    
    # Get recommendations
    restaurants = []
    if recommender:
        restaurants = recommender.get_location_based_recommendations(
            lat, lon, radius_km=radius, min_price=min_price, 
            max_price=max_price, cuisine=cuisine, top_n=limit
        )
    
    # Format response
    result = []
    for restaurant in restaurants:
        result.append({
            'id': restaurant.id,
            'name': restaurant.name,
            'cuisine': restaurant.cuisine,
            'price': restaurant.price,
            'location': restaurant.location,
            'latitude': restaurant.latitude,
            'longitude': restaurant.longitude,
            'distance': getattr(restaurant, 'distance', None)
        })
    
    return jsonify(result)

# API endpoints for geocoding
@app.route('/api/geocode')
def api_geocode():
    """API endpoint for geocoding an address"""
    address = request.args.get('address')
    
    if not address:
        return jsonify({'error': 'Address is required'}), 400
    
    lat, lon = geocode_address(address)
    
    if not lat or not lon:
        return jsonify({'error': 'Could not geocode the address'}), 404
    
    return jsonify({
        'latitude': lat,
        'longitude': lon,
        'address': address
    })

@app.route('/api/reverse_geocode')
def api_reverse_geocode():
    """API endpoint for reverse geocoding coordinates"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if not lat or not lon:
        return jsonify({'error': 'Latitude and longitude are required'}), 400
    
    address = reverse_geocode(lat, lon)
    
    if not address:
        return jsonify({'error': 'Could not reverse geocode the coordinates'}), 404
    
    return jsonify({
        'latitude': lat,
        'longitude': lon,
        'address': address
    })

# API endpoint for price-filtered recommendations
@app.route('/api/price_recommendations', methods=['GET'])
@login_required
def api_price_recommendations():
    """API endpoint for getting recommendations filtered by price"""
    user_id = session.get('user_id')
    
    # Get user object safely
    user = User.query.get(user_id) if user_id else None
    
    # Default values
    default_min = 1
    default_max = 5
    
    if user is not None and hasattr(user, 'preferred_price_min') and user.preferred_price_min is not None:
        default_min = user.preferred_price_min
    
    if user is not None and hasattr(user, 'preferred_price_max') and user.preferred_price_max is not None:
        default_max = user.preferred_price_max
    
    min_price = request.args.get('min_price', type=int, default=default_min)
    max_price = request.args.get('max_price', type=int, default=default_max)
    limit = request.args.get('limit', type=int, default=10)
    
    # Get recommendations
    restaurants = []
    if recommender:
        if user is not None:
            # Get user-based recommendations
            restaurants = recommender.get_user_based_recommendations(user_id, top_n=limit*2)
        else:
            # Get popular restaurants if user is None
            restaurants = recommender.get_popular_restaurants(top_n=limit*2)
        
        # Apply price filtering
        restaurants = recommender.filter_by_price(restaurants, min_price, max_price)
        
        # Limit results
        restaurants = restaurants[:limit]
    
    # Format response
    result = []
    for restaurant in restaurants:
        result.append({
            'id': restaurant.id,
            'name': restaurant.name,
            'cuisine': restaurant.cuisine,
            'price': restaurant.price,
            'location': restaurant.location,
            'latitude': restaurant.latitude,
            'longitude': restaurant.longitude,
            'distance': getattr(restaurant, 'distance', None)
        })
    
    return jsonify(result)

# Load user from session before each request
@app.before_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(user_id)
        # If user_id is in session but user doesn't exist in database
        if g.user is None and request.endpoint not in ['login', 'register', 'static']:
            # Clear invalid session
            session.clear()
            flash('User not found. Please log in again.', 'danger')
            return redirect(url_for('login'))

# Route to serve cuisine images from their original location
@app.route('/cuisine_images/<restaurant_name>/<filename>')
def cuisine_images(restaurant_name, filename):
    try:
        # First try the standard path (without "Cuisines" suffix)
        restaurant_dir = os.path.join('static', 'cuisine_images', restaurant_name)
        if os.path.exists(os.path.join(restaurant_dir, filename)):
            return send_from_directory(restaurant_dir, filename)
        
        # If not found, try with "Cuisines" suffix
        restaurant_dir_with_suffix = os.path.join('static', 'cuisine_images', restaurant_name + " Cuisines")
        if os.path.exists(os.path.join(restaurant_dir_with_suffix, filename)):
            return send_from_directory(restaurant_dir_with_suffix, filename)
        
        # Special case for Aung Mingalar Shan Noodles Restaurant
        if "Aung Mingalar" in restaurant_name:
            # Try with "Noodle" (singular) instead of "Noodles" (plural)
            if "Noodles" in restaurant_name:
                alt_name = restaurant_name.replace("Noodles", "Noodle")
                alt_dir = os.path.join('static', 'cuisine_images', alt_name)
                if os.path.exists(os.path.join(alt_dir, filename)):
                    return send_from_directory(alt_dir, filename)
                
                # Try with "Cuisines" suffix
                alt_dir_with_suffix = os.path.join('static', 'cuisine_images', alt_name + " Cuisines")
                if os.path.exists(os.path.join(alt_dir_with_suffix, filename)):
                    return send_from_directory(alt_dir_with_suffix, filename)
            
            # Try with "Noodles" (plural) instead of "Noodle" (singular)
            elif "Noodle" in restaurant_name:
                alt_name = restaurant_name.replace("Noodle", "Noodles")
                alt_dir = os.path.join('static', 'cuisine_images', alt_name)
                if os.path.exists(os.path.join(alt_dir, filename)):
                    return send_from_directory(alt_dir, filename)
                
                # Try with "Cuisines" suffix
                alt_dir_with_suffix = os.path.join('static', 'cuisine_images', alt_name + " Cuisines")
                if os.path.exists(os.path.join(alt_dir_with_suffix, filename)):
                    return send_from_directory(alt_dir_with_suffix, filename)
        
        # If still not found, try the original path from "Restaurants Cuisines Images" folder
        restaurant_folder = f"{restaurant_name} Cuisines"
        return send_from_directory(os.path.join('Restaurants Cuisines Images', restaurant_folder), filename)
    except Exception as e:
        app.logger.error(f"Error serving cuisine image: {e}")
        # Return a default image if the requested image doesn't exist
        return redirect(url_for('static', filename='restaurant_images/default.jpg'))

# Route for food image recognition
@app.route('/food-recognition', methods=['GET', 'POST'])
@login_required
def food_recognition():
    """Upload food image and get restaurant recommendations based on cuisine images"""
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'food_image' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        
        file = request.files['food_image']
        
        # If user does not select file, browser also
        # submit an empty part without filename
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Create user-specific folder
            user_folder = os.path.join(app.config['UPLOAD_FOLDER'], f'user_{session["user_id"]}')
            if not os.path.exists(user_folder):
                os.makedirs(user_folder)
            
            filepath = os.path.join(user_folder, filename)
            file.save(filepath)
            
            # TODO: Implement actual food recognition AI here
            # For now, we'll just do a simple mock recognition based on dish tags
            
            # Get all restaurants with their cuisine images
            restaurants = Restaurant.query.all()
            matching_restaurants = []
            
            for restaurant in restaurants:
                # Get cuisine images for the restaurant
                restaurant.cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
                
                # Check if restaurant has dish tags for matching
                if restaurant.dish_tags and any(tag.lower() in filename.lower() for tag in restaurant.dish_tags.split(',')):
                    matching_restaurants.append(restaurant)
            
            # If no matches found, return all restaurants with cuisine images
            if not matching_restaurants:
                matching_restaurants = [r for r in restaurants if r.cuisine_images][:5]  # Limit to 5 restaurants
            
            return render_template('food_recognition_results.html', 
                                  restaurants=matching_restaurants, 
                                  image_path=os.path.join('uploads', f'user_{session["user_id"]}', filename))
    
    return render_template('food_recognition.html')

if __name__ == '__main__':
    app.run(debug=True) 