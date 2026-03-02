import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sentiment_analyzer import analyze_sentiment, analyze_sentiment_textblob, analyze_sentiment_vader
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def test_with_examples():
    """Test the sentiment analysis functions with various examples"""
    
    # Example reviews with different sentiment levels
    examples = [
        # Very negative reviews (expected rating: 1)
        "This was the worst dining experience of my life. The food was inedible, the service was horrible, and the prices were outrageous.",
        "Absolutely terrible. I would never go back. The food made me sick and the staff was rude.",
        "A complete disaster from start to finish. Avoid at all costs!",
        
        # Somewhat negative reviews (expected rating: 2)
        "Below average experience. The food was bland and overpriced. Service was slow.",
        "Disappointed with my visit. The restaurant was dirty and the food was mediocre at best.",
        "Not impressed. The menu was limited and what we ordered wasn't very good.",
        
        # Neutral reviews (expected rating: 3)
        "It was okay. Nothing special but nothing terrible either.",
        "Average food and service. Might go back, might not.",
        "The restaurant was decent. Some dishes were good, others were just okay.",
        
        # Positive reviews (expected rating: 4)
        "I enjoyed my meal here. The food was tasty and the service was friendly.",
        "Good experience overall. The dishes were flavorful and reasonably priced.",
        "Nice place with good food. Would recommend to friends.",
        
        # Very positive reviews (expected rating: 5)
        "Absolutely amazing! The best restaurant I've been to in years. Everything was perfect!",
        "Outstanding experience from start to finish. The food was incredible and the service was impeccable.",
        "Exceptional in every way! Delicious food, wonderful atmosphere, and fantastic service. Can't wait to go back!"
    ]
    
    # Expected ratings (manually assigned based on sentiment)
    expected_ratings = [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5]
    
    # Analyze sentiment using TextBlob
    textblob_ratings = [analyze_sentiment_textblob(review) for review in examples]
    
    # Try to analyze sentiment using VADER if available
    try:
        vader_ratings = [analyze_sentiment_vader(review) for review in examples]
        vader_available = True
    except ImportError:
        vader_ratings = [0] * len(examples)
        vader_available = False
    
    # Create a DataFrame to display results
    results = pd.DataFrame({
        'Review': examples,
        'Expected Rating': expected_ratings,
        'TextBlob Rating': textblob_ratings
    })
    
    if vader_available:
        results['VADER Rating'] = vader_ratings
    
    # Calculate accuracy
    textblob_accuracy = sum(1 for i, j in zip(expected_ratings, textblob_ratings) if i == j) / len(expected_ratings)
    
    if vader_available:
        vader_accuracy = sum(1 for i, j in zip(expected_ratings, vader_ratings) if i == j) / len(expected_ratings)
    
    # Print results
    print("Sentiment Analysis Results:")
    print("-" * 80)
    for i, row in results.iterrows():
        print(f"Review: {row['Review'][:70]}..." if len(row['Review']) > 70 else f"Review: {row['Review']}")
        print(f"Expected Rating: {row['Expected Rating']}/5")
        print(f"TextBlob Rating: {row['TextBlob Rating']}/5")
        if vader_available:
            print(f"VADER Rating: {row['VADER Rating']}/5")
        print("-" * 80)
    
    print(f"TextBlob Accuracy: {textblob_accuracy:.2%}")
    if vader_available:
        print(f"VADER Accuracy: {vader_accuracy:.2%}")
    
    # Visualize results
    visualize_results(examples, expected_ratings, textblob_ratings, vader_ratings if vader_available else None)

def visualize_results(examples, expected_ratings, textblob_ratings, vader_ratings=None):
    """Visualize the sentiment analysis results"""
    
    # Create a figure with subplots
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Set up x-axis
    x = np.arange(len(examples))
    width = 0.25
    
    # Plot expected ratings
    ax.bar(x - width, expected_ratings, width, label='Expected Rating', color='gray')
    
    # Plot TextBlob ratings
    ax.bar(x, textblob_ratings, width, label='TextBlob Rating', color='blue')
    
    # Plot VADER ratings if available
    if vader_ratings:
        ax.bar(x + width, vader_ratings, width, label='VADER Rating', color='green')
    
    # Set up labels and title
    ax.set_ylabel('Rating (1-5)')
    ax.set_title('Sentiment Analysis Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels([f"Example {i+1}" for i in range(len(examples))], rotation=45)
    ax.legend()
    
    # Add a grid
    ax.grid(True, linestyle='--', alpha=0.7)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save the figure
    plt.savefig('sentiment_analysis_comparison.png')
    print("Visualization saved as 'sentiment_analysis_comparison.png'")

if __name__ == "__main__":
    test_with_examples() 