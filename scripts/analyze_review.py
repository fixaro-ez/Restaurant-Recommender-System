#!/usr/bin/env python3
"""
Command-line interface for analyzing the sentiment of restaurant reviews.
"""
import sys
import os

# Add parent directory to path to allow importing app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import argparse
from sentiment_analyzer import analyze_sentiment
from textblob import TextBlob

def process_review(review_text, method):
    """Process a single review and print the results"""
    
    print("-" * 40)
    print(f"Review: {review_text}")
    print("-" * 40)
    
    # Analyze sentiment
    try:
        if method == 'vader':
            score = analyze_sentiment(review_text, method='vader')
            print(f"Rating (VADER): {score}/5")
        else:
            score = analyze_sentiment(review_text)
            print(f"Rating (TextBlob): {score}/5")
            
        # Additional analysis details for TextBlob
        if method == 'textblob':
            blob = TextBlob(review_text)
            print(f"Polarity: {blob.sentiment.polarity:.2f} (-1.0 to 1.0)")
            print(f"Subjectivity: {blob.sentiment.subjectivity:.2f} (0.0 to 1.0)")
        
    except Exception as e:
        print(f"Error analyzing review: {e}")

def run_interactive_mode(method):
    """Run interactive mode for sentiment analysis"""
    print("Interactive Sentiment Analysis Mode")
    print(f"Method: {method}")
    print("Type 'exit' or 'quit' to stop.")
    
    while True:
        try:
            review_text = input("\nEnter a review: ")
            
            if review_text.lower() in ('exit', 'quit'):
                break
            
            if not review_text.strip():
                continue
                
            process_review(review_text, method)
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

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
    
    # Get the review text from file or argument
    review_text = None
    
    if args.file:
        try:
            if os.path.exists(args.file):
                with open(args.file, 'r', encoding='utf-8') as f:
                    review_text = f.read()
            else:
                print(f"Error: File '{args.file}' not found.")
                return
        except Exception as e:
            print(f"Error reading file: {e}")
            return
    elif args.review:
        review_text = args.review
    
    # Process the review if provided
    if review_text:
        process_review(review_text, args.method)
    # If no review provided or interactive flag set, run interactive mode
    elif args.interactive or not args.file:
        run_interactive_mode(args.method)

if __name__ == "__main__":
    main()
