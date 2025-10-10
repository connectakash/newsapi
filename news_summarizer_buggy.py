import requests
import json
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import sys

BASE_URL = "https://newsapi.org/v1/articles"

def get_api_key():
    load_dotenv()
    api_key = os.getenv('NEWS_API_KEY')
    if not api_key:
        print("Error: NEWS_API_KEY environment variable not found.")
        sys.exit(1)
    return api_key


def validate_date(date_string):
    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def get_user_input():
    print("=== News Summarizer ===")
    
    # Keyword
    keyword = input("Enter a keyword to search for (or press Enter to skip): ").strip()
    
    use_date_range = input("Do you want to specify a date range? (y/n): ").strip().lower()
    from_date = None
    to_date = None
    
    if use_date_range == 'y':
        while True:
            from_date = input("Enter start date (YYYY-MM-DD): ").strip() # from date input
            if validate_date(from_date):
                break
            else:
                print("Invalid date format. Please use YYYY-MM-DD.")
        
        while True:
            to_date = input("Enter end date (YYYY-MM-DD): ").strip() # to date input
            if validate_date(to_date):
                break
            else:
                print("Invalid date format. Please use YYYY-MM-DD.")
    
    return keyword, from_date, to_date


def get_articles(keyword=None, from_date=None, to_date=None):
    api_key = get_api_key()
    
    base_url = "https://newsapi.org/v2/everything"
    
    params = {
        'sources': 'bbc-news',
        'apiKey': api_key,
        'pageSize': 2,  # Chnage for more results
        'sortBy': 'publishedAt'
    }
    
    if keyword:
        params['q'] = keyword
    
    if from_date:
        params['from'] = from_date
    
    if to_date:
        params['to'] = to_date
    
    try:
        print("Fetching news articles...")
        response = requests.get(base_url, params=params, timeout=30)
        response.raise_for_status() 
        
        data = response.json()
        
        if data.get('status') != 'ok':
            print(f"API Error: {data.get('message')}")
            return []
        
        articles = data.get('articles', [])
        
        if not articles:
            print("No articles found for the given criteria.")
            return []
        
        print(f"Found {len(articles)} articles.")
        return articles
        
    except requests.exceptions.Timeout:
        print("Error: Request timed out. Please check your internet connection.")
        return []
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to NewsAPI. Please check your internet connection.")
        return []
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print("Error: Invalid API key. Please check your NEWS_API_KEY environment variable.")
        elif e.response.status_code == 429:
            print("Error: Rate limit exceeded. Please try again later.")
        else:
            print(f"HTTP Error {e.response.status_code}: {e.response.text}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []


def summarize(articles):
    if not articles:
        print("No articles to display.")
        return
    
    print("\n" + "="*80)
    print("NEWS ARTICLES SUMMARY")
    print("="*80)
    
    for i, article in enumerate(articles, 1):
        print(f"\nArticle {i}:")
        print("-" * 40)
        
        title = article.get('title', 'No title available')
        description = article.get('description', 'No description available')
        url = article.get('url', 'No URL available')
        published_at = article.get('publishedAt', 'Unknown date')
        
        print(f"Title: {title}")
        print(f"Description: {description}")
        print(f"URL: {url}")
        print(f"Published: {published_at}")
        print("-" * 40)


def main():
    try:
        keyword, from_date, to_date = get_user_input()
        
        articles = get_articles(keyword, from_date, to_date)
        
        summarize(articles)
        
        print(f"\nSummary: Displayed {len(articles)} articles.")
        
    except Exception as e:
        print(f"Unexpected error in main: {e}")
        sys.exit(1)

main()
