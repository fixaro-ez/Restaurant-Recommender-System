import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app
from models import Restaurant

def check_restaurant_names():
    """Check the exact names of all restaurants in the database"""
    with app.app_context():
        restaurants = Restaurant.query.all()
        print(f"Found {len(restaurants)} restaurants in the database:")
        for restaurant in restaurants:
            print(f"- ID: {restaurant.id}, Name: {restaurant.name}")
        
        # Check specifically for Aung Mingalar
        aung_mingalar_restaurants = Restaurant.query.filter(Restaurant.name.like('%Aung Mingalar%')).all()
        if aung_mingalar_restaurants:
            print("\nFound restaurants with 'Aung Mingalar' in the name:")
            for restaurant in aung_mingalar_restaurants:
                print(f"- ID: {restaurant.id}, Name: {restaurant.name}")
        else:
            print("\nNo restaurants found with 'Aung Mingalar' in the name.")
        
        # Check specifically for Shan Noodle
        shan_noodle_restaurants = Restaurant.query.filter(Restaurant.name.like('%Shan Noodle%')).all()
        if shan_noodle_restaurants:
            print("\nFound restaurants with 'Shan Noodle' in the name:")
            for restaurant in shan_noodle_restaurants:
                print(f"- ID: {restaurant.id}, Name: {restaurant.name}")
        else:
            print("\nNo restaurants found with 'Shan Noodle' in the name.")

if __name__ == "__main__":
    check_restaurant_names() 