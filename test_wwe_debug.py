#!/usr/bin/env python3
"""
Test script to debug WWE category selection
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.web_scraper import WebScraper

def test_wwe_scraping():
    """Test WWE scraping specifically"""
    print("Testing WWE Scraping...")
    
    scraper = WebScraper()
    
    # Test WWE only
    print("\nTest 1: WWE only")
    topics = scraper.scrape_all_sources_with_categories(['WWE'])
    print(f"Topics found: {len(topics)}")
    
    if topics:
        print("Sample topics:")
        for i, topic in enumerate(topics[:5]):
            print(f"  {i+1}. {topic['title'][:60]}... (Category: {topic.get('category', 'Unknown')})")
            # Check if it's actually WWE content
            title_lower = topic['title'].lower()
            if any(keyword in title_lower for keyword in ['wwe', 'wrestling', 'wrestle', 'raw', 'smackdown', 'nxt']):
                print(f"    ✓ WWE-related content")
            else:
                print(f"    ✗ Not WWE-related content")
    
    # Test what sources are being used for WWE
    print("\nTest 2: WWE sources")
    sources = scraper.get_relevant_reddit_sources(['WWE'])
    print(f"Reddit sources for WWE: {sources}")
    
    print("WWE scraping test completed!")

def main():
    """Run the test"""
    print("=" * 60)
    print("WWE DEBUG TEST")
    print("=" * 60)
    
    try:
        test_wwe_scraping()
        
        print("\n" + "=" * 60)
        print("WWE DEBUG TEST COMPLETED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
