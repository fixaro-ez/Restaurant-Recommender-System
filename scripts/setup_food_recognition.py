import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import re
import shutil
import sqlalchemy as sa
from sqlalchemy.exc import OperationalError

def setup_food_recognition():
    """Set up the food recognition feature by updating the database schema and populating the necessary data"""
    with app.app_context():
        print("Setting up food recognition feature...")
        
        # Add dish_tags column to Restaurant table if it doesn't exist
        try:
            # Check if dish_tags column exists
            inspector = sa.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('restaurants')]
            
            if 'dish_tags' not in columns:
                print("Adding dish_tags column to Restaurant table...")
                db.engine.execute('ALTER TABLE restaurants ADD COLUMN dish_tags TEXT')
                print("dish_tags column added successfully.")
            else:
                print("dish_tags column already exists.")
        except Exception as e:
            print(f"Error checking/adding dish_tags column: {e}")
        
        # Create cuisine_images table if it doesn't exist
        try:
            if not inspector.has_table('cuisine_images'):
                print("Creating cuisine_images table...")
                CuisineImage.__table__.create(db.engine)
                print("cuisine_images table created successfully.")
            else:
                print("cuisine_images table already exists.")
        except Exception as e:
            print(f"Error creating cuisine_images table: {e}")
        
        # Get all restaurants
        restaurants = Restaurant.query.all()
        
        # Base directory for cuisine images
        base_dir = "Restaurants Cuisines Images"
        
        # Check if the directory exists
        if not os.path.exists(base_dir):
            print(f"Directory {base_dir} does not exist. Skipping update.")
            return
        
        # Create static/cuisine_images directory if it doesn't exist
        static_dir = os.path.join('static', 'cuisine_images')
        if not os.path.exists(static_dir):
            os.makedirs(static_dir)
            print(f"Created directory {static_dir}")
        
        # Create static/uploads directory if it doesn't exist
        uploads_dir = os.path.join('static', 'uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
            print(f"Created directory {uploads_dir}")
        
        # Create static/restaurant_images directory if it doesn't exist
        restaurant_images_dir = os.path.join('static', 'restaurant_images')
        if not os.path.exists(restaurant_images_dir):
            os.makedirs(restaurant_images_dir)
            print(f"Created directory {restaurant_images_dir}")
        
        # Process each restaurant
        for restaurant in restaurants:
            print(f"Processing restaurant: {restaurant.name}")
            
            # Clean restaurant name to match folder structure
            restaurant_folder = f"{restaurant.name} Cuisines"
            restaurant_path = os.path.join(base_dir, restaurant_folder)
            
            # Check if the restaurant folder exists
            if not os.path.exists(restaurant_path):
                print(f"Directory {restaurant_path} does not exist. Skipping restaurant {restaurant.name}.")
                continue
            
            # Get all image files in the restaurant folder
            image_files = [f for f in os.listdir(restaurant_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            
            if not image_files:
                print(f"No images found for restaurant {restaurant.name}. Skipping.")
                continue
            
            # Create restaurant-specific directory in static/cuisine_images
            target_dir = os.path.join(static_dir, restaurant.name)
            if not os.path.exists(target_dir):
                os.makedirs(target_dir)
                print(f"Created directory {target_dir}")
            
            # Extract dish tags from filenames
            dish_tags = []
            
            # Add cuisine type as a tag
            dish_tags.append(restaurant.cuisine.lower())
            
            # Add restaurant name as a tag
            dish_tags.append(restaurant.name.lower())
            
            # Process each image
            for image_file in image_files:
                # Extract dish type from filename if possible
                match = re.search(r'pc-(\d+)', image_file)
                if match:
                    dish_tags.append(f"dish{match.group(1)}")
                
                # Copy the image to the static directory
                source_path = os.path.join(restaurant_path, image_file)
                target_path = os.path.join(target_dir, image_file)
                
                # Only copy if the file doesn't exist
                if not os.path.exists(target_path):
                    try:
                        shutil.copy2(source_path, target_path)
                        print(f"Copied {image_file} to {target_path}")
                    except Exception as e:
                        print(f"Error copying {image_file}: {e}")
                        continue
                
                # Check if the image is already in the database
                image_url = f"cuisine_images/{restaurant.name}/{image_file}"
                existing_image = CuisineImage.query.filter_by(restaurant_id=restaurant.id, image_url=image_url).first()
                
                if not existing_image:
                    # Create a description based on the image filename
                    description = f"Cuisine image for {restaurant.name}"
                    
                    # Extract dish type from filename if possible
                    if match:
                        description = f"Dish {match.group(1)} for {restaurant.name}"
                    
                    # Create a new cuisine image
                    cuisine_image = CuisineImage(
                        restaurant_id=restaurant.id,
                        image_url=image_url,
                        image_type='cuisine',
                        description=description
                    )
                    
                    # Add to database
                    db.session.add(cuisine_image)
                    print(f"Added cuisine image {image_file} for {restaurant.name}")
            
            # Update the restaurant with dish tags
            restaurant.dish_tags = ','.join(set(dish_tags))
            db.session.add(restaurant)
            print(f"Updated restaurant {restaurant.name} with dish tags: {restaurant.dish_tags}")
        
        # Commit changes
        db.session.commit()
        print("Food recognition setup completed successfully.")

if __name__ == "__main__":
    setup_food_recognition() 