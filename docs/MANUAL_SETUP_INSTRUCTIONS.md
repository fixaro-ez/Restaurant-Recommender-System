# Manual Setup Instructions for Food Recognition Feature

This document provides step-by-step instructions to manually set up the food recognition feature in your Restaurant Recommender application.

## Step 1: Fix the Models

The error you're seeing is due to a circular relationship between the `Restaurant` and `CuisineImage` models. We've already fixed this in the `models.py` file by removing the duplicate relationship definition.

## Step 2: Create Required Directories

Create the following directories if they don't already exist:

```bash
mkdir -p static/cuisine_images
mkdir -p static/uploads
mkdir -p static/restaurant_images
```

## Step 3: Restart the Application

After making changes to the models and creating the directories, restart your Flask application:

```bash
python app.py
```

## Step 4: Copy Cuisine Images

For each restaurant that has cuisine images in the "Restaurants Cuisines Images" folder:

1. Create a directory for the restaurant in the static/cuisine_images folder:

   ```bash
   mkdir -p static/cuisine_images/RESTAURANT_NAME
   ```

2. Copy the cuisine images from the source folder to the static folder:
   ```bash
   copy "Restaurants Cuisines Images\RESTAURANT_NAME Cuisines\*.jpg" "static\cuisine_images\RESTAURANT_NAME\"
   ```

## Step 5: Update the Database

After copying the images, you need to update the database to include the cuisine images and dish tags. You can do this by running the following SQL commands in a database management tool or by using Python:

```python
# Example Python code to update the database
from app import app, db
from models import Restaurant, CuisineImage
import os
import re

with app.app_context():
    # Get all restaurants
    restaurants = Restaurant.query.all()

    for restaurant in restaurants:
        # Get all image files in the restaurant's static directory
        restaurant_dir = os.path.join('static', 'cuisine_images', restaurant.name)
        if os.path.exists(restaurant_dir):
            image_files = [f for f in os.listdir(restaurant_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]

            # Extract dish tags from filenames
            dish_tags = [restaurant.cuisine.lower(), restaurant.name.lower()]

            # Process each image
            for image_file in image_files:
                # Extract dish type from filename if possible
                match = re.search(r'pc-(\d+)', image_file)
                if match:
                    dish_tags.append(f"dish{match.group(1)}")

                # Check if the image is already in the database
                image_url = f"cuisine_images/{restaurant.name}/{image_file}"
                existing_image = CuisineImage.query.filter_by(restaurant_id=restaurant.id, image_url=image_url).first()

                if not existing_image:
                    # Create a description based on the image filename
                    description = f"Cuisine image for {restaurant.name}"

                    # Extract dish type from filename if possible
                    if match:
                        description = f"Dish {match.group(1)} for {restaurant.name}"

                    # Create a new cuisine image
                    cuisine_image = CuisineImage(
                        restaurant_id=restaurant.id,
                        image_url=image_url,
                        image_type='cuisine',
                        description=description
                    )

                    # Add to database
                    db.session.add(cuisine_image)
                    print(f"Added cuisine image {image_file} for {restaurant.name}")

            # Update the restaurant with dish tags
            restaurant.dish_tags = ','.join(set(dish_tags))
            db.session.add(restaurant)
            print(f"Updated restaurant {restaurant.name} with dish tags: {restaurant.dish_tags}")

    # Commit changes
    db.session.commit()
    print("Database update completed.")
```

## Step 6: Test the Food Recognition Feature

After completing the setup, test the food recognition feature:

1. Log in to your account
2. Click on "Food Image Recognition" in the navigation menu (under Recommendations)
3. Upload a food image
4. The system should analyze the image and recommend restaurants that serve similar dishes

## Troubleshooting

If you encounter issues:

1. Check the Flask application logs for error messages
2. Verify that the cuisine images are properly copied to the static directory
3. Ensure that the CuisineImage records are created in the database
4. Make sure the dish_tags column is added to the Restaurant table

If you're still having issues, you may need to recreate the database from scratch:

1. Delete the existing database file (instance/restaurant_recommender.db)
2. Restart the application to create a new database with the updated schema
3. Run the seed script to populate the database with restaurants
4. Follow the steps above to add cuisine images and dish tags
