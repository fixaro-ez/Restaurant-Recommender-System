import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, db
from models import Restaurant

with app.app_context():
    restaurants = Restaurant.query.all()
    
    # Count restaurants by price
    price_counts = {}
    for r in restaurants:
        price_counts[r.price] = price_counts.get(r.price, 0) + 1
    
    print('Price distribution:', price_counts)
    
    # Print restaurant names and prices
    for r in restaurants:
        print(f"Restaurant: {r.name}, Price: {r.price}") 