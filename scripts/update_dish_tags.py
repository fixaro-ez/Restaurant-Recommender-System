import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant, CuisineImage
import os
import re

def update_dish_tags():
    """Update restaurants with dish tags from cuisine images"""
    with app.app_context():
        # Get all restaurants
        restaurants = Restaurant.query.all()
        
        for restaurant in restaurants:
            # Get cuisine images for the restaurant
            cuisine_images = CuisineImage.query.filter_by(restaurant_id=restaurant.id).all()
            
            if not cuisine_images:
                print(f"No cuisine images found for restaurant {restaurant.name}. Skipping.")
                continue
            
            # Extract dish tags from image descriptions
            dish_tags = []
            
            # Add cuisine type as a tag
            dish_tags.append(restaurant.cuisine.lower())
            
            # Add restaurant name as a tag
            dish_tags.append(restaurant.name.lower())
            
            # Add tags from image descriptions
            for image in cuisine_images:
                # Extract dish type from description if possible
                if image.description:
                    # Add words from description as tags
                    words = re.findall(r'\b\w+\b', image.description.lower())
                    for word in words:
                        if len(word) > 3 and word not in ['dish', 'cuisine', 'image', 'food', 'for', 'the', 'and', 'with']:
                            dish_tags.append(word)
                
                # Extract dish type from filename if possible
                if image.image_url:
                    filename = image.image_url.split('/')[-1]
                    match = re.search(r'pc-(\d+)', filename)
                    if match:
                        dish_tags.append(f"dish{match.group(1)}")
            
            # Update the restaurant with dish tags
            restaurant.dish_tags = ','.join(set(dish_tags))
            
            # Save changes
            db.session.add(restaurant)
            print(f"Updated restaurant {restaurant.name} with dish tags: {restaurant.dish_tags}")
        
        # Commit changes
        db.session.commit()
        print("Restaurant dish tags updated successfully.")

if __name__ == "__main__":
    update_dish_tags() 