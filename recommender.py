import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from geopy.distance import geodesic
from models import Restaurant, Review, User
from sqlalchemy import func
import re
from collections import defaultdict
import random

class RestaurantRecommender:
    def __init__(self, db):
        self.db = db
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            min_df=2,  # Minimum document frequency
            max_features=5000,  # Maximum number of features
            ngram_range=(1, 2)  # Use both unigrams and bigrams
        )
        self.tfidf_matrix = None
        self.restaurant_indices = {}
        self.restaurant_data = []
        self.is_trained = False
    
    def preprocess_text(self, text):
        """Clean and preprocess review text"""
        if not text:
            return ""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters and digits
        text = re.sub(r'[^\w\s]', '', text)
        text = re.sub(r'\d+', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def train(self):
        """Train the recommender system using TF-IDF on restaurant reviews"""
        # Get all restaurants
        restaurants = Restaurant.query.all()
        self.restaurant_data = restaurants
        
        # Create a mapping of restaurant IDs to indices
        self.restaurant_indices = {restaurant.id: idx for idx, restaurant in enumerate(restaurants)}
        
        # Prepare corpus for TF-IDF
        corpus = []
        for restaurant in restaurants:
            # Combine all reviews for this restaurant
            reviews = Review.query.filter_by(restaurant_id=restaurant.id).all()
            combined_reviews = " ".join([self.preprocess_text(review.text) for review in reviews])
            
            # Add restaurant profile to the corpus
            restaurant_text = f"{restaurant.name} {restaurant.cuisine} {self.preprocess_text(restaurant.profile)} {combined_reviews}"
            corpus.append(restaurant_text)
        
        # If we have restaurants, compute TF-IDF matrix
        if corpus:
            self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
            self.is_trained = True
            print(f"Trained recommender on {len(corpus)} restaurants")
        else:
            print("No restaurants found for training")
    
    def find_similar_restaurants(self, restaurant_id, top_n=5):
        """Find restaurants similar to the given restaurant based on TF-IDF and cosine similarity"""
        if not self.is_trained:
            self.train()
        
        # Get the index of the restaurant
        if restaurant_id not in self.restaurant_indices:
            return []
        
        idx = self.restaurant_indices[restaurant_id]
        
        # Compute cosine similarity
        cosine_similarities = cosine_similarity(self.tfidf_matrix[idx], self.tfidf_matrix).flatten()
        
        # Get top similar restaurants (excluding the input restaurant)
        similar_indices = cosine_similarities.argsort()[::-1][1:top_n+1]
        
        # Map indices back to restaurant IDs
        similar_restaurants = []
        for i in similar_indices:
            for rid, index in self.restaurant_indices.items():
                if index == i:
                    similar_restaurants.append(rid)
                    break
        
        return similar_restaurants
    
    def filter_by_location(self, user_lat, user_lon, restaurants, radius_km=10):
        """Filter restaurants by distance from user location"""
        if not user_lat or not user_lon:
            return restaurants
        
        user_location = (user_lat, user_lon)
        filtered_restaurants = []
        
        for restaurant in restaurants:
            if restaurant.latitude and restaurant.longitude:
                restaurant_location = (restaurant.latitude, restaurant.longitude)
                distance = geodesic(user_location, restaurant_location).kilometers
                
                if distance <= radius_km:
                    # Add distance information to the restaurant object
                    restaurant.distance = distance
                    filtered_restaurants.append(restaurant)
        
        # Sort by distance
        filtered_restaurants.sort(key=lambda x: x.distance)
        return filtered_restaurants
    
    def filter_by_price(self, restaurants, min_price=1, max_price=5):
        """
        Filter restaurants by price range
        
        Args:
            restaurants: List of restaurant objects to filter
            min_price: Minimum price level (1-5)
            max_price: Maximum price level (1-5)
            
        Returns:
            List of restaurants within the specified price range
        """
        # Handle None values
        min_price = 1 if min_price is None else min_price
        max_price = 5 if max_price is None else max_price
        
        # Ensure values are within valid range
        min_price = max(1, min(5, min_price))
        max_price = max(1, min(5, max_price))
        
        # Ensure min_price <= max_price
        if min_price > max_price:
            min_price, max_price = max_price, min_price
        
        # Filter restaurants by price range
        return [r for r in restaurants if r.price is not None and min_price <= r.price <= max_price]
    
    def filter_by_cuisine(self, restaurants, cuisines):
        """Filter restaurants by cuisine types"""
        if not cuisines:
            return restaurants
        
        cuisine_list = [c.strip() for c in cuisines.split(',')]
        return [r for r in restaurants if r.cuisine in cuisine_list]
    
    def get_user_based_recommendations(self, user_id, top_n=10):
        """Get recommendations based on user's review history and preferences"""
        # Check if user_id is valid
        if not user_id:
            return self.get_popular_restaurants(top_n)
            
        # Get user object safely
        user = User.query.get(user_id)
        if not user:
            return self.get_popular_restaurants(top_n)
        
        # Get user's reviews
        user_reviews = Review.query.filter_by(user_id=user_id).all()
        
        # If user has no reviews, return random restaurants within their preferences
        if not user_reviews:
            restaurants = Restaurant.query.all()
            # Apply user preferences if they exist
            if hasattr(user, 'preferred_location') and user.preferred_location and hasattr(user, 'preferred_radius') and user.preferred_radius:
                try:
                    lat, lon = map(float, user.preferred_location.split(',')[:2])
                    restaurants = self.filter_by_location(
                        lat, lon, restaurants, user.preferred_radius
                    )
                except (ValueError, AttributeError, IndexError):
                    pass
            
            # Filter by price if preferences exist
            if hasattr(user, 'preferred_price_min') and hasattr(user, 'preferred_price_max'):
                if user.preferred_price_min is not None and user.preferred_price_max is not None:
                    restaurants = self.filter_by_price(
                        restaurants, user.preferred_price_min, user.preferred_price_max
                    )
            
            # Filter by cuisine if preferences exist
            if hasattr(user, 'preferred_cuisines') and user.preferred_cuisines:
                restaurants = self.filter_by_cuisine(
                    restaurants, user.preferred_cuisines
                )
            
            # Return random selection
            if not restaurants:
                restaurants = Restaurant.query.all()  # Fallback to all restaurants if filters return empty list
            
            return random.sample(restaurants, min(top_n, len(restaurants)))
        
        # Get user's reviewed restaurants
        reviewed_restaurant_ids = [review.restaurant_id for review in user_reviews]
        
        # Find similar restaurants for each reviewed restaurant
        similar_restaurant_scores = defaultdict(float)
        
        for restaurant_id in reviewed_restaurant_ids:
            # Get the user's rating for this restaurant
            review = next((r for r in user_reviews if r.restaurant_id == restaurant_id), None)
            if not review:
                continue
            
            # Weight by the user's rating (higher rating = more influence)
            weight = review.rating / 5.0
            
            # Get similar restaurants
            similar_ids = self.find_similar_restaurants(restaurant_id, top_n=20)
            
            # Add scores to the dictionary, weighted by user rating
            for idx, similar_id in enumerate(similar_ids):
                # Skip restaurants the user has already reviewed
                if similar_id in reviewed_restaurant_ids:
                    continue
                
                # Score is inversely proportional to position in the list
                score = (20 - idx) / 20.0 * weight
                similar_restaurant_scores[similar_id] += score
        
        # Sort restaurants by score
        recommended_ids = sorted(similar_restaurant_scores.keys(), 
                                key=lambda x: similar_restaurant_scores[x], 
                                reverse=True)[:top_n]
        
        # Get restaurant objects
        recommended_restaurants = []
        for rid in recommended_ids:
            restaurant = Restaurant.query.get(rid)
            if restaurant:
                recommended_restaurants.append(restaurant)
        
        # Apply user preferences
        if user.preferred_location and user.preferred_radius:
            # Get coordinates from preferred location (this would require geocoding in a real app)
            # For simplicity, we'll assume preferred_location is already lat,lon
            try:
                lat, lon = map(float, user.preferred_location.split(','))
                recommended_restaurants = self.filter_by_location(
                    lat, lon, recommended_restaurants, user.preferred_radius
                )
            except (ValueError, AttributeError):
                pass
        
        # Filter by price
        recommended_restaurants = self.filter_by_price(
            recommended_restaurants, user.preferred_price_min, user.preferred_price_max
        )
        
        # Filter by cuisine if specified
        if user.preferred_cuisines:
            recommended_restaurants = self.filter_by_cuisine(
                recommended_restaurants, user.preferred_cuisines
            )
        
        return recommended_restaurants
    
    def get_location_based_recommendations(self, latitude, longitude, radius_km=10, 
                                          min_price=1, max_price=5, cuisine=None, top_n=10):
        """Get recommendations based on location, price range, and cuisine"""
        if not self.is_trained:
            self.train()
        
        # Get all restaurants
        restaurants = Restaurant.query.all()
        
        # Filter by location
        restaurants = self.filter_by_location(latitude, longitude, restaurants, radius_km)
        
        # Filter by price
        restaurants = self.filter_by_price(restaurants, min_price, max_price)
        
        # Filter by cuisine if specified
        if cuisine:
            restaurants = self.filter_by_cuisine(restaurants, cuisine)
        
        # Sort by rating
        restaurants_with_ratings = []
        for restaurant in restaurants:
            avg_rating = self.db.session.query(func.avg(Review.rating)).filter_by(restaurant_id=restaurant.id).scalar() or 0
            restaurants_with_ratings.append((restaurant, avg_rating))
        
        # Sort by rating (descending) and limit to top_n
        restaurants_with_ratings.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in restaurants_with_ratings[:top_n]]
    
    def get_popular_restaurants(self, top_n=10):
        """Get popular restaurants based on number of reviews and average rating"""
        # Query to get restaurants with their average rating and review count
        result = self.db.session.query(
            Restaurant,
            func.avg(Review.rating).label('avg_rating'),
            func.count(Review.id).label('review_count')
        ).join(Review, Restaurant.id == Review.restaurant_id) \
         .group_by(Restaurant.id) \
         .order_by(func.avg(Review.rating).desc(), func.count(Review.id).desc()) \
         .limit(top_n) \
         .all()
        
        return [r[0] for r in result]

# Initialize the recommender
recommender = None

def init_recommender(db):
    global recommender
    recommender = RestaurantRecommender(db)
    recommender.train()
    return recommender 