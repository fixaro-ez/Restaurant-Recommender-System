import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

def fix_aung_mingalar_images():
    """Fix cuisine images for Aung Mingalar Shan Noodles Restaurant (with correct name)"""
    with app.app_context():
        print("Fixing cuisine images for Aung Mingalar Shan Noodles Restaurant...")
        
        # Correct restaurant name (with 's' in "Noodles")
        restaurant_name = "Aung Mingalar Shan Noodles Restaurant"
        restaurant = Restaurant.query.filter_by(name=restaurant_name).first()
        
        if not restaurant:
            print(f"Restaurant '{restaurant_name}' not found in the database.")
            return
        
        print(f"Found restaurant: {restaurant.name} (ID: {restaurant.id})")
        
        # Check if restaurant has cuisine images in the database
        cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        print(f"Found {len(cuisine_images)} cuisine images in the database for {restaurant.name}")
        
        # Create directories
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
        if not os.path.exists(cuisine_images_dir):
            os.makedirs(cuisine_images_dir)
            print(f"Created directory: {cuisine_images_dir}")
        
        # Create restaurant-specific directory with correct name
        restaurant_dir = os.path.join(cuisine_images_dir, restaurant_name)
        if not os.path.exists(restaurant_dir):
            os.makedirs(restaurant_dir)
            print(f"Created directory: {restaurant_dir}")
        
        # Check all possible source directories
        possible_source_dirs = [
            # Check for directory with incorrect name (without 's' in "Noodle")
            os.path.join(cuisine_images_dir, "Aung Mingalar Shan Noodle Restaurant"),
            os.path.join(cuisine_images_dir, "Aung Mingalar Shan Noodle Restaurant Cuisines"),
            # Check for directory with correct name but with "Cuisines" suffix
            os.path.join(cuisine_images_dir, restaurant_name + " Cuisines"),
            # Check original source directory
            os.path.join("Restaurants Cuisines Images", restaurant_name + " Cuisines"),
            os.path.join("Restaurants Cuisines Images", "Aung Mingalar Shan Noodle Restaurant Cuisines")
        ]
        
        # Find images in any of the possible source directories
        found_images = False
        for source_dir in possible_source_dirs:
            if os.path.exists(source_dir):
                try:
                    image_files = [f for f in os.listdir(source_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                    if image_files:
                        print(f"Found {len(image_files)} images in {source_dir}")
                        
                        # Copy images to the correct directory
                        for image_file in image_files:
                            source_file = os.path.join(source_dir, image_file)
                            target_file = os.path.join(restaurant_dir, image_file)
                            
                            if not os.path.exists(target_file):
                                shutil.copy2(source_file, target_file)
                                print(f"Copied {image_file} to {restaurant_dir}")
                        
                        found_images = True
                except Exception as e:
                    print(f"Error accessing directory {source_dir}: {e}")
        
        # If no images were found in any directory, create placeholder images
        if not found_images:
            print("No existing images found. Creating placeholder images...")
            
            # Create 4 placeholder images for Shan noodles
            descriptions = [
                "Traditional Shan noodles with chicken",
                "Shan tofu noodle soup",
                "Shan style rice noodles with vegetables",
                "Spicy Shan noodle salad"
            ]
            
            for i, description in enumerate(descriptions, 1):
                try:
                    # Create a blank image with a colored background
                    img = Image.new('RGB', (300, 200), color=(240, 230, 210))
                    d = ImageDraw.Draw(img)
                    
                    # Add a colored rectangle at the top
                    d.rectangle([(0, 0), (300, 50)], fill=(150, 100, 50))
                    
                    # Add text
                    try:
                        font = ImageFont.truetype("arial.ttf", 16)
                        title_font = ImageFont.truetype("arial.ttf", 18)
                    except:
                        font = ImageFont.load_default()
                        title_font = ImageFont.load_default()
                    
                    # Add restaurant name
                    d.text((10, 15), restaurant_name, fill=(255, 255, 255), font=title_font)
                    
                    # Add dish description
                    d.text((10, 70), description, fill=(0, 0, 0), font=font)
                    
                    # Add some decorative elements
                    d.rectangle([(10, 100), (290, 102)], fill=(150, 100, 50))
                    d.text((10, 120), "Burmese Cuisine", fill=(80, 80, 80), font=font)
                    
                    # Add price indicator if available
                    if hasattr(restaurant, 'price') and restaurant.price:
                        price_text = "$" * restaurant.price
                        d.text((10, 150), f"Price: {price_text}", fill=(100, 100, 100), font=font)
                    
                    # Save the image
                    image_filename = f"shan-noodle-{i}.jpg"
                    image_path = os.path.join(restaurant_dir, image_filename)
                    img.save(image_path)
                    print(f"Created image {i} for {restaurant_name}")
                except Exception as e:
                    print(f"Error creating image {i}: {e}")
        
        # Update or create database records
        if cuisine_images:
            # Update existing records
            print("Updating existing cuisine image records...")
            for image in cuisine_images:
                # Fix the image URL to use the correct restaurant name
                if "Aung Mingalar Shan Noodle" in image.image_url:
                    new_url = image.image_url.replace("Aung Mingalar Shan Noodle", "Aung Mingalar Shan Noodles")
                    image.image_url = new_url
                    print(f"Updated image URL: {image.image_url}")
                
                # Remove "Cuisines" from the URL if present
                if "Cuisines" in image.image_url:
                    new_url = image.image_url.replace(f"{restaurant_name} Cuisines", restaurant_name)
                    image.image_url = new_url
                    print(f"Updated image URL: {image.image_url}")
        else:
            # Create new records
            print("Creating new cuisine image records...")
            
            # Get all image files in the restaurant directory
            image_files = [f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            
            for i, image_file in enumerate(image_files, 1):
                # Create a description based on the image filename
                if "shan-noodle" in image_file.lower():
                    description = descriptions[i-1] if i <= len(descriptions) else f"Shan noodle dish {i}"
                else:
                    description = f"Cuisine image {i} for {restaurant_name}"
                
                # Add image to database
                image_url = f"cuisine_images/{restaurant_name}/{image_file}"
                
                cuisine_image = CuisineImage(
                    restaurant_id=restaurant.id,
                    image_url=image_url,
                    image_type='cuisine',
                    description=description
                )
                
                db.session.add(cuisine_image)
                print(f"Added cuisine image {image_file} to database for {restaurant_name}")
        
        # Commit changes
        db.session.commit()
        print("Cuisine images fixed successfully for Aung Mingalar Shan Noodles Restaurant.")

if __name__ == "__main__":
    fix_aung_mingalar_images() 