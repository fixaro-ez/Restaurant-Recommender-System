import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import shutil
from PIL import Image, ImageDraw, ImageFont
import glob

def setup_cuisine_images_complete():
    """Complete setup of cuisine images for all restaurants"""
    print("Starting complete setup of cuisine images for all restaurants...")
    
    # Step 1: Create necessary directories
    create_directories()
    
    # Step 2: Copy existing cuisine images from source folder
    copy_existing_cuisine_images()
    
    # Step 3: Generate missing cuisine images
    with app.app_context():
        generate_missing_cuisine_images()
    
    print("\nSetup completed successfully!")

def create_directories():
    """Create necessary directories for cuisine images"""
    print("\nStep 1: Creating necessary directories...")
    
    # Create static/cuisine_images directory if it doesn't exist
    cuisine_images_dir = os.path.join('static', 'cuisine_images')
    if not os.path.exists(cuisine_images_dir):
        os.makedirs(cuisine_images_dir)
        print(f"Created directory: {cuisine_images_dir}")
    else:
        print(f"Directory already exists: {cuisine_images_dir}")
    
    # Create static/uploads directory if it doesn't exist
    uploads_dir = os.path.join('static', 'uploads')
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)
        print(f"Created directory: {uploads_dir}")
    else:
        print(f"Directory already exists: {uploads_dir}")
    
    # Create static/restaurant_images directory if it doesn't exist
    restaurant_images_dir = os.path.join('static', 'restaurant_images')
    if not os.path.exists(restaurant_images_dir):
        os.makedirs(restaurant_images_dir)
        print(f"Created directory: {restaurant_images_dir}")
    else:
        print(f"Directory already exists: {restaurant_images_dir}")

def copy_existing_cuisine_images():
    """Copy existing cuisine images from source folder"""
    print("\nStep 2: Copying existing cuisine images...")
    
    # Source directory
    source_base = "Restaurants Cuisines Images"
    
    # Target directory
    target_base_dir = os.path.join("static", "cuisine_images")
    
    # Check if source directory exists
    if not os.path.exists(source_base):
        print(f"Source directory {source_base} does not exist. Skipping copying.")
        return
    
    # Get all restaurant folders in the source directory
    try:
        restaurant_folders = [f for f in os.listdir(source_base) if os.path.isdir(os.path.join(source_base, f))]
        print(f"Found {len(restaurant_folders)} restaurant folders in {source_base}")
    except Exception as e:
        print(f"Error accessing source directory {source_base}: {e}")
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
        source_path = os.path.join(source_base, restaurant_folder)
        try:
            image_files = []
            for ext in ['*.jpg', '*.jpeg', '*.png', '*.gif']:
                image_files.extend(glob.glob(os.path.join(source_path, ext)))
            
            print(f"Found {len(image_files)} images in {source_path}")
        except Exception as e:
            print(f"Error accessing restaurant folder {source_path}: {e}")
            continue
        
        # Copy each image file
        for source_file in image_files:
            filename = os.path.basename(source_file)
            target_file = os.path.join(target_dir, filename)
            
            # Only copy if the file doesn't exist or is different
            if not os.path.exists(target_file) or os.path.getsize(source_file) != os.path.getsize(target_file):
                try:
                    shutil.copy2(source_file, target_file)
                    print(f"Copied: {filename} to {target_dir}")
                except Exception as e:
                    print(f"Error copying {filename}: {e}")
            else:
                print(f"File already exists and is identical: {target_file}")

def generate_missing_cuisine_images():
    """Generate missing cuisine images for restaurants"""
    print("\nStep 3: Generating missing cuisine images...")
    
    # Get all restaurants
    restaurants = Restaurant.query.all()
    print(f"Found {len(restaurants)} restaurants in the database.")
    
    # Process each restaurant
    for restaurant in restaurants:
        print(f"\nProcessing restaurant: {restaurant.name}")
        
        # Check if restaurant has cuisine images in the database
        cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        
        # Check if restaurant has cuisine images in the static directory
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
        restaurant_dir = os.path.join(cuisine_images_dir, restaurant.name)
        has_images_in_dir = os.path.exists(restaurant_dir) and len([f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]) > 0
        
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
            cuisine = restaurant.cuisine.lower()
            
            # Define cuisine-specific descriptions
            cuisine_descriptions = {
                'burmese': [
                    f"Traditional {restaurant.cuisine} curry",
                    f"Burmese tea leaf salad",
                    f"Mohinga (fish noodle soup)",
                    f"Shan noodles with chicken"
                ],
                'chinese': [
                    f"Stir-fried vegetables with tofu",
                    f"Sweet and sour chicken",
                    f"Steamed dumplings",
                    f"Kung pao chicken"
                ],
                'italian': [
                    f"Homemade pasta with tomato sauce",
                    f"Margherita pizza",
                    f"Risotto with mushrooms",
                    f"Tiramisu dessert"
                ],
                'thai': [
                    f"Pad Thai noodles",
                    f"Green curry with vegetables",
                    f"Tom Yum soup",
                    f"Mango sticky rice"
                ],
                'indian': [
                    f"Butter chicken curry",
                    f"Vegetable biryani",
                    f"Garlic naan bread",
                    f"Masala dosa"
                ]
            }
            
            # Get descriptions for this cuisine or use generic ones
            if any(c in cuisine for c in cuisine_descriptions.keys()):
                for key in cuisine_descriptions.keys():
                    if key in cuisine:
                        descriptions = cuisine_descriptions[key]
                        break
            else:
                descriptions = [
                    f"Signature dish at {restaurant.name}",
                    f"Popular {restaurant.cuisine} appetizer",
                    f"Traditional {restaurant.cuisine} main course",
                    f"Special {restaurant.cuisine} dessert"
                ]
            
            # Create 4 cuisine images
            for i, description in enumerate(descriptions, 1):
                # Create a simple text-based image
                try:
                    # Create a blank image with a colored background
                    img = Image.new('RGB', (300, 200), color=(240, 240, 240))
                    d = ImageDraw.Draw(img)
                    
                    # Add a colored rectangle at the top
                    d.rectangle([(0, 0), (300, 50)], fill=(52, 152, 219))
                    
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
                    d.rectangle([(10, 100), (290, 102)], fill=(52, 152, 219))
                    d.text((10, 120), f"{restaurant.cuisine} Cuisine", fill=(80, 80, 80), font=font)
                    
                    # Add price indicator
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
            print(f"Restaurant {restaurant.name} already has cuisine images ({len(cuisine_images)} in DB, {has_images_in_dir} in dir). Skipping.")
    
    # Commit changes
    db.session.commit()
    print("\nAll restaurants now have cuisine images.")

if __name__ == "__main__":
    setup_cuisine_images_complete() 