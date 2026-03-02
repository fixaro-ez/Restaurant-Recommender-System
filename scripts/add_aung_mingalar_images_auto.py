import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import requests
from PIL import Image, ImageDraw, ImageFont
import io

def add_aung_mingalar_images_auto():
    """Automatically add cuisine images for Aung Mingalar Shan Noodle Restaurant"""
    with app.app_context():
        print("Adding cuisine images for Aung Mingalar Shan Noodle Restaurant...")
        
        # Find the restaurant
        restaurant_name = "Aung Mingalar Shan Noodle Restaurant"
        restaurant = Restaurant.query.filter_by(name=restaurant_name).first()
        
        if not restaurant:
            print(f"Restaurant '{restaurant_name}' not found in the database.")
            return
        
        print(f"Found restaurant: {restaurant.name} (ID: {restaurant.id})")
        
        # Create restaurant-specific directory if it doesn't exist
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
        if not os.path.exists(cuisine_images_dir):
            os.makedirs(cuisine_images_dir)
            print(f"Created directory: {cuisine_images_dir}")
            
        restaurant_dir = os.path.join(cuisine_images_dir, restaurant.name)
        if not os.path.exists(restaurant_dir):
            os.makedirs(restaurant_dir)
            print(f"Created directory: {restaurant_dir}")
        
        # Create 4 cuisine images for Shan noodles
        image_descriptions = [
            "Traditional Shan noodles with chicken",
            "Shan tofu noodle soup",
            "Shan style rice noodles with vegetables",
            "Spicy Shan noodle salad"
        ]
        
        # Delete existing cuisine images for this restaurant
        existing_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        for img in existing_images:
            db.session.delete(img)
        print(f"Deleted {len(existing_images)} existing cuisine images for {restaurant.name}")
        
        # Create new images
        for i, description in enumerate(image_descriptions, 1):
            # Create a simple text-based image
            try:
                # Create a blank image with a gradient background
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
                d.text((10, 80), description, fill=(0, 0, 0), font=font)
                
                # Add some decorative elements
                d.rectangle([(10, 110), (290, 112)], fill=(52, 152, 219))
                d.text((10, 130), f"Myanmar Cuisine", fill=(100, 100, 100), font=font)
                d.text((10, 160), f"Image {i} of {len(image_descriptions)}", fill=(150, 150, 150), font=font)
                
                # Save the image
                image_filename = f"shan-noodle-{i}.jpg"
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
        
        # Commit changes
        db.session.commit()
        print(f"Added {len(image_descriptions)} cuisine images for {restaurant.name}.")

if __name__ == "__main__":
    add_aung_mingalar_images_auto() 