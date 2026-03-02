import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import time
import random

def geocode_location(location):
    """Convert address to latitude and longitude"""
    try:
        geolocator = Nominatim(user_agent="restaurant_recommender")
        location_data = geolocator.geocode(location, timeout=10)
        if location_data:
            return location_data.latitude, location_data.longitude
        return None, None
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"Error geocoding {location}: {e}")
        return None, None

def seed_restaurants():
    """Add sample restaurants to the database"""
    with app.app_context():
        # Check if restaurants already exist
        if Restaurant.query.count() > 0:
            print("Restaurants already exist in the database. Skipping seeding.")
            return
        
        # Sample restaurants with actual image paths
        restaurants = [
            {
                'name': 'Kaung Thant Restaurant',
                'cuisine': 'Burmese',
                'price': 3,
                'location': 'Near Hlaing Township, Yangon',
                'profile': 'Popular local Burmese restaurant.',
                'image_url': 'restaurant_images/Kaung Thant Restaurant.jpg'
            },
            {
                'name': 'Aung Mingalar Shan Noodles Restaurant',
                'cuisine': 'Myanmar',
                'price': 2,
                'location': 'Yangon, Myanmar',
                'profile': 'Specializing in Shan cuisine with a focus on traditional noodle dishes.',
                'image_url': 'restaurant_images/Aung Mingalar Shan Noodles Restauran.jpg'
            },
            {
                'name': 'Aung Thu Kha Traditional Myanmar Food House',
                'cuisine': 'Myanmar',
                'price': 2,
                'location': 'Yangon, Myanmar',
                'profile': 'Traditional Myanmar cuisine in a homely setting.',
                'image_url': 'restaurant_images/Aung Thu Kha Traditional Myanmar Food House.jpg'
            },
            {
                'name': 'Gekko',
                'cuisine': 'Japanese',
                'price': 4,
                'location': 'Yangon, Myanmar',
                'profile': 'Modern Japanese cuisine with a stylish atmosphere.',
                'image_url': 'restaurant_images/Gekko.jpg'
            },
            {
                'name': 'Golden Duck Restaurant',
                'cuisine': 'Chinese',
                'price': 3,
                'location': 'Yangon, Myanmar',
                'profile': 'Specializing in Chinese cuisine with a focus on duck dishes.',
                'image_url': 'restaurant_images/Golden Duck Restaurant.jpg'
            },
            {
                'name': 'Green Gallery',
                'cuisine': 'Thai',
                'price': 3,
                'location': 'Yangon, Myanmar',
                'profile': 'Thai cuisine in a beautiful garden setting.',
                'image_url': 'restaurant_images/Green Gallery.jpg'
            },
            {
                'name': 'House of Memories Restaurant',
                'cuisine': 'Myanmar',
                'price': 3,
                'location': 'Yangon, Myanmar',
                'profile': 'Historic venue serving traditional Myanmar dishes.',
                'image_url': 'restaurant_images/House of Memories Restaurant.jpg'
            },
            {
                'name': "L'opera italian restaurant",
                'cuisine': 'Italian',
                'price': 4,
                'location': 'Yangon, Myanmar',
                'profile': 'Fine Italian dining in an elegant setting.',
                'image_url': "restaurant_images/L'opera italian restaurant.jpg"
            },
            {
                'name': 'Mandalay Restaurant at Governor\'s Residence',
                'cuisine': 'Myanmar',
                'price': 5,
                'location': 'Yangon, Myanmar',
                'profile': 'Luxury dining experience with traditional Myanmar flavors.',
                'image_url': 'restaurant_images/Mandalay Restaurant at Governor\'s Residence, A Belmond Hotel.jpg'
            },
            {
                'name': 'Min Lan Seafood Restaurant',
                'cuisine': 'Seafood',
                'price': 3,
                'location': 'Yangon, Myanmar',
                'profile': 'Fresh seafood prepared in local style.',
                'image_url': 'restaurant_images/Min Lan Seafood Restaurant.jpg'
            },
            {
                'name': 'Monsoon Restaurant',
                'cuisine': 'Asian Fusion',
                'price': 4,
                'location': 'Yangon, Myanmar',
                'profile': 'Contemporary Asian cuisine in a colonial setting.',
                'image_url': 'restaurant_images/Monsoon Restaurant.jpg'
            },
            {
                'name': 'Nilar Biryani & Cold Drink',
                'cuisine': 'Indian',
                'price': 2,
                'location': 'Yangon, Myanmar',
                'profile': 'Famous for authentic biryani and Indian dishes.',
                'image_url': 'restaurant_images/Nilar Biryani & Cold Drink.jpg'
            },
            {
                'name': 'Padonmar Restaurant',
                'cuisine': 'Myanmar',
                'price': 3,
                'location': 'Yangon, Myanmar',
                'profile': 'Traditional Myanmar cuisine in a heritage building.',
                'image_url': 'restaurant_images/Padonmar Restaurant.jpg'
            },
            {
                'name': 'Rangoon Tea House',
                'cuisine': 'Myanmar',
                'price': 3,
                'location': 'Yangon, Myanmar',
                'profile': 'Modern take on traditional Myanmar tea culture and cuisine.',
                'image_url': 'restaurant_images/Rangoon Tea House.jpg'
            },
            {
                'name': 'Si Chuan Dou Hua Restaurant',
                'cuisine': 'Chinese',
                'price': 4,
                'location': 'Yangon, Myanmar',
                'profile': 'Authentic Sichuan cuisine in an upscale setting.',
                'image_url': 'restaurant_images/Si Chuan Dou Hua Restaurant (PARKROYAL Yangon).jpg'
            }
        ]
        
        # Add restaurants to database
        print("Seeding restaurants...")
        for restaurant_data in restaurants:
            # Create restaurant
            restaurant = Restaurant(
                name=restaurant_data['name'],
                cuisine=restaurant_data['cuisine'],
                price=restaurant_data['price'],
                location=restaurant_data['location'],
                profile=restaurant_data['profile'],
                image_url=restaurant_data['image_url']
            )
            
            db.session.add(restaurant)
            print(f"Added {restaurant.name}")
            
            # Commit after each restaurant
            db.session.commit()
        
        print(f"Added {len(restaurants)} restaurants to the database.")

