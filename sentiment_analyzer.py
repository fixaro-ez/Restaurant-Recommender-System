from textblob import TextBlob
import re

# Try to import NLTK's VADER if available
try:
    import nltk
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    nltk.download('vader_lexicon', quiet=True)
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False

def preprocess_text(text):
    """Clean and preprocess review text"""
    if not text:
        return ""
    # Convert to lowercase
    text = text.lower()
    # Remove special characters and digits
    text = re.sub(r'[^\w\s]', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def analyze_sentiment_textblob(text):
    """
    Analyze the sentiment of the review text using TextBlob and return a rating from 1-5.
    
    Args:
        text (str): The review text to analyze
        
    Returns:
        int: A rating from 1 to 5 based on sentiment analysis
    """
    # Preprocess the text
    processed_text = preprocess_text(text)
    
    # Get sentiment polarity (-1 to 1) from TextBlob
    analysis = TextBlob(processed_text)
    polarity = analysis.sentiment.polarity
    
    # Map polarity to rating (1-5)
    if polarity < -0.6:
        return 1
    elif polarity < -0.2:
        return 2
    elif polarity < 0.2:
        return 3
    elif polarity < 0.6:
        return 4
    else:
        return 5

def analyze_sentiment_vader(text):
    """
    Analyze the sentiment of the review text using NLTK's VADER and return a rating from 1-5.
    
    Args:
        text (str): The review text to analyze
        
    Returns:
        int: A rating from 1 to 5 based on sentiment analysis
    """
    if not VADER_AVAILABLE:
        raise ImportError("NLTK's VADER is not available. Please install it with: pip install nltk")
    
    # Initialize VADER
    sid = SentimentIntensityAnalyzer()
    
    # Get sentiment scores
    scores = sid.polarity_scores(text)
    
    # Extract compound score (-1 to 1)
    compound = scores['compound']
    
    # Map compound score to rating (1-5)
    if compound < -0.6:
        return 1
    elif compound < -0.2:
        return 2
    elif compound < 0.2:
        return 3
    elif compound < 0.6:
        return 4
    else:
        return 5

def analyze_sentiment(text, method='textblob'):
    """
    Analyze the sentiment of the review text and return a rating from 1-5.
    
    Args:
        text (str): The review text to analyze
        method (str): The sentiment analysis method to use ('textblob' or 'vader')
        
    Returns:
        int: A rating from 1 to 5 based on sentiment analysis
    """
    if method == 'vader' and VADER_AVAILABLE:
        return analyze_sentiment_vader(text)
    else:
        return analyze_sentiment_textblob(text)

# Example usage
if __name__ == "__main__":
    # Example reviews with different sentiment levels
    reviews = [
        "This restaurant was absolutely terrible. The food was cold, the service was rude, and the prices were outrageous. I would never go back.",
        "The food was mediocre at best. Service was slow and the ambiance was nothing special. Somewhat disappointed.",
        "It was an okay experience. The food was decent, but nothing memorable. Service was average.",
        "I really enjoyed my meal here. The food was delicious and the staff was friendly. Good atmosphere too.",
        "Absolutely amazing experience! The best meal I've had in years. Exceptional service, incredible flavors, and beautiful presentation. Highly recommend!"
    ]
    
    print("TextBlob Sentiment Analysis:")
    print("-" * 50)
    for review in reviews:
        rating = analyze_sentiment(review, method='textblob')
        print(f"Rating: {rating}/5 - {review[:50]}...")
    
    if VADER_AVAILABLE:
        print("\nVADER Sentiment Analysis:")
        print("-" * 50)
        for review in reviews:
            rating = analyze_sentiment(review, method='vader')
            print(f"Rating: {rating}/5 - {review[:50]}...") 