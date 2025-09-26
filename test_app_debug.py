#!/usr/bin/env python3
"""
Test script to run the application and debug category selection
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import SocialMediaManager
import time

def test_app_category_selection():
    """Test the actual application with category selection"""
    print("Testing Application Category Selection...")
    print("This will open the application. Please:")
    print("1. Select WWE category")
    print("2. Wait a few seconds")
    print("3. Check if it defaults to NFL content")
    print("4. Close the application")
    
    try:
        # Create the application
        app = SocialMediaManager()
        
        # Start the application
        print("Application started. Please test category selection...")
        app.run()
        
    except Exception as e:
        print(f"Application error: {e}")

def main():
    """Run the test"""
    print("=" * 60)
    print("APPLICATION CATEGORY SELECTION TEST")
    print("=" * 60)
    
    try:
        test_app_category_selection()
        
        print("\n" + "=" * 60)
        print("APPLICATION TEST COMPLETED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
