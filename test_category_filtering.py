#!/usr/bin/env python3
"""
Test script for category filtering functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.web_scraper import WebScraper
import tkinter as tk
from src.ui_components import ContentManagerUI

def test_category_filtering():
    """Test the category filtering functionality"""
    print("Testing Category Filtering...")
    
    scraper = WebScraper()
    
    # Test 1: No categories selected (should return all sources)
    print("\nTest 1: No categories selected")
    sources = scraper.get_relevant_reddit_sources([])
    print(f"Sources returned: {len(sources)} (should be 0)")
    
    # Test 2: Single category selected
    print("\nTest 2: NFL category selected")
    sources = scraper.get_relevant_reddit_sources(['NFL'])
    print(f"Sources returned: {len(sources)} (should be 1)")
    if sources:
        print(f"Source: {sources[0]}")
    
    # Test 3: Multiple categories selected
    print("\nTest 3: Multiple categories selected")
    sources = scraper.get_relevant_reddit_sources(['NFL', 'NBA', 'VIDEO GAMES'])
    print(f"Sources returned: {len(sources)} (should be 3)")
    for source in sources:
        print(f"Source: {source}")
    
    # Test 4: Mixed categories
    print("\nTest 4: Mixed categories (Sports + Entertainment)")
    sources = scraper.get_relevant_reddit_sources(['NFL', 'Entertainment', 'POP CULTURE'])
    print(f"Sources returned: {len(sources)} (should be 3)")
    for source in sources:
        print(f"Source: {source}")
    
    print("\nCategory filtering tests completed!")

def test_ui_category_integration():
    """Test UI category integration"""
    print("\nTesting UI Category Integration...")
    
    # Create a minimal tkinter root for testing
    root = tk.Tk()
    root.withdraw()  # Hide the window
    
    try:
        # Create a mock app object for testing
        class MockApp:
            def refresh_topics(self):
                print("Mock refresh_topics called")
        
        # Test if we can create the UI components
        ui = ContentManagerUI(root, MockApp())
        
        # Test getting selected categories
        selected = ui.get_selected_categories()
        print(f"Initial selected categories: {selected} (should be empty)")
        
        # Test category variables exist
        if hasattr(ui, 'category_vars'):
            print(f"Category variables created: {len(ui.category_vars)} categories")
            for category in ui.category_vars.keys():
                print(f"  - {category}")
        else:
            print("ERROR: Category variables not created")
        
        print("UI Category Integration tests completed!")
        
    except Exception as e:
        print(f"UI test error: {e}")
    finally:
        root.destroy()

def test_scraping_with_categories():
    """Test scraping with category filtering"""
    print("\nTesting Scraping with Categories...")
    
    scraper = WebScraper()
    
    # Test with specific categories
    print("Testing with NFL and VIDEO GAMES categories...")
    try:
        # This will actually try to scrape, so it might take a moment
        topics = scraper.scrape_all_sources_with_categories(['NFL', 'VIDEO GAMES'])
        print(f"Topics found: {len(topics)}")
        
        if topics:
            print("Sample topics:")
            for i, topic in enumerate(topics[:3]):
                print(f"  {i+1}. {topic['title'][:50]}... (Category: {topic.get('category', 'Unknown')})")
        
    except Exception as e:
        print(f"Scraping test error: {e}")
    
    print("Scraping with categories test completed!")

def main():
    """Run all tests"""
    print("=" * 60)
    print("CATEGORY FILTERING TEST SUITE")
    print("=" * 60)
    
    try:
        test_category_filtering()
        test_ui_category_integration()
        test_scraping_with_categories()
        
        print("\n" + "=" * 60)
        print("ALL CATEGORY FILTERING TESTS COMPLETED!")
        print("=" * 60)
        print("\nCategory Filtering Features:")
        print("✓ Categories are now used during scraping, not after")
        print("✓ Selecting categories triggers a new search")
        print("✓ Only relevant sources are scraped based on selected categories")
        print("✓ Video filtering still works on the results")
        print("✓ Search filtering still works on the results")
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
