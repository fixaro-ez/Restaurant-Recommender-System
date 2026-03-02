# Food Recognition Feature Setup

This document provides instructions on how to set up and use the food recognition feature in the Restaurant Recommender application.

## Overview

The food recognition feature allows users to upload food images, and the system will recommend restaurants that serve similar dishes. This is implemented by:

1. Storing cuisine images for each restaurant in the database
2. Adding dish tags to restaurants for better matching
3. Providing a user interface for image upload and restaurant recommendations

## Setup Instructions

### 1. Database Schema Updates

The following changes have been made to the database schema:

- Added `dish_tags` column to the `Restaurant` model to store tags for food recognition
- Created a `CuisineImage` model to store cuisine images for each restaurant

### 2. Running the Setup Script

To set up the food recognition feature, run the following command:

```bash
python scripts/setup_food_recognition.py
```

This script will:

- Add the necessary columns to the database
- Copy cuisine images from the "Restaurants Cuisines Images" folder to the static directory
- Create cuisine image records in the database
- Generate dish tags for each restaurant

### 3. Manual Setup (if the script fails)

If the setup script fails, you can perform the following steps manually:

1. Create the necessary directories:

   ```bash
   mkdir -p static/cuisine_images
   mkdir -p static/uploads
   mkdir -p static/restaurant_images
   ```

2. Copy cuisine images from the "Restaurants Cuisines Images" folder to the static directory:

   ```bash
   # For each restaurant folder in "Restaurants Cuisines Images"
   mkdir -p static/cuisine_images/RESTAURANT_NAME
   cp "Restaurants Cuisines Images/RESTAURANT_NAME Cuisines"/*.jpg static/cuisine_images/RESTAURANT_NAME/
   ```

3. Restart the application to ensure all changes take effect.

## Using the Food Recognition Feature

1. Log in to your account
2. Click on "Food Image Recognition" in the navigation menu (under Recommendations)
3. Upload a food image
4. The system will analyze the image and recommend restaurants that serve similar dishes

## How It Works

The food recognition system works as follows:

1. When a user uploads a food image, it's stored in the `static/uploads/user_[user_id]` directory
2. The system compares the image filename with dish tags stored in the database
3. Restaurants with matching dish tags are recommended to the user
4. If no matches are found, the system recommends restaurants with cuisine images

## Future Improvements

In the future, the food recognition feature can be enhanced with:

1. Integration with a real AI image recognition service (e.g., Google Vision API, AWS Rekognition)
2. More sophisticated matching algorithms
3. User feedback on recognition accuracy
4. Ability to search for specific dishes across all restaurants

## Troubleshooting

If you encounter issues with the food recognition feature:

1. Ensure all required directories exist (`static/cuisine_images`, `static/uploads`, `static/restaurant_images`)
2. Check that cuisine images are properly copied to the static directory
3. Verify that the `CuisineImage` records exist in the database
4. Make sure the `dish_tags` column is added to the `Restaurant` table
