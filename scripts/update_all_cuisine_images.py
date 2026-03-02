import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import re

def update_all_cuisine_images():
    """Update the database with all cuisine images"""
    with app.app_context():
        print("Updating database with all cuisine images...")
        
        # Get all restaurants
        restaurants = Restaurant.query.all()
        
        for restaurant in restaurants:
            print(f"Processing restaurant: {restaurant.name}")
            
            # Get all image files in the restaurant's static directory
            restaurant_dir = os.path.join('static', 'cuisine_images', restaurant.name)
            if os.path.exists(restaurant_dir):
                image_files = [f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                
                if not image_files:
                    print(f"No images found for restaurant {restaurant.name} in {restaurant_dir}. Skipping.")
                    continue
                
                print(f"Found {len(image_files)} images for {restaurant.name}")
                
                # Extract dish tags from filenames
                dish_tags = [restaurant.cuisine.lower(), restaurant.name.lower()]
                
                # Process each image
                for image_file in image_files:
                    # Extract dish type from filename if possible
                    match = re.search(r'pc-(\d+)', image_file)
                    if match:
                        dish_tags.append(f"dish{match.group(1)}")
                    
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
                    else:
                        print(f"Image {image_file} already exists in database for {restaurant.name}")
                
                # Update the restaurant with dish tags
                restaurant.dish_tags = ','.join(set(dish_tags))
                db.session.add(restaurant)
                print(f"Updated restaurant {restaurant.name} with dish tags: {restaurant.dish_tags}")
            else:
                print(f"Directory {restaurant_dir} does not exist. Skipping restaurant {restaurant.name}.")
        
        # Commit changes
        db.session.commit()
        print("Database update completed.")

if __name__ == "__main__":
    update_all_cuisine_images() 