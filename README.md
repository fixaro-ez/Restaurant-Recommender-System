# Restaurant Recommender System

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Flask web application that combines machine learning and natural language processing to provide personalized restaurant recommendations, automatic review sentiment analysis, and dish-based restaurant discovery.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

## Overview

The **Restaurant Recommender System** helps users discover restaurants in Myanmar through three core capabilities:

- **Collaborative Filtering**: Recommends restaurants using TF-IDF vectorization and cosine similarity on review text, weighted by user ratings.
- **Sentiment Analysis**: Automatically generates 1-5 star ratings from review text using NLP (TextBlob / VADER).
- **Dish-Based Discovery**: Matches uploaded food images to restaurant dish tags for menu-based search.

## Features

### User Management
- Secure registration and login with session-based authentication
- User preferences for cuisine type, price range, location, and search radius

### Recommendations
- **Content-Based**: TF-IDF on restaurant profiles and reviews with cosine similarity
- **Collaborative**: User-based collaborative filtering weighted by individual ratings
- **Location-Based**: Geodesic distance filtering via Geopy with price and cuisine filters
- **Popular**: Trending restaurants ranked by review count and average rating

### Sentiment Analysis
- Dual backend support: TextBlob (default) and NLTK VADER
- Automatic star rating assignment from review text
- Threshold-based polarity-to-rating mapping (1-5 scale)
- CLI interface for standalone use (`scripts/analyze_review.py`)

### Food Recognition
- Upload food images to find restaurants serving similar dishes
- Filename-based matching against restaurant dish tags
- Fallback to restaurants with cuisine image galleries when no direct match

### UI
- Jinja2 templated responsive web interface
- Restaurant carousel with cuisine image galleries
- Paginated restaurant listing with cuisine and price filters
- Interactive location-based search

## Tech Stack

| Layer       | Technology                                           |
|------------|------------------------------------------------------|
| Backend    | Python, Flask 2.3.3                                  |
| Database   | SQLite, SQLAlchemy (Flask-SQLAlchemy)                |
| ML/NLP     | scikit-learn, TextBlob, NLTK (VADER), NumPy, Pandas |
| Geospatial | Geopy (Nominatim)                                    |
| Frontend   | HTML5, CSS3, JavaScript, Jinja2 Templates            |
| Sessions   | Flask-Session (filesystem)                            |

## Project Structure

```
Restaurant-Recommender-System/
├── app.py                         # Flask application entry point (all routes)
├── models.py                      # SQLAlchemy models (User, Restaurant, Review, CuisineImage)
├── recommender.py                 # TF-IDF + cosine similarity recommendation engine
├── sentiment_analyzer.py          # TextBlob / VADER sentiment analysis module
│
├── templates/                     # Jinja2 HTML templates
│   ├── base.html                  # Base layout and navigation
│   ├── index.html                 # Homepage with random restaurant showcase
│   ├── register.html / login.html # Authentication pages
│   ├── dashboard.html             # User dashboard with reviews and recommendations
│   ├── profile.html               # User profile view
│   ├── preferences.html           # User preference settings
│   ├── recommendations.html       # Browse all restaurants and top-rated list
│   ├── location_recommendations.html  # Location-based search results
│   ├── price_recommendations.html     # Price-filtered recommendations
│   ├── food_recognition.html      # Food image upload form
│   ├── food_recognition_results.html  # Image search results
│   ├── cuisine_carousel.html      # Reusable cuisine image carousel component
│   └── restaurants/
│       ├── list.html              # Paginated restaurant listing with filters
│       ├── profile.html           # Restaurant detail page (reviews, images, similar)
│       └── review_form.html       # Add/edit review form
│
├── tests/                         # Unit and integration tests
│   ├── test_auth.py               # Authentication flow tests
│   ├── test_sentiment.py          # Sentiment analysis integration tests
│   └── test_sentiment_analyzer.py # Comprehensive sentiment accuracy tests
│
├── scripts/                       # Utility and setup scripts
│   ├── seed_restaurants.py        # Database seeding with 15 Yangon restaurants
│   ├── seed_cuisine_images.py     # Cuisine image record seeding
│   ├── create_directories.py      # Directory structure setup
│   ├── setup_food_recognition.py  # Food recognition feature setup
│   ├── analyze_review.py          # CLI sentiment analysis tool
│   ├── demo.py                    # Sample data and demo queries
│   └── ...
│
├── docs/                          # Supplementary documentation
│   ├── README_SENTIMENT.md        # Sentiment analyzer deep dive
│   ├── README_FOOD_RECOGNITION.md # Food recognition feature guide
│   ├── MANUAL_SETUP_INSTRUCTIONS.md    # Manual setup walkthrough
│   └── COPY_CUISINE_IMAGES_GUIDE.md    # Image copying reference
│
├── requirements.txt               # Python dependencies
├── LICENSE                        # MIT License
└── .gitignore
```

## Installation

### Prerequisites
- Python 3.x
- Git

### Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/fixaro-ez/Restaurant-Recommender-System.git
   cd Restaurant-Recommender-System
   ```

2. **Create a virtual environment** (recommended)

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database and resources**

   ```bash
   python scripts/create_directories.py
   python scripts/seed_restaurants.py
   ```

## Usage

1. **Start the application**

   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to `http://127.0.0.1:5000/`

3. **Explore the features**
   - Register an account or log in
   - Browse restaurants from the dashboard
   - Leave a review — the system auto-generates a star rating
   - Search by location with price and cuisine filters
   - Upload a food image for dish-based matching
   - Set your preferences for personalized recommendations

### Running Tests

```bash
python -m pytest tests/
```

## Documentation

Detailed documentation for specific features is available in the [`docs/`](docs/) directory:

| Document | Description |
|----------|-------------|
| [`README_SENTIMENT.md`](docs/README_SENTIMENT.md) | Sentiment analyzer usage, rating mapping thresholds, CLI interface, and limitations |
| [`README_FOOD_RECOGNITION.md`](docs/README_FOOD_RECOGNITION.md) | Food recognition feature setup, database schema, and future improvement ideas |
| [`MANUAL_SETUP_INSTRUCTIONS.md`](docs/MANUAL_SETUP_INSTRUCTIONS.md) | Step-by-step manual setup for food recognition with troubleshooting |
| [`COPY_CUISINE_IMAGES_GUIDE.md`](docs/COPY_CUISINE_IMAGES_GUIDE.md) | Commands for copying cuisine images from source folders to static assets |

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
