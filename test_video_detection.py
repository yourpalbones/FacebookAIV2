#!/usr/bin/env python3
"""
Test script for enhanced video detection
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.web_scraper import WebScraper

def test_video_detection():
    """Test enhanced video detection"""
    print("Testing Enhanced Video Detection...")
    
    scraper = WebScraper()
    
    # Test cases for Reddit posts with videos
    test_cases = [
        # Reddit video posts
        {'title': 'Amazing basketball highlights', 'url': 'https://v.redd.it/abc123', 'expected': True},
        {'title': 'Check out this play', 'url': 'https://reddit.com/video/xyz789', 'expected': True},
        
        # YouTube videos
        {'title': 'Watch this incredible moment', 'url': 'https://youtube.com/watch?v=abc123', 'expected': True},
        {'title': 'Short video link', 'url': 'https://youtu.be/xyz789', 'expected': True},
        
        # TikTok videos
        {'title': 'Viral TikTok dance', 'url': 'https://tiktok.com/@user/video/123', 'expected': True},
        
        # Instagram videos
        {'title': 'Instagram reel', 'url': 'https://instagram.com/p/abc123', 'expected': True},
        
        # GIFs and animated content
        {'title': 'Funny GIF', 'url': 'https://imgur.com/abc123.gif', 'expected': True},
        {'title': 'Animated clip', 'url': 'https://gfycat.com/xyz789', 'expected': True},
        
        # Streamable videos
        {'title': 'Game highlights', 'url': 'https://streamable.com/abc123', 'expected': True},
        
        # Posts with video keywords
        {'title': 'Video of the game winning shot', 'url': 'https://example.com', 'expected': True},
        {'title': 'Watch this replay', 'url': 'https://example.com', 'expected': True},
        {'title': 'Live stream of the match', 'url': 'https://example.com', 'expected': True},
        
        # Posts with video file extensions
        {'title': 'Game footage', 'url': 'https://example.com/video.mp4', 'expected': True},
        {'title': 'Match highlights', 'url': 'https://example.com/highlights.mov', 'expected': True},
        
        # Non-video content
        {'title': 'Breaking news article', 'url': 'https://cnn.com/article', 'expected': False},
        {'title': 'Text post about sports', 'url': 'https://reddit.com/r/sports', 'expected': False},
        {'title': 'Image gallery', 'url': 'https://imgur.com/gallery/abc123', 'expected': False},
    ]
    
    print("Video Detection Tests:")
    correct = 0
    total = len(test_cases)
    
    for i, test_case in enumerate(test_cases):
        has_video = scraper.detect_video_content(test_case)
        expected = test_case['expected']
        result = "✓" if has_video == expected else "✗"
        
        if has_video == expected:
            correct += 1
            
        print(f"Test {i+1}: {result} '{test_case['title']}' - Expected: {expected}, Got: {has_video}")
        if has_video != expected:
            print(f"    URL: {test_case['url']}")
    
    print(f"\nVideo detection accuracy: {correct}/{total} ({correct/total*100:.1f}%)")
    
    # Test with actual Reddit data
    print("\nTesting with Reddit-style data...")
    reddit_test_cases = [
        {'title': '[Highlight] Amazing play', 'url': 'https://v.redd.it/abc123', 'domain': 'v.redd.it'},
        {'title': 'Check out this video', 'url': 'https://youtube.com/watch?v=abc123', 'domain': 'youtube.com'},
        {'title': 'GIF of the moment', 'url': 'https://imgur.com/abc123.gif', 'domain': 'imgur.com'},
        {'title': 'Regular text post', 'url': 'https://reddit.com/r/sports', 'domain': 'reddit.com'},
    ]
    
    for i, test_case in enumerate(reddit_test_cases):
        has_video = scraper.detect_video_content(test_case)
        print(f"Reddit Test {i+1}: {has_video} - '{test_case['title']}' ({test_case['domain']})")
    
    print("Enhanced video detection tests completed!")

def main():
    """Run the test"""
    print("=" * 60)
    print("ENHANCED VIDEO DETECTION TEST")
    print("=" * 60)
    
    try:
        test_video_detection()
        
        print("\n" + "=" * 60)
        print("ENHANCED VIDEO DETECTION TEST COMPLETED!")
        print("=" * 60)
        print("\nImprovements Made:")
        print("✓ Added Reddit video detection (v.redd.it, reddit.com/video)")
        print("✓ Added social media video detection (YouTube, TikTok, Instagram)")
        print("✓ Added GIF and animated content detection")
        print("✓ Added video file extension detection")
        print("✓ Added embedded video indicators")
        print("✓ Enhanced keyword detection")
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
