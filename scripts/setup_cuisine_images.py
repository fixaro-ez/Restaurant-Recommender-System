import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import shutil
import re

def setup_cuisine_images():
    """Copy all cuisine images and update the database"""
    print("Setting up cuisine images...")
    
    # Step 1: Copy all cuisine images
    copy_all_cuisine_images()
    
    # Step 2: Update the database
    with app.app_context():
        update_database_with_images()
    
    print("Cuisine images setup completed.")

def copy_all_cuisine_images():
    """Copy all cuisine images from the source folder to the static folder"""
    print("\nStep 1: Copying all cuisine images...")
    
    # Source directory
    source_dir = "Restaurants Cuisines Images"
    
    # Target directory
    target_base_dir = os.path.join("static", "cuisine_images")
    
    # Create target directory if it doesn't exist
    if not os.path.exists(target_base_dir):
        os.makedirs(target_base_dir)
        print(f"Created directory: {target_base_dir}")
    
    # Get all restaurant folders in the source directory
    try:
        restaurant_folders = [f for f in os.listdir(source_dir) if os.path.isdir(os.path.join(source_dir, f))]
        print(f"Found {len(restaurant_folders)} restaurant folders in {source_dir}")
    except Exception as e:
        print(f"Error accessing source directory {source_dir}: {e}")
        return
    
    # Process each restaurant folder
    for restaurant_folder in restaurant_folders:
        # Extract restaurant name from folder name (remove " Cuisines" suffix)
        restaurant_name = restaurant_folder
        if restaurant_name.endswith(" Cuisines"):
            restaurant_name = restaurant_name[:-9]  # Remove " Cuisines" suffix
        
        print(f"Processing restaurant: {restaurant_name}")
        
        # Create restaurant-specific directory in target
        target_dir = os.path.join(target_base_dir, restaurant_name)
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)
            print(f"Created directory: {target_dir}")
        
        # Get all image files in the restaurant folder
        source_path = os.path.join(source_dir, restaurant_folder)
        try:
            image_files = [f for f in os.listdir(source_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            print(f"Found {len(image_files)} images in {source_path}")
        except Exception as e:
            print(f"Error accessing restaurant folder {source_path}: {e}")
            continue
        
        # Copy each image file
        for image_file in image_files:
            source_file = os.path.join(source_path, image_file)
            target_file = os.path.join(target_dir, image_file)
            
            # Only copy if the file doesn't exist or is different
            if not os.path.exists(target_file) or os.path.getsize(source_file) != os.path.getsize(target_file):
                try:
                    shutil.copy2(source_file, target_file)
                    print(f"Copied: {image_file} to {target_dir}")
                except Exception as e:
                    print(f"Error copying {image_file}: {e}")
            else:
                print(f"File already exists and is identical: {target_file}")
    
    print("Image copying completed.")

def update_database_with_images():
    """Update the database with all cuisine images"""
    print("\nStep 2: Updating database with all cuisine images...")
    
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
    setup_cuisine_images() 