#!/usr/bin/env python3
"""
Command-line interface for analyzing the sentiment of restaurant reviews.
"""

import argparse
from sentiment_analyzer import analyze_sentiment

def main():
    """Main function to run the sentiment analysis CLI"""
    
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Analyze the sentiment of a restaurant review.')
    parser.add_argument('--method', choices=['textblob', 'vader'], default='textblob',
                        help='The sentiment analysis method to use (default: textblob)')
    parser.add_argument('--review', type=str, help='The review text to analyze')
    parser.add_argument('--file', type=str, help='Path to a file containing the review text')
    parser.add_argument('--interactive', action='store_true', 
                        help='Run in interactive mode, allowing multiple reviews to be analyzed')
    
    args = parser.parse_args()
    
    # Get the review text
    review_text = None
    
    if args.review:
        review_text = args.review
    elif args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                review_text = f.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            return
    
    # Process the review if provided
    if review_text:
        process_review(review_text, args.method)
    
    # Interactive mode
    if args.interactive or (not args.review and not args.file):
        run_interactive_mode(args.method)

def process_review(review_text, method):
    """Process a single review and print the results"""
    
    # Analyze sentiment
    rating = analyze_sentiment(review_text, method=method)
    
    # Print results
    print("\nSentiment Analysis Results:")
    print("-" * 50)
    print(f"Review: {review_text}")
    print(f"Method: {method.upper()}")
    print(f"Rating: {rating}/5")
    
    # Print sentiment description
    sentiment_descriptions = {
        1: "Very Negative",
        2: "Negative",
        3: "Neutral",
        4: "Positive",
        5: "Very Positive"
    }
    print(f"Sentiment: {sentiment_descriptions[rating]}")
    print("-" * 50)

def run_interactive_mode(method):
    """Run the sentiment analyzer in interactive mode"""
    
    print("\nRestaurant Review Sentiment Analyzer")
    print("Enter 'quit', 'exit', or press Ctrl+C to exit")
    print("-" * 50)
    
    try:
        while True:
            # Get user input
            review_text = input("\nEnter your review: ")
            
            # Check if user wants to exit
            if review_text.lower() in ['quit', 'exit', 'q']:
                break
            
            # Skip empty input
            if not review_text.strip():
                continue
            
            # Process the review
            process_review(review_text, method)
    
    except KeyboardInterrupt:
        print("\nExiting...")

if __name__ == "__main__":
    main() 