import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import User, Restaurant, Review

# This script demonstrates how to use the models

def create_sample_data():
    """Create sample data for demonstration purposes"""
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create users
        user1 = User(username="john_doe")
        user1.set_password("password123")
        
        user2 = User(username="jane_smith")
        user2.set_password("securepass")
        
        # Create restaurants
        restaurant1 = Restaurant(
            name="Pasta Paradise",
            cuisine="Italian",
            price=3,  # Medium price
            location="123 Main St, Anytown",
            profile="Authentic Italian cuisine with homemade pasta."
        )
        
        restaurant2 = Restaurant(
            name="Sushi Sensation",
            cuisine="Japanese",
            price=4,  # Medium-high price
            location="456 Oak Ave, Anytown",
            profile="Fresh sushi and sashimi prepared by master chefs."
        )
        
        restaurant3 = Restaurant(
            name="Burger Barn",
            cuisine="American",
            price=2,  # Low-medium price
            location="789 Elm St, Anytown",
            profile="Classic American burgers and fries."
        )
        
        # Add to session
        db.session.add_all([user1, user2, restaurant1, restaurant2, restaurant3])
        db.session.commit()
        
        # Create reviews
        review1 = Review(
            user_id=user1.id,
            restaurant_id=restaurant1.id,
            text="The pasta was amazing! Authentic flavors and great service.",
            rating=5
        )
        
        review2 = Review(
            user_id=user1.id,
            restaurant_id=restaurant2.id,
            text="Good sushi, but a bit pricey for the portion size.",
            rating=4
        )
        
        review3 = Review(
            user_id=user2.id,
            restaurant_id=restaurant1.id,
            text="Decent pasta, but I've had better. Service was excellent though.",
            rating=3
        )
        
        review4 = Review(
            user_id=user2.id,
            restaurant_id=restaurant3.id,
            text="Best burgers in town! Great value for money.",
            rating=5
        )
        
        # Add to session
        db.session.add_all([review1, review2, review3, review4])
        db.session.commit()
        
        print("Sample data created successfully!")

def query_examples():
    """Demonstrate some query examples"""
    with app.app_context():
        # Get all restaurants
        print("\n--- All Restaurants ---")
        restaurants = Restaurant.query.all()
        for restaurant in restaurants:
            print(f"{restaurant.name} - {restaurant.cuisine} - Price level: {restaurant.price}")
        
        # Get all reviews for a specific restaurant
        print("\n--- Reviews for Pasta Paradise ---")
        restaurant = Restaurant.query.filter_by(name="Pasta Paradise").first()
        for review in restaurant.reviews:
            user = User.query.get(review.user_id)
            print(f"User: {user.username}, Rating: {review.rating}, Review: {review.text}")
        
        # Get average rating for each restaurant
        print("\n--- Average Ratings ---")
        restaurants = Restaurant.query.all()
        for restaurant in restaurants:
            ratings = [review.rating for review in restaurant.reviews]
            avg_rating = sum(ratings) / len(ratings) if ratings else 0
            print(f"{restaurant.name}: Average rating = {avg_rating:.1f}/5")
        
        # Get all reviews by a specific user
        print("\n--- Reviews by jane_smith ---")
        user = User.query.filter_by(username="jane_smith").first()
        for review in user.reviews:
            restaurant = Restaurant.query.get(review.restaurant_id)
            print(f"Restaurant: {restaurant.name}, Rating: {review.rating}, Review: {review.text}")

if __name__ == "__main__":
    # Uncomment to create sample data
    # create_sample_data()
    
    # Run query examples
    query_examples() 