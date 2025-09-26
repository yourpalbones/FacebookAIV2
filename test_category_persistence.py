#!/usr/bin/env python3
"""
Test script to check if categories are being reset automatically
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from src.ui_components import ContentManagerUI
import time

def test_category_persistence():
    """Test if categories stay selected"""
    print("Testing Category Persistence...")
    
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
        
        # Test initial state
        selected = ui.get_selected_categories()
        print(f"Initial selected categories: {selected}")
        
        # Simulate selecting WWE
        if 'WWE' in ui.category_vars:
            ui.category_vars['WWE'].set(True)
            print("Set WWE to True")
            
            # Check immediately
            selected = ui.get_selected_categories()
            print(f"Immediately after setting WWE: {selected}")
            
            # Wait a bit and check again
            root.update()
            time.sleep(1)
            selected = ui.get_selected_categories()
            print(f"After 1 second: {selected}")
            
            # Wait a bit more and check again
            time.sleep(2)
            selected = ui.get_selected_categories()
            print(f"After 3 seconds total: {selected}")
            
            # Check if WWE is still selected
            if ui.category_vars['WWE'].get():
                print("✓ WWE is still selected")
            else:
                print("✗ WWE was automatically deselected!")
        
        print("Category persistence tests completed!")
        
    except Exception as e:
        print(f"Test error: {e}")
    finally:
        root.destroy()

def main():
    """Run the test"""
    print("=" * 60)
    print("CATEGORY PERSISTENCE TEST")
    print("=" * 60)
    
    try:
        test_category_persistence()
        
        print("\n" + "=" * 60)
        print("CATEGORY PERSISTENCE TEST COMPLETED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
