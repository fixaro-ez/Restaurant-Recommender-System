import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
from PIL import Image, ImageDraw, ImageFont

def check_aung_mingalar_images():
    """Check if there are any cuisine images for Aung Mingalar Shan Noodle Restaurant and add them if needed"""
    with app.app_context():
        print("Checking cuisine images for Aung Mingalar Shan Noodle Restaurant...")
        
        # Find the restaurant
        restaurant_name = "Aung Mingalar Shan Noodle Restaurant"
        restaurant = Restaurant.query.filter_by(name=restaurant_name).first()
        
        if not restaurant:
            print(f"Restaurant '{restaurant_name}' not found in the database.")
            return
        
        print(f"Found restaurant: {restaurant.name} (ID: {restaurant.id})")
        
        # Check if restaurant has cuisine images in the database
        cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        print(f"Found {len(cuisine_images)} cuisine images in the database for {restaurant.name}")
        
        # Check all possible directory paths
        possible_dirs = [
            os.path.join('static', 'cuisine_images', restaurant_name),
            os.path.join('static', 'cuisine_images', restaurant_name + " Cuisines"),
            os.path.join('Restaurants Cuisines Images', restaurant_name + " Cuisines")
        ]
        
        image_files = []
        found_dir = None
        
        for dir_path in possible_dirs:
            if os.path.exists(dir_path):
                try:
                    files = [f for f in os.listdir(dir_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                    if files:
                        image_files = files
                        found_dir = dir_path
                        print(f"Found {len(files)} image files in {dir_path}")
                        break
                except Exception as e:
                    print(f"Error accessing directory {dir_path}: {e}")
        
        # If no cuisine images in database but files exist in directory
        if not cuisine_images and image_files:
            print(f"Adding {len(image_files)} cuisine images to the database for {restaurant.name}...")
            
            for i, image_file in enumerate(image_files, 1):
                # Create a description based on the image filename
                description = f"Cuisine image {i} for {restaurant.name}"
                
                # Determine the correct image URL format
                if "static/cuisine_images" in found_dir:
                    # Image is in static directory
                    rel_path = found_dir.split('static/')[1]
                    image_url = f"{rel_path}/{image_file}"
                else:
                    # Image is in original source directory
                    # We'll use the correct target path format
                    image_url = f"cuisine_images/{restaurant.name}/{image_file}"
                
                # Create a new cuisine image record
                cuisine_image = CuisineImage(
                    restaurant_id=restaurant.id,
                    image_url=image_url,
                    image_type='cuisine',
                    description=description
                )
                
                db.session.add(cuisine_image)
                print(f"Added cuisine image {image_file} to database for {restaurant.name}")
            
            # Commit changes
            db.session.commit()
            print(f"Added {len(image_files)} cuisine images to the database for {restaurant.name}")
        
        # If no images found at all, create placeholder images
        elif not cuisine_images and not image_files:
            print(f"No cuisine images found for {restaurant.name}. Creating placeholder images...")
            
            # Create directory if it doesn't exist
            target_dir = os.path.join('static', 'cuisine_images', restaurant_name)
            if not os.path.exists(target_dir):
                os.makedirs(target_dir)
                print(f"Created directory: {target_dir}")
            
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
                    d.text((10, 15), restaurant.name, fill=(255, 255, 255), font=title_font)
                    
                    # Add dish description
                    d.text((10, 70), description, fill=(0, 0, 0), font=font)
                    
                    # Add some decorative elements
                    d.rectangle([(10, 100), (290, 102)], fill=(150, 100, 50))
                    d.text((10, 120), "Burmese Cuisine", fill=(80, 80, 80), font=font)
                    d.text((10, 150), f"Price: {'$' * restaurant.price}", fill=(100, 100, 100), font=font)
                    
                    # Save the image
                    image_filename = f"shan-noodle-{i}.jpg"
                    image_path = os.path.join(target_dir, image_filename)
                    img.save(image_path)
                    print(f"Created image {i} for {restaurant.name}")
                    
                    # Add image to database
                    image_url = f"cuisine_images/{restaurant.name}/{image_filename}"
                    
                    cuisine_image = CuisineImage(
                        restaurant_id=restaurant.id,
                        image_url=image_url,
                        image_type='cuisine',
                        description=description
                    )
                    
                    db.session.add(cuisine_image)
                    print(f"Added cuisine image record to database for {restaurant.name}")
                except Exception as e:
                    print(f"Error creating image {i} for {restaurant.name}: {e}")
            
            # Commit changes
            db.session.commit()
            print(f"Created and added {len(descriptions)} placeholder images for {restaurant.name}")
        else:
            print(f"Restaurant {restaurant.name} already has {len(cuisine_images)} cuisine images in the database.")

if __name__ == "__main__":
    check_aung_mingalar_images() 