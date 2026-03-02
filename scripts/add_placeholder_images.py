import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import shutil
import requests
from PIL import Image, ImageDraw, ImageFont
import io

def add_placeholder_images():
    """Add placeholder cuisine images for restaurants that don't have any"""
    with app.app_context():
        print("Adding placeholder cuisine images for restaurants without images...")
        
        # Get all restaurants
        restaurants = Restaurant.query.all()
        
        # Create static/cuisine_images directory if it doesn't exist
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
        if not os.path.exists(cuisine_images_dir):
            os.makedirs(cuisine_images_dir)
            print(f"Created directory: {cuisine_images_dir}")
        
        # Process each restaurant
        for restaurant in restaurants:
            print(f"Processing restaurant: {restaurant.name}")
            
            # Check if restaurant has cuisine images in the database
            cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
            
            # Check if restaurant has cuisine images in the static directory
            restaurant_dir = os.path.join(cuisine_images_dir, restaurant.name)
            has_images_in_dir = os.path.exists(restaurant_dir) and len(os.listdir(restaurant_dir)) > 0
            
            if not cuisine_images and not has_images_in_dir:
                print(f"No cuisine images found for {restaurant.name}. Adding placeholders...")
                
                # Create restaurant-specific directory if it doesn't exist
                if not os.path.exists(restaurant_dir):
                    os.makedirs(restaurant_dir)
                    print(f"Created directory: {restaurant_dir}")
                
                # Create 3 placeholder images
                for i in range(1, 4):
                    # Try to get a cuisine image from Unsplash
                    try:
                        image_url = f"https://source.unsplash.com/300x200/?{restaurant.cuisine},food"
                        response = requests.get(image_url, stream=True)
                        if response.status_code == 200:
                            # Save the image
                            image_filename = f"placeholder-{i}.jpg"
                            image_path = os.path.join(restaurant_dir, image_filename)
                            with open(image_path, 'wb') as f:
                                shutil.copyfileobj(response.raw, f)
                            print(f"Created placeholder image {i} for {restaurant.name}")
                            
                            # Add image to database
                            image_url = f"cuisine_images/{restaurant.name}/{image_filename}"
                            description = f"Cuisine sample {i} for {restaurant.name}"
                            
                            cuisine_image = CuisineImage(
                                restaurant_id=restaurant.id,
                                image_url=image_url,
                                image_type='cuisine',
                                description=description
                            )
                            
                            db.session.add(cuisine_image)
                            print(f"Added cuisine image record to database for {restaurant.name}")
                    except Exception as e:
                        print(f"Error creating placeholder image {i} for {restaurant.name}: {e}")
                        
                        # Create a simple text-based placeholder image
                        try:
                            # Create a blank image
                            img = Image.new('RGB', (300, 200), color=(240, 240, 240))
                            d = ImageDraw.Draw(img)
                            
                            # Add text
                            try:
                                font = ImageFont.truetype("arial.ttf", 20)
                            except:
                                font = ImageFont.load_default()
                            
                            d.text((20, 80), f"{restaurant.name}", fill=(0, 0, 0), font=font)
                            d.text((20, 110), f"{restaurant.cuisine} Cuisine", fill=(100, 100, 100), font=font)
                            
                            # Save the image
                            image_filename = f"placeholder-{i}.jpg"
                            image_path = os.path.join(restaurant_dir, image_filename)
                            img.save(image_path)
                            print(f"Created text placeholder image {i} for {restaurant.name}")
                            
                            # Add image to database
                            image_url = f"cuisine_images/{restaurant.name}/{image_filename}"
                            description = f"Cuisine sample {i} for {restaurant.name}"
                            
                            cuisine_image = CuisineImage(
                                restaurant_id=restaurant.id,
                                image_url=image_url,
                                image_type='cuisine',
                                description=description
                            )
                            
                            db.session.add(cuisine_image)
                            print(f"Added cuisine image record to database for {restaurant.name}")
                        except Exception as e2:
                            print(f"Error creating text placeholder image {i} for {restaurant.name}: {e2}")
            else:
                print(f"Restaurant {restaurant.name} already has cuisine images. Skipping.")
        
        # Commit changes
        db.session.commit()
        print("Placeholder images added successfully.")

if __name__ == "__main__":
    add_placeholder_images() 