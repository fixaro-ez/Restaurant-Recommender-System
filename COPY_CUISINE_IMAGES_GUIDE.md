# Guide to Copy Cuisine Images

This guide provides step-by-step instructions to manually copy cuisine images from the "Restaurants Cuisines Images" folder to the static/cuisine_images folder.

## Step 1: Create Required Directories

First, make sure the necessary directories exist:

```bash
mkdir -p static/cuisine_images
```

## Step 2: Copy Cuisine Images for Each Restaurant

For each restaurant that has cuisine images in the "Restaurants Cuisines Images" folder:

1. Create a directory for the restaurant in the static/cuisine_images folder:

   ```bash
   mkdir -p static/cuisine_images/RESTAURANT_NAME
   ```

2. Copy the cuisine images from the source folder to the static folder:

   ```bash
   # For Windows:
   xcopy /Y "Restaurants Cuisines Images\RESTAURANT_NAME Cuisines\*.jpg" "static\cuisine_images\RESTAURANT_NAME\"

   # For macOS/Linux:
   cp "Restaurants Cuisines Images/RESTAURANT_NAME Cuisines/"*.jpg "static/cuisine_images/RESTAURANT_NAME/"
   ```

## Step 3: Example Commands for Specific Restaurants

Here are example commands for some of the restaurants:

### Kaung Thant Restaurant

```bash
mkdir -p static/cuisine_images/Kaung Thant Restaurant
xcopy /Y "Restaurants Cuisines Images\Kaung Thant Restaurant Cuisines\*.jpg" "static\cuisine_images\Kaung Thant Restaurant\"
```

### Aung Thu Kha Traditional Myanmar Food House

```bash
mkdir -p "static/cuisine_images/Aung Thu Kha Traditional Myanmar Food House"
xcopy /Y "Restaurants Cuisines Images\Aung Thu Kha Traditional Myanmar Food House Cuisines\*.jpg" "static\cuisine_images\Aung Thu Kha Traditional Myanmar Food House\"
```

### Gekko

```bash
mkdir -p static/cuisine_images/Gekko
xcopy /Y "Restaurants Cuisines Images\Gekko Cuisines\*.jpg" "static\cuisine_images\Gekko\"
```

### Golden Duck Restaurant

```bash
mkdir -p "static/cuisine_images/Golden Duck Restaurant"
xcopy /Y "Restaurants Cuisines Images\Golden Duck Restaurant Cuisines\*.jpg" "static\cuisine_images\Golden Duck Restaurant\"
```

### Green Gallery

```bash
mkdir -p "static/cuisine_images/Green Gallery"
xcopy /Y "Restaurants Cuisines Images\Green Gallery Cuisines\*.jpg" "static\cuisine_images\Green Gallery\"
```

### House of Memories Restaurant

```bash
mkdir -p "static/cuisine_images/House of Memories Restaurant"
xcopy /Y "Restaurants Cuisines Images\House of Memories Restaurant Cuisines\*.jpg" "static\cuisine_images\House of Memories Restaurant\"
```

### L'opera italian restaurant

```bash
mkdir -p "static/cuisine_images/L'opera italian restaurant"
xcopy /Y "Restaurants Cuisines Images\L'opera italian restaurant Cuisines\*.jpg" "static\cuisine_images\L'opera italian restaurant\"
```

## Step 4: Update the Database

After copying the images, run the update_all_cuisine_images.py script to update the database:

```bash
python update_all_cuisine_images.py
```

## Step 5: Restart the Application

After copying all images and updating the database, restart your Flask application:

```bash
python app.py
```

## Troubleshooting

If you encounter any issues:

1. Make sure the source directory "Restaurants Cuisines Images" exists and contains restaurant folders
2. Check if the restaurant folders have the correct naming format (e.g., "Restaurant Name Cuisines")
3. Verify that the cuisine images are in the correct format (JPG, JPEG, PNG, or GIF)
4. Ensure that you have write permissions for the static/cuisine_images directory
