import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os

def check_database():
    """Check if the database is properly set up for food recognition"""
    with app.app_context():
        print("Checking database setup for food recognition...")
        
        # Check if Restaurant model has dish_tags attribute
        restaurant = Restaurant.query.first()
        if restaurant:
            print(f"Found restaurant: {restaurant.name}")
            if hasattr(restaurant, 'dish_tags'):
                print("Restaurant model has dish_tags attribute.")
            else:
                print("Restaurant model does NOT have dish_tags attribute.")
        else:
            print("No restaurants found in the database.")
        
        # Check if CuisineImage table exists
        try:
            cuisine_images = CuisineImage.query.all()
            print(f"Found {len(cuisine_images)} cuisine images in the database.")
        except Exception as e:
            print(f"Error querying cuisine images: {e}")
        
        # Check if required directories exist
        directories = [
            'static/cuisine_images',
            'static/uploads',
            'static/restaurant_images'
        ]
        
        for directory in directories:
            if os.path.exists(directory):
                print(f"Directory {directory} exists.")
            else:
                print(f"Directory {directory} does NOT exist.")
        
        print("Database check completed.")

if __name__ == "__main__":
    check_database() 