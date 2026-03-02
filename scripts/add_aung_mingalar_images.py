import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import requests
from PIL import Image, ImageDraw, ImageFont
import io

def add_aung_mingalar_images():
    """Manually add cuisine images for Aung Mingalar Shan Noodle Restaurant"""
    with app.app_context():
        print("Adding cuisine images for Aung Mingalar Shan Noodle Restaurant...")
        
        # Find the restaurant
        restaurant_name = "Aung Mingalar Shan Noodle Restaurant"
        restaurant = Restaurant.query.filter_by(name=restaurant_name).first()
        
        if not restaurant:
            print(f"Restaurant '{restaurant_name}' not found in the database.")
            return
        
        print(f"Found restaurant: {restaurant.name} (ID: {restaurant.id})")
        
        # Check if restaurant already has cuisine images
        existing_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
        if existing_images:
            print(f"Restaurant already has {len(existing_images)} cuisine images. Do you want to add more? (y/n)")
            response = input().lower()
            if response != 'y':
                print("Exiting without adding images.")
                return
        
        # Create restaurant-specific directory if it doesn't exist
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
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
        
        for i, description in enumerate(image_descriptions, 1):
            # Try to get a cuisine image from Unsplash
            try:
                # Use specific search terms for Shan noodles
                search_term = "shan+noodles" if i % 2 == 0 else "burmese+food"
                image_url = f"https://source.unsplash.com/300x200/?{search_term}"
                response = requests.get(image_url, stream=True)
                if response.status_code == 200:
                    # Save the image
                    image_filename = f"shan-noodle-{i}.jpg"
                    image_path = os.path.join(restaurant_dir, image_filename)
                    with open(image_path, 'wb') as f:
                        response.raw.decode_content = True
                        f.write(response.content)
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
                    d.text((20, 110), description, fill=(100, 100, 100), font=font)
                    
                    # Save the image
                    image_filename = f"shan-noodle-{i}.jpg"
                    image_path = os.path.join(restaurant_dir, image_filename)
                    img.save(image_path)
                    print(f"Created text placeholder image {i} for {restaurant.name}")
                    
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
                except Exception as e2:
                    print(f"Error creating text placeholder image {i} for {restaurant.name}: {e2}")
        
        # Commit changes
        db.session.commit()
        print(f"Added {len(image_descriptions)} cuisine images for {restaurant.name}.")

if __name__ == "__main__":
    add_aung_mingalar_images() 