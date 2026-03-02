import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import analyze_sentiment

def test_sentiment_analysis():
    """Test the sentiment analysis function with various review texts"""
    
    # Test cases with expected ratings
    test_cases = [
        {
            "text": "This restaurant was absolutely terrible. The food was cold, the service was rude, and the prices were outrageous. I would never go back.",
            "expected_rating": 1
        },
        {
            "text": "The food was mediocre at best. Service was slow and the ambiance was nothing special. Somewhat disappointed.",
            "expected_rating": 2
        },
        {
            "text": "It was an okay experience. The food was decent, but nothing memorable. Service was average.",
            "expected_rating": 3
        },
        {
            "text": "I really enjoyed my meal here. The food was delicious and the staff was friendly. Good atmosphere too.",
            "expected_rating": 4
        },
        {
            "text": "Absolutely amazing experience! The best meal I've had in years. Exceptional service, incredible flavors, and beautiful presentation. Highly recommend!",
            "expected_rating": 5
        }
    ]
    
    # Run tests
    print("Testing sentiment analysis function:")
    print("-" * 50)
    
    for i, test in enumerate(test_cases, 1):
        text = test["text"]
        expected = test["expected_rating"]
        actual = analyze_sentiment(text)
        
        result = "PASS" if actual == expected else "FAIL"
        
        print(f"Test {i}: {result}")
        print(f"Text: {text[:50]}...")
        print(f"Expected rating: {expected}")
        print(f"Actual rating: {actual}")
        print("-" * 50)

if __name__ == "__main__":
    test_sentiment_analysis() 