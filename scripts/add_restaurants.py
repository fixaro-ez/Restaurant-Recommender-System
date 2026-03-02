import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import db, Restaurant
from app import app

# List of restaurants to add with coordinates for Yangon
restaurants = [
    ('Rangoon Tea House', 'Burmese, Tea House', 3, 'Various locations in Yangon', 16.7758, 96.1651, 'Modern take on traditional Burmese cuisine.'),
    ('999 Shan Noodle Shop', 'Shan', 2, 'Various locations in Yangon', 16.7850, 96.1607, 'Popular for its Shan-style noodles.'),
    ('Feel Myanmar Food', 'Burmese', 2, 'Various locations in Yangon', 16.7982, 96.1500, 'Wide variety of authentic Burmese dishes.'),
    ('Shwe Sa Bwe restaurant', 'European, Myanmar fusion', 4, '202 Natmauk Road, Yangon', 16.8120, 96.1580, 'Fine dining, training restaurant.'),
    ('Mandalay Restaurant at Governor\'s Residence, A Belmond Hotel', 'Burmese, International', 5, '35 Taw Win Road, Yangon', 16.8056, 96.1392, 'Elegant dining experience in a colonial setting.'),
    ('Gekko', 'Asian, Japanese', 4, '535 Merchant St, Yangon', 16.7723, 96.1617, 'Stylish atmosphere, Japanese cuisine.'),
    ('L\'opera italian restaurant', 'Italian', 4, '62 D, U Tun Nyein St, Yangon', 16.8270, 96.1278, 'Authentic Italian cuisine.'),
    ('Monsoon Restaurant', 'Southeast Asian', 3, '85-87 Thein Phyu Rd, Yangon', 16.7792, 96.1683, 'Variety of dishes from across the region.'),
    ('Min Lan Seafood Restaurant', 'Seafood', 3, 'Various locations in Yangon', 16.7690, 96.1700, 'Fresh seafood, Rakhine-style dishes.'),
    ('Nilar Biryani & Cold Drink', 'Indian', 2, 'Various locations in Yangon', 16.7830, 96.1550, 'Biryani.'),
    ('Shan Yoe Yar', 'Shan', 3, 'Various locations in Yangon', 16.7900, 96.1620, 'Traditional Shan cuisine.'),
    ('Aung Mingalar Shan Noodles Restaurant', 'Shan', 2, 'Various locations in Yangon', 16.7950, 96.1580, 'Shan noodle dishes.'),
    ('Aung Thu Kha Traditional Myanmar Food House', 'Burmese', 2, 'Various locations in Yangon', 16.8000, 96.1530, 'Authentic Burmese food.'),
    ('Golden Duck Restaurant', 'Chinese', 3, 'Various locations in Yangon', 16.7780, 96.1640, 'Chinese cuisine, especially duck dishes.'),
    ('Padonmar Restaurant', 'Burmese', 4, '105/107 Kha Yae Bin Road, Yangon', 16.8180, 96.1350, 'Traditional Burmese dishes in an elegant setting.'),
    ('House of Memories Restaurant', 'Burmese', 4, '290 U Wizara Rd, Yangon', 16.8230, 96.1420, 'Historical setting, traditional Burmese food.'),
    ('Taing Yin Thar Restaurant', 'Burmese (Ethnic varieties)', 3, 'Various locations in Yangon', 16.7870, 96.1570, 'Dishes from various ethnic groups of Myanmar.'),
    ('Green Gallery', 'Thai', 3, 'Various locations in Yangon', 16.7920, 96.1590, 'Authentic thai food.'),
    ('Spice Brasserie (PARKROYAL Yangon)', 'Asian, International', 4, '33 Alan Pya Phaya Road, Yangon', 16.7760, 96.1630, 'Buffet and à la carte options.'),
    ('Si Chuan Dou Hua Restaurant (PARKROYAL Yangon)', 'Chinese (Sichuan)', 4, '33 Alan Pya Phaya Road, Yangon', 16.7760, 96.1630, 'Sichuan cuisine.')
]

# Function to add restaurants to the database
def add_restaurants():
    with app.app_context():
        # Check if restaurants already exist to avoid duplicates
        existing_count = Restaurant.query.count()
        if existing_count > 0:
            print(f"Database already contains {existing_count} restaurants.")
            choice = input("Do you want to add more restaurants anyway? (y/n): ")
            if choice.lower() != 'y':
                print("Operation cancelled.")
                return
        
        # Add each restaurant to the database
        for restaurant_data in restaurants:
            name, cuisine, price, location, lat, lon, profile = restaurant_data
            
            # Create a new restaurant object
            restaurant = Restaurant(
                name=name,
                cuisine=cuisine,
                price=price,
                location=location,
                latitude=lat,
                longitude=lon,
                profile=profile
            )
            
            # Add to the database
            db.session.add(restaurant)
        
        # Commit all changes
        db.session.commit()
        print(f"Successfully added {len(restaurants)} restaurants to the database.")

if __name__ == "__main__":
    add_restaurants() 