import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import shutil
from app import app, db
from models import Restaurant, CuisineImage

def fix_aung_mingalar_directory():
    """Fix the directory structure for Aung Mingalar Shan Noodle Restaurant"""
    print("Fixing directory structure for Aung Mingalar Shan Noodle Restaurant...")
    
    # Restaurant name
    restaurant_name = "Aung Mingalar Shan Noodle Restaurant"
    
    # Source directory (incorrect)
    source_dir = os.path.join('static', 'cuisine_images', restaurant_name + " Cuisines")
    
    # Target directory (correct)
    target_dir = os.path.join('static', 'cuisine_images', restaurant_name)
    
    # Check if source directory exists
    if not os.path.exists(source_dir):
        print(f"Source directory {source_dir} does not exist.")
        return
    
    # Create target directory if it doesn't exist
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        print(f"Created directory: {target_dir}")
    
    # Get all files in the source directory
    try:
        files = os.listdir(source_dir)
        print(f"Found {len(files)} files in {source_dir}")
    except Exception as e:
        print(f"Error accessing source directory {source_dir}: {e}")
        return
    
    # Move each file to the target directory
    for filename in files:
        source_file = os.path.join(source_dir, filename)
        target_file = os.path.join(target_dir, filename)
        
        try:
            shutil.copy2(source_file, target_file)
            print(f"Copied: {filename} to {target_dir}")
        except Exception as e:
            print(f"Error copying {filename}: {e}")
    
    # Update database records
    with app.app_context():
        # Find the restaurant
        restaurant = Restaurant.query.filter_by(name=restaurant_name).first()
        
        if not restaurant:
            print(f"Restaurant '{restaurant_name}' not found in the database.")
            return
        
        # Get cuisine images for the restaurant
        cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        
        # Update image URLs
        for image in cuisine_images:
            if "Cuisines" in image.image_url:
                # Remove "Cuisines" from the URL
                new_url = image.image_url.replace(f"{restaurant_name} Cuisines", restaurant_name)
                image.image_url = new_url
                print(f"Updated image URL: {image.image_url}")
        
        # Commit changes
        db.session.commit()
        print("Database records updated successfully.")
    
    print("Directory structure fixed successfully.")

if __name__ == "__main__":
    fix_aung_mingalar_directory() 