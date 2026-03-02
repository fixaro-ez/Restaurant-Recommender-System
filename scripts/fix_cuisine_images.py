import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

def fix_cuisine_images():
    """Fix all cuisine image issues"""
    print("Starting comprehensive fix for cuisine images...")
    
    # Step 1: Fix the cuisine_images directory structure
    fix_directory_structure()
    
    # Step 2: Update database records
    with app.app_context():
        update_database_records()
    
    # Step 3: Generate missing images
    with app.app_context():
        generate_missing_images()
    
    print("All cuisine image issues fixed successfully!")

def fix_directory_structure():
    """Fix the directory structure for cuisine images"""
    print("\nStep 1: Fixing directory structure...")
    
    # Create static/cuisine_images directory if it doesn't exist
    cuisine_images_dir = os.path.join('static', 'cuisine_images')
    if not os.path.exists(cuisine_images_dir):
        os.makedirs(cuisine_images_dir)
        print(f"Created directory: {cuisine_images_dir}")
    
    # Get all subdirectories in static/cuisine_images
    try:
        subdirs = [d for d in os.listdir(cuisine_images_dir) if os.path.isdir(os.path.join(cuisine_images_dir, d))]
        print(f"Found {len(subdirs)} restaurant directories in {cuisine_images_dir}")
    except Exception as e:
        print(f"Error accessing directory {cuisine_images_dir}: {e}")
        subdirs = []
    
    # Fix directories with "Cuisines" suffix
    for subdir in subdirs:
        if "Cuisines" in subdir:
            # Get the correct restaurant name (without "Cuisines" suffix)
            restaurant_name = subdir.replace(" Cuisines", "")
            
            # Source directory (with "Cuisines" suffix)
            source_dir = os.path.join(cuisine_images_dir, subdir)
            
            # Target directory (without "Cuisines" suffix)
            target_dir = os.path.join(cuisine_images_dir, restaurant_name)
            
            print(f"Fixing directory for {restaurant_name}...")
            
            # Create target directory if it doesn't exist
            if not os.path.exists(target_dir):
                os.makedirs(target_dir)
                print(f"Created directory: {target_dir}")
            
            # Copy all files from source to target
            try:
                files = os.listdir(source_dir)
                for filename in files:
                    source_file = os.path.join(source_dir, filename)
                    target_file = os.path.join(target_dir, filename)
                    
                    if os.path.isfile(source_file):
                        shutil.copy2(source_file, target_file)
                        print(f"Copied: {filename} to {target_dir}")
            except Exception as e:
                print(f"Error copying files from {source_dir} to {target_dir}: {e}")
    
    # Specifically check for Aung Mingalar Shan Noodle Restaurant
    restaurant_name = "Aung Mingalar Shan Noodle Restaurant"
    target_dir = os.path.join(cuisine_images_dir, restaurant_name)
    
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        print(f"Created directory: {target_dir}")
        
        # Check if there are images in the source directory
        source_dir = os.path.join(cuisine_images_dir, restaurant_name + " Cuisines")
        if os.path.exists(source_dir):
            try:
                files = os.listdir(source_dir)
                for filename in files:
                    source_file = os.path.join(source_dir, filename)
                    target_file = os.path.join(target_dir, filename)
                    
                    if os.path.isfile(source_file):
                        shutil.copy2(source_file, target_file)
                        print(f"Copied: {filename} to {target_dir}")
            except Exception as e:
                print(f"Error copying files from {source_dir} to {target_dir}: {e}")
        else:
            # Check if there are images in the original source directory
            source_dir = os.path.join("Restaurants Cuisines Images", restaurant_name + " Cuisines")
            if os.path.exists(source_dir):
                try:
                    files = [f for f in os.listdir(source_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                    for filename in files:
                        source_file = os.path.join(source_dir, filename)
                        target_file = os.path.join(target_dir, filename)
                        
                        if os.path.isfile(source_file):
                            shutil.copy2(source_file, target_file)
                            print(f"Copied: {filename} to {target_dir}")
                except Exception as e:
                    print(f"Error copying files from {source_dir} to {target_dir}: {e}")

def update_database_records():
    """Update database records for cuisine images"""
    print("\nStep 2: Updating database records...")
    
    # Get all restaurants
    restaurants = Restaurant.query.all()
    print(f"Found {len(restaurants)} restaurants in the database.")
    
    for restaurant in restaurants:
        print(f"Processing restaurant: {restaurant.name}")
        
        # Get cuisine images for the restaurant
        cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        
        # Update image URLs
        for image in cuisine_images:
            if "Cuisines" in image.image_url:
                # Remove "Cuisines" from the URL
                new_url = image.image_url.replace(f"{restaurant.name} Cuisines", restaurant.name)
                image.image_url = new_url
                print(f"Updated image URL: {image.image_url}")
    
    # Commit changes
    db.session.commit()
    print("Database records updated successfully.")

def generate_missing_images():
    """Generate missing cuisine images for restaurants"""
    print("\nStep 3: Generating missing cuisine images...")
    
    # Get all restaurants
    restaurants = Restaurant.query.all()
    
    for restaurant in restaurants:
        print(f"Checking restaurant: {restaurant.name}")
        
        # Check if restaurant has cuisine images in the database
        cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        
        # Check if restaurant has cuisine images in the static directory
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
        restaurant_dir = os.path.join(cuisine_images_dir, restaurant.name)
        
        has_images_in_dir = False
        if os.path.exists(restaurant_dir):
            try:
                files = [f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                has_images_in_dir = len(files) > 0
            except Exception as e:
                print(f"Error accessing directory {restaurant_dir}: {e}")
        
        if not cuisine_images and has_images_in_dir:
            # Restaurant has images in directory but not in database
            print(f"Restaurant {restaurant.name} has images in directory but not in database. Adding to database...")
            
            # Get all image files in the restaurant directory
            image_files = [f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            
            # Add each image to the database
            for i, image_file in enumerate(image_files, 1):
                # Create a description based on the image filename
                description = f"Cuisine image {i} for {restaurant.name}"
                
                # Add image to database
                image_url = f"cuisine_images/{restaurant.name}/{image_file}"
                
                cuisine_image = CuisineImage(
                    restaurant_id=restaurant.id,
                    image_url=image_url,
                    image_type='cuisine',
                    description=description
                )
                
                db.session.add(cuisine_image)
                print(f"Added cuisine image {image_file} to database for {restaurant.name}")
        
        elif not cuisine_images and not has_images_in_dir:
            # Restaurant has no images at all
            print(f"No cuisine images found for {restaurant.name}. Generating images...")
            
            # Create restaurant-specific directory if it doesn't exist
            if not os.path.exists(restaurant_dir):
                os.makedirs(restaurant_dir)
                print(f"Created directory: {restaurant_dir}")
            
            # Generate generic descriptions based on cuisine
            cuisine = restaurant.cuisine.lower() if restaurant.cuisine else "unknown"
            
            # Define cuisine-specific descriptions
            cuisine_descriptions = {
                'burmese': [
                    f"Traditional {restaurant.cuisine} curry",
                    f"Burmese tea leaf salad",
                    f"Mohinga (fish noodle soup)",
                    f"Shan noodles with chicken"
                ],
                'shan': [
                    f"Traditional Shan noodles with chicken",
                    f"Shan tofu noodle soup",
                    f"Shan style rice noodles with vegetables",
                    f"Spicy Shan noodle salad"
                ]
            }
            
            # Get descriptions for this cuisine or use generic ones
            descriptions = None
            for key in cuisine_descriptions.keys():
                if key in cuisine:
                    descriptions = cuisine_descriptions[key]
                    break
            
            if not descriptions:
                descriptions = [
                    f"Signature dish at {restaurant.name}",
                    f"Popular {restaurant.cuisine} appetizer",
                    f"Traditional {restaurant.cuisine} main course",
                    f"Special {restaurant.cuisine} dessert"
                ]
            
            # Create 4 cuisine images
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
                    cuisine_text = f"{restaurant.cuisine} Cuisine" if restaurant.cuisine else "Cuisine"
                    d.text((10, 120), cuisine_text, fill=(80, 80, 80), font=font)
                    
                    # Add price indicator if available
                    if hasattr(restaurant, 'price') and restaurant.price:
                        price_text = "$" * restaurant.price
                        d.text((10, 150), f"Price: {price_text}", fill=(100, 100, 100), font=font)
                    
                    # Save the image
                    image_filename = f"cuisine-{i}.jpg"
                    image_path = os.path.join(restaurant_dir, image_filename)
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
        else:
            print(f"Restaurant {restaurant.name} already has {len(cuisine_images)} cuisine images in the database.")
    
    # Commit changes
    db.session.commit()
    print("Missing cuisine images generated successfully.")

if __name__ == "__main__":
    fix_cuisine_images() 