import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import shutil
import re

def copy_all_cuisine_images():
    """Copy all cuisine images from the source folder to the static folder"""
    print("Copying all cuisine images...")
    
    # Source directory
    source_dir = "Restaurants Cuisines Images"
    
    # Target directory
    target_base_dir = os.path.join("static", "cuisine_images")
    
    # Create target directory if it doesn't exist
    if not os.path.exists(target_base_dir):
        os.makedirs(target_base_dir)
        print(f"Created directory: {target_base_dir}")
    
    # Get all restaurant folders in the source directory
    try:
        restaurant_folders = [f for f in os.listdir(source_dir) if os.path.isdir(os.path.join(source_dir, f))]
        print(f"Found {len(restaurant_folders)} restaurant folders in {source_dir}")
    except Exception as e:
        print(f"Error accessing source directory {source_dir}: {e}")
        return
    
    # Process each restaurant folder
    for restaurant_folder in restaurant_folders:
        # Extract restaurant name from folder name (remove " Cuisines" suffix)
        restaurant_name = restaurant_folder
        if restaurant_name.endswith(" Cuisines"):
            restaurant_name = restaurant_name[:-9]  # Remove " Cuisines" suffix
        
        print(f"Processing restaurant: {restaurant_name}")
        
        # Create restaurant-specific directory in target
        target_dir = os.path.join(target_base_dir, restaurant_name)
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)
            print(f"Created directory: {target_dir}")
        
        # Get all image files in the restaurant folder
        source_path = os.path.join(source_dir, restaurant_folder)
        try:
            image_files = [f for f in os.listdir(source_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
            print(f"Found {len(image_files)} images in {source_path}")
        except Exception as e:
            print(f"Error accessing restaurant folder {source_path}: {e}")
            continue
        
        # Copy each image file
        for image_file in image_files:
            source_file = os.path.join(source_path, image_file)
            target_file = os.path.join(target_dir, image_file)
            
            # Only copy if the file doesn't exist or is different
            if not os.path.exists(target_file) or os.path.getsize(source_file) != os.path.getsize(target_file):
                try:
                    shutil.copy2(source_file, target_file)
                    print(f"Copied: {image_file} to {target_dir}")
                except Exception as e:
                    print(f"Error copying {image_file}: {e}")
            else:
                print(f"File already exists and is identical: {target_file}")
    
    print("Image copying completed.")

if __name__ == "__main__":
    copy_all_cuisine_images() 