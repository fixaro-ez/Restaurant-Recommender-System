import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
from PIL import Image, ImageDraw, ImageFont
import random

def ensure_all_cuisine_images():
    """Ensure all restaurants have cuisine images"""
    with app.app_context():
        print("Ensuring all restaurants have cuisine images...")
        
        # Get all restaurants
        restaurants = Restaurant.query.all()
        print(f"Found {len(restaurants)} restaurants in the database.")
        
        # Create static/cuisine_images directory if it doesn't exist
        cuisine_images_dir = os.path.join('static', 'cuisine_images')
        if not os.path.exists(cuisine_images_dir):
            os.makedirs(cuisine_images_dir)
            print(f"Created directory: {cuisine_images_dir}")
        
        # Process each restaurant
        for restaurant in restaurants:
            print(f"\nProcessing restaurant: {restaurant.name}")
            
            # Check if restaurant has cuisine images in the database
            cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
            
            # Check if restaurant has cuisine images in the static directory
            restaurant_dir = os.path.join(cuisine_images_dir, restaurant.name)
            has_images_in_dir = os.path.exists(restaurant_dir) and len([f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]) > 0
            
            if not cuisine_images and not has_images_in_dir:
                print(f"No cuisine images found for {restaurant.name}. Adding generated images...")
                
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
                    ],
                    'japanese': [
                        f"Assorted sushi platter",
                        f"Chicken teriyaki",
                        f"Miso soup",
                        f"Tempura vegetables"
                    ],
                    'korean': [
                        f"Bibimbap with vegetables",
                        f"Korean BBQ beef",
                        f"Kimchi stew",
                        f"Japchae noodles"
                    ],
                    'vietnamese': [
                        f"Pho noodle soup",
                        f"Fresh spring rolls",
                        f"Banh mi sandwich",
                        f"Vietnamese coffee"
                    ],
                    'american': [
                        f"Classic cheeseburger",
                        f"BBQ ribs with fries",
                        f"Mac and cheese",
                        f"Apple pie dessert"
                    ],
                    'mexican': [
                        f"Beef tacos with salsa",
                        f"Chicken enchiladas",
                        f"Guacamole with tortilla chips",
                        f"Churros with chocolate sauce"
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
                        # Use different colors based on cuisine type
                        bg_colors = {
                            'burmese': (240, 230, 210),
                            'chinese': (240, 220, 220),
                            'italian': (220, 240, 220),
                            'thai': (220, 240, 230),
                            'indian': (240, 220, 200),
                            'japanese': (230, 240, 240),
                            'korean': (240, 230, 240),
                            'vietnamese': (230, 240, 220),
                            'american': (220, 220, 240),
                            'mexican': (240, 230, 220)
                        }
                        
                        header_colors = {
                            'burmese': (150, 100, 50),
                            'chinese': (180, 40, 40),
                            'italian': (40, 120, 40),
                            'thai': (40, 150, 150),
                            'indian': (180, 100, 40),
                            'japanese': (100, 150, 150),
                            'korean': (150, 100, 150),
                            'vietnamese': (100, 150, 100),
                            'american': (80, 80, 150),
                            'mexican': (180, 120, 40)
                        }
                        
                        # Get background color based on cuisine or use default
                        bg_color = (240, 240, 240)
                        header_color = (52, 152, 219)
                        
                        for key in bg_colors.keys():
                            if key in cuisine:
                                bg_color = bg_colors[key]
                                header_color = header_colors[key]
                                break
                        
                        img = Image.new('RGB', (300, 200), color=bg_color)
                        d = ImageDraw.Draw(img)
                        
                        # Add a colored rectangle at the top
                        d.rectangle([(0, 0), (300, 50)], fill=header_color)
                        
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
                        d.rectangle([(10, 100), (290, 102)], fill=header_color)
                        d.text((10, 120), f"{restaurant.cuisine} Cuisine", fill=(80, 80, 80), font=font)
                        
                        # Add price indicator
                        price_text = "$" * restaurant.price
                        d.text((10, 150), f"Price: {price_text}", fill=(100, 100, 100), font=font)
                        
                        # Add image number
                        d.text((200, 170), f"Image {i} of 4", fill=(150, 150, 150), font=font)
                        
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
                print(f"Restaurant {restaurant.name} already has cuisine images ({len(cuisine_images)} in DB, {os.path.exists(restaurant_dir)} dir exists). Skipping.")
        
        # Commit changes
        db.session.commit()
        print("\nAll restaurants now have cuisine images.")

if __name__ == "__main__":
    ensure_all_cuisine_images() 