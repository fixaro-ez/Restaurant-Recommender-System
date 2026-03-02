# 🍽️ Restaurant Recommender System

A sophisticated web application built with Flask that leverages machine learning and natural language processing to provide personalized restaurant recommendations, analyze review sentiment, and recognize food dishes from images.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Contributing](#contributing)

## 📖 Overview

The **Restaurant Recommender System** is designed to help users discover great dining experiences in Myanmar. It goes beyond simple listings by incorporating:

- **Intelligent Recommendations**: Suggests restaurants based on user preferences and history.
- **Sentiment Analysis**: Automatically analyzes the tone of user reviews to determine ratings using NLP.
- **Visual Discovery**: Allows users to find restaurants by uploading images of food they crave.

## ✨ Features

- **User Authentication**: Secure user registration and login system with session management.
- **Smart Recommendations**:
  - Personalized suggestions based on cuisine and price preferences.
  - Collaborative filtering to find similar users' tastes.
- **Sentiment Analysis Module**:
  - Analyzes review text using TextBlob and VADER.
  - Automatically assigns 1-5 star ratings based on review sentiment (Positive/Negative/Neutral).
- **Food Recognition**:
  - Image upload functionality to search for restaurants serving specific dishes.
  - Matches uploaded food images with restaurant menus.
- **Interactive UI**:
  - Responsive dashboard for browsing restaurants.
  - Carousel views for cuisine exploration.
  - Location-based filtering using Geopy.

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite, SQLAlchemy
- **Machine Learning & NLP**:
  - `scikit-learn` (Recommendation algorithms)
  - `TextBlob` & `NLTK` (Sentiment Analysis)
  - `NumPy` & `Pandas` (Data processing)
- **Frontend**: HTML5, CSS3, JavaScript, Jinja2 Templates
- **Utilities**: `Geopy` (Location services), `Matplotlib` (Data visualization)

## 📂 Project Structure

```bash
restaurant-recommender/
├── app.py                      # Main Flask application entry point
├── models.py                   # Database models (User, Restaurant, Review)
├── recommender.py              # Recommendation engine logic
├── sentiment_analyzer.py       # NLP sentiment analysis logic
├── scripts/                    # Utility scripts (setup, seeding, scraping)
├── tests/                      # Unit and integration tests
├── docs/                       # Project documentation
├── static/                     # Static assets (CSS, JS, Images)
├── templates/                  # HTML Templates
│   ├── dashboard.html
│   └── ...
├── instance/                   # Database instance folder
├── requirements.txt            # Python dependencies
└── README.md                   # Main documentation
```

## 🚀 Installation

Follow these steps to set up the project locally:

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/restaurant-recommender.git
   cd restaurant-recommender
   ```

2. **Create a Virtual Environment** (Optional but recommended)
   - On Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize Database and Resources**
   Run the initial setup scripts to populate the database and organize images:
   ```bash
   python scripts/create_directories.py
   python scripts/setup_food_recognition.py
   ```
   _Note: Ensure you have the NLTK data downloaded if prompted (managed automatically in newer versions)._

## 🎮 Usage

1. **Run the Application**

   ```bash
   python app.py
   ```

2. **Access the Web Interface**
   Open your web browser and navigate to:
   `http://127.0.0.1:5000/`

3. **Explore Features**
   - **Register/Login** to save preferences.
   - Go to **Dashboard** to view top-rated restaurants.
   - Click **Food Recognition** to upload a food image and get suggestions.
   - Leave a **Review** on a restaurant page to see the sentiment analyzer in action.

## 📸 Screenshots

_(Add screenshots of your application here, e.g., the dashboard, a restaurant profile, or the upload screen)_

- **Dashboard View**: _[Image Placeholder]_
- **Restaurant Details**: _[Image Placeholder]_
- **Food Recognition**: _[Image Placeholder]_

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the project.
2. Create your feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

_Created for the Restaurant Recommender Project - March 2026_
