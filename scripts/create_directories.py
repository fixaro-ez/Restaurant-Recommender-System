import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os

def create_directories():
    """Create the necessary directories for food recognition"""
    print("Creating directories for food recognition...")
    
    # List of directories to create
    directories = [
        'static/cuisine_images',
        'static/uploads',
        'static/restaurant_images'
    ]
    
    # Create each directory if it doesn't exist
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")
        else:
            print(f"Directory already exists: {directory}")
    
    print("Directory creation completed.")

if __name__ == "__main__":
    create_directories() 