def update_restaurant_coordinates():
    """Update coordinates for existing restaurants"""
    with app.app_context():
        restaurants = Restaurant.query.all()
        updated_count = 0
        
        # Dictionary of restaurant names and their coordinates
        restaurant_coordinates = {
            'Aung Mingalar Shan Noodles Restaurant': (16.846851547740954, 96.19416474506897),
            'Kaung Thant Restaurant': (16.85405719590897, 96.13876700851495),
            'Aung Thu Kha Traditional Myanmar Food House': (16.80537552523029, 96.14601833810713),
            'Gekko': (16.81269796492929, 96.14726178152694),
            'Golden Duck Restaurant': (16.86726325304335, 96.14247853735084),
            'Green Gallery': (16.77346813929668, 96.17209443734845),
            'House of Memories Restaurant': (16.80882463622011, 96.14035255084282),
            "L'opera italian restaurant": (16.8453930235789, 96.15188769502129),
            "Mandalay Restaurant at Governor's Residence": (16.78893372357665, 96.13964270739409),
            'Min Lan Seafood Restaurant': (16.854137815909375, 96.13944027116447),
            'Monsoon Restaurant': (16.80654347798538, 96.14687543734927),
            'Nilar Biryani & Cold Drink': (16.82, 96.15),  # Using approximate coordinates as it has multiple outlets
            'Padonmar Restaurant': (16.78947985089935, 96.13659574551873),
            'Rangoon Tea House': (16.818641874092446, 96.13065338212688),
            'Si Chuan Dou Hua Restaurant': (16.783308455831463, 96.1583851661842)
        }
        
        print("Updating restaurant coordinates...")
        
        for restaurant in restaurants:
            # Check if we have coordinates for this restaurant
            if restaurant.name in restaurant_coordinates:
                lat, lon = restaurant_coordinates[restaurant.name]
                restaurant.latitude = lat
                restaurant.longitude = lon
                updated_count += 1
            else:
                print(f"No coordinates found for {restaurant.name}")
        
        if updated_count > 0:
            db.session.commit()
            print(f"Updated coordinates for {updated_count} restaurants.")
        else:
            print("No restaurants needed coordinate updates.")

if __name__ == "__main__":
    seed_restaurants()
    # Update coordinates for all restaurants
    update_restaurant_coordinates() 