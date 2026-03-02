import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import re

def seed_cuisine_images():
    """Add cuisine images to the database"""
    with app.app_context():
        # Check if cuisine images already exist
        if CuisineImage.query.count() > 0:
            print("Cuisine images already exist in the database. Skipping seeding.")
            return
        
        # Get all restaurants
        restaurants = Restaurant.query.all()
        
        # Base directory for cuisine images
        base_dir = "Restaurants Cuisines Images"
        
        # Check if the directory exists
        if not os.path.exists(base_dir):
            print(f"Directory {base_dir} does not exist. Skipping seeding.")
            return
        
        # Iterate through restaurant folders
        for restaurant in restaurants:
            # Clean restaurant name to match folder structure
            restaurant_folder = f"{restaurant.name} Cuisines"
            restaurant_path = os.path.join(base_dir, restaurant_folder)
            
            # Check if the restaurant folder exists
            if not os.path.exists(restaurant_path):
                print(f"Directory {restaurant_path} does not exist. Skipping restaurant {restaurant.name}.")
                continue
            
            # Get all image files in the restaurant folder
            image_files = [f for f in os.listdir(restaurant_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            
            # Add images to the database
            for i, image_file in enumerate(image_files):
                # Create a relative path for the image
                image_path = f"cuisine_images/{restaurant.name}/{image_file}"
                
                # Create a description based on the image filename
                description = f"Cuisine image {i+1} for {restaurant.name}"
                
                # Extract dish type from filename if possible
                match = re.search(r'pc-(\d+)', image_file)
                if match:
                    description = f"Dish {match.group(1)} for {restaurant.name}"
                
                # Create a new cuisine image
                cuisine_image = CuisineImage(
                    restaurant_id=restaurant.id,
                    image_url=image_path,
                    image_type='cuisine',
                    description=description
                )
                
                # Add to database
                db.session.add(cuisine_image)
                print(f"Added cuisine image {image_file} for {restaurant.name}")
        
        # Commit changes
        db.session.commit()
        print("Cuisine images seeded successfully.")

if __name__ == "__main__":
    seed_cuisine_images() 