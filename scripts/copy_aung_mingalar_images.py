import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os
import shutil
import glob

def copy_aung_mingalar_images():
    """Copy cuisine images for Aung Mingalar Shan Noodle Restaurant"""
    print("Copying cuisine images for Aung Mingalar Shan Noodle Restaurant...")
    
    # Restaurant name
    restaurant_name = "Aung Mingalar Shan Noodle Restaurant"
    
    # Possible folder name variations
    possible_folders = [
        "Aung Mingalar Shan Noodle Restaurant Cuisines",
        "Aung Mingalar Shan Noodles Restaurant Cuisines",  # Note the 's' in 'Noodles'
        "Aung Mingalar Shan Noodle Cuisines",
        "Aung Mingalar Cuisines",
        "Aung Mingalar Shan Noodles Cuisines"
    ]
    
    # Source directory base
    source_base = "Restaurants Cuisines Images"
    
    # Target directory
    target_dir = os.path.join("static", "cuisine_images", restaurant_name)
    
    # Create target directory if it doesn't exist
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        print(f"Created directory: {target_dir}")
    
    # Check each possible folder
    found = False
    for folder in possible_folders:
        source_path = os.path.join(source_base, folder)
        if os.path.exists(source_path):
            print(f"Found source folder: {source_path}")
            found = True
            
            # Get all image files in the folder
            image_files = []
            for ext in ['*.jpg', '*.jpeg', '*.png', '*.gif']:
                image_files.extend(glob.glob(os.path.join(source_path, ext)))
            
            print(f"Found {len(image_files)} images in {source_path}")
            
            # Copy each image file
            for source_file in image_files:
                filename = os.path.basename(source_file)
                target_file = os.path.join(target_dir, filename)
                
                # Only copy if the file doesn't exist or is different
                if not os.path.exists(target_file) or os.path.getsize(source_file) != os.path.getsize(target_file):
                    try:
                        shutil.copy2(source_file, target_file)
                        print(f"Copied: {filename} to {target_dir}")
                    except Exception as e:
                        print(f"Error copying {filename}: {e}")
                else:
                    print(f"File already exists and is identical: {target_file}")
            
            break
    
    if not found:
        print("Could not find any matching folder for Aung Mingalar Shan Noodle Restaurant")
        
        # List all folders in the source directory to help identify the correct one
        try:
            all_folders = [f for f in os.listdir(source_base) if os.path.isdir(os.path.join(source_base, f))]
            print(f"Available folders in {source_base}:")
            for folder in all_folders:
                if "aung" in folder.lower() or "mingalar" in folder.lower() or "shan" in folder.lower():
                    print(f"  - {folder} (possible match)")
                else:
                    print(f"  - {folder}")
        except Exception as e:
            print(f"Error listing directories in {source_base}: {e}")
    
    print("Image copying completed.")

if __name__ == "__main__":
    copy_aung_mingalar_images() 