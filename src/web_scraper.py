"""
Enhanced Web Scraper for trending topics with time-based filtering and smart content filtering
"""

import requests
from bs4 import BeautifulSoup
import feedparser
import time
import random
from urllib.parse import urljoin, urlparse
import logging
from typing import List, Dict, Optional
import re
from datetime import datetime, timedelta
import json

class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.logger = logging.getLogger(__name__)
        
        # Content filtering patterns
        self.exclude_patterns = [
            r'power ranking', r'weekly thread', r'daily thread', r'game thread',
            r'discussion thread', r'meta', r'moderator', r'admin',
            r'poll', r'survey', r'question', r'ask', r'what do you think',
            r'reminder', r'announcement', r'rule', r'guideline',
            r'free talk', r'off topic', r'general discussion'
        ]
        
        # Quality indicators
        self.quality_keywords = [
            r'breaking', r'news', r'trade', r'signing', r'injury', r'drama',
            r'scandal', r'controversy', r'launch', r'release', r'update',
            r'win', r'upset', r'comeback', r'victory', r'defeat'
        ]
        
    def scrape_all_sources(self) -> List[Dict]:
        """Scrape trending topics from all configured sources with time-based prioritization"""
        all_topics = []
        
        # Time-based scraping strategy
        time_windows = [
            (4, "last 4 hours"),    # Priority 1: Last 4 hours
            (12, "last 12 hours"),  # Priority 2: Last 12 hours  
            (24, "last 24 hours"),  # Priority 3: Last 24 hours
            (48, "last 48 hours")   # Priority 4: Last 48 hours
        ]
        
        for hours, description in time_windows:
            self.logger.info(f"Scraping content from {description}")
            
            # Reddit sources with time filtering
            reddit_sources = [
                f'https://www.reddit.com/r/sports/hot.json?t=hour&limit=25',
                f'https://www.reddit.com/r/nfl/hot.json?t=hour&limit=25', 
                f'https://www.reddit.com/r/nba/hot.json?t=hour&limit=25',
                f'https://www.reddit.com/r/movies/hot.json?t=hour&limit=25',
                f'https://www.reddit.com/r/gaming/hot.json?t=hour&limit=25',
                f'https://www.reddit.com/r/entertainment/hot.json?t=hour&limit=25'
            ]
            
            for source in reddit_sources:
                try:
                    topics = self.scrape_reddit_with_time_filter(source, hours)
                    all_topics.extend(topics)
                    time.sleep(1)  # Rate limiting
                except Exception as e:
                    self.logger.error(f"Error scraping Reddit {source}: {e}")
            
            # Other sources
            try:
                espn_topics = self.scrape_espn_with_time_filter(hours)
                all_topics.extend(espn_topics)
            except Exception as e:
                self.logger.error(f"Error scraping ESPN: {e}")
                
            try:
                imdb_topics = self.scrape_imdb_with_time_filter(hours)
                all_topics.extend(imdb_topics)
            except Exception as e:
                self.logger.error(f"Error scraping IMDB: {e}")
                
            try:
                gaming_topics = self.scrape_gaming_news_with_time_filter(hours)
                all_topics.extend(gaming_topics)
            except Exception as e:
                self.logger.error(f"Error scraping gaming news: {e}")
                
            try:
                entertainment_topics = self.scrape_entertainment_news_with_time_filter(hours)
                all_topics.extend(entertainment_topics)
            except Exception as e:
                self.logger.error(f"Error scraping entertainment news: {e}")
                
            try:
                trends_topics = self.scrape_google_trends_with_time_filter(hours)
                all_topics.extend(trends_topics)
            except Exception as e:
                self.logger.error(f"Error scraping Google Trends: {e}")
            
            # Check if we have enough quality content
            filtered_topics = self.filter_and_score_content(all_topics)
            if len(filtered_topics) >= 50:
                self.logger.info(f"Found {len(filtered_topics)} quality topics, stopping search")
                break
                
        # Final filtering and scoring
        final_topics = self.filter_and_score_content(all_topics)
        
        # Sort by engagement score and recency
        final_topics.sort(key=lambda x: (x['engagement_score'], x['time_priority']), reverse=True)
        
        # Return top 100
        return final_topics[:100]
        
    def scrape_all_sources_with_categories(self, selected_categories: List[str]) -> List[Dict]:
        """Scrape trending topics from all configured sources with category filtering"""
        all_topics = []
        
        print(f"Scraper - Selected categories: {selected_categories}")
        
        # If no categories selected, scrape all sources
        if not selected_categories:
            print("Scraper - No categories selected, using full scraping")
            return self.scrape_all_sources()
            
        # If all categories are selected, also scrape all sources for better coverage
        all_possible_categories = ['NFL', 'MLB', 'NBA', 'WWE', 'NHL', 'WRESTLING', 'UFC', 'WNBA', 'VIDEO GAMES', 'ENTERTAINMENT', 'POP CULTURE']
        if len(selected_categories) >= len(all_possible_categories) - 2:  # Allow for 2 missing categories
            print("Scraper - All categories selected, using full scraping")
            return self.scrape_all_sources()
        
        # Time-based scraping strategy
        time_windows = [
            (4, "last 4 hours"),    # Priority 1: Last 4 hours
            (12, "last 12 hours"),  # Priority 2: Last 12 hours  
            (24, "last 24 hours"),  # Priority 3: Last 24 hours
            (48, "last 48 hours")   # Priority 4: Last 48 hours
        ]
        
        for hours, description in time_windows:
            self.logger.info(f"Scraping content from {description} for categories: {selected_categories}")
            
            # Reddit sources with time filtering - only scrape relevant subreddits
            reddit_sources = self.get_relevant_reddit_sources(selected_categories)
            
            for source in reddit_sources:
                try:
                    topics = self.scrape_reddit_with_time_filter(source, hours)
                    # Filter topics by category after scraping
                    filtered_topics = self.filter_topics_by_categories(topics, selected_categories)
                    all_topics.extend(filtered_topics)
                    time.sleep(1)  # Rate limiting
                except Exception as e:
                    self.logger.error(f"Error scraping Reddit {source}: {e}")
            
            # Other sources based on categories - be more specific
            # Only scrape ESPN for traditional sports, not wrestling
            if any(cat in ['Sports', 'NFL', 'MLB', 'NBA', 'NHL', 'WNBA'] for cat in selected_categories):
                try:
                    espn_topics = self.scrape_espn_with_time_filter(hours)
                    filtered_espn = self.filter_topics_by_categories(espn_topics, selected_categories)
                    all_topics.extend(filtered_espn)
                except Exception as e:
                    self.logger.error(f"Error scraping ESPN: {e}")
                    
            if any(cat in ['Entertainment', 'POP CULTURE'] for cat in selected_categories):
                try:
                    imdb_topics = self.scrape_imdb_with_time_filter(hours)
                    filtered_imdb = self.filter_topics_by_categories(imdb_topics, selected_categories)
                    all_topics.extend(filtered_imdb)
                except Exception as e:
                    self.logger.error(f"Error scraping IMDB: {e}")
                    
            if 'VIDEO GAMES' in selected_categories:
                try:
                    gaming_topics = self.scrape_gaming_news_with_time_filter(hours)
                    filtered_gaming = self.filter_topics_by_categories(gaming_topics, selected_categories)
                    all_topics.extend(filtered_gaming)
                except Exception as e:
                    self.logger.error(f"Error scraping gaming news: {e}")
                    
            if any(cat in ['Entertainment', 'POP CULTURE'] for cat in selected_categories):
                try:
                    entertainment_topics = self.scrape_entertainment_news_with_time_filter(hours)
                    filtered_entertainment = self.filter_topics_by_categories(entertainment_topics, selected_categories)
                    all_topics.extend(filtered_entertainment)
                except Exception as e:
                    self.logger.error(f"Error scraping entertainment news: {e}")
                    
            if 'POP CULTURE' in selected_categories:
                try:
                    trends_topics = self.scrape_google_trends_with_time_filter(hours)
                    filtered_trends = self.filter_topics_by_categories(trends_topics, selected_categories)
                    all_topics.extend(filtered_trends)
                except Exception as e:
                    self.logger.error(f"Error scraping Google Trends: {e}")
            
            # Check if we have enough quality content
            filtered_topics = self.filter_and_score_content(all_topics)
            print(f"Scraper - Found {len(filtered_topics)} quality topics in time window {hours}h")
            if len(filtered_topics) >= 30:  # Lower threshold for specific categories
                self.logger.info(f"Found {len(filtered_topics)} quality topics, stopping search")
                break
                
        # Final filtering and scoring
        final_topics = self.filter_and_score_content(all_topics)
        print(f"Scraper - Final topics after filtering: {len(final_topics)}")
        
        # Sort by engagement score and recency
        final_topics.sort(key=lambda x: (x['engagement_score'], x['time_priority']), reverse=True)
        
        # If we have very few topics for specific categories, don't fall back to full scraping
        if len(final_topics) < 10 and len(selected_categories) <= 3:
            print(f"Scraper - Only {len(final_topics)} topics found for specific categories, returning what we have")
            return final_topics
        
        # Return top 100
        return final_topics[:100]
        
    def get_relevant_reddit_sources(self, selected_categories: List[str]) -> List[str]:
        """Get relevant Reddit sources based on selected categories"""
        sources = []
        
        # Map categories to Reddit subreddits
        category_to_subreddit = {
            'Sports': 'https://www.reddit.com/r/sports/hot.json?t=hour&limit=25',
            'NFL': 'https://www.reddit.com/r/nfl/hot.json?t=hour&limit=25',
            'NBA': 'https://www.reddit.com/r/nba/hot.json?t=hour&limit=25',
            'MLB': 'https://www.reddit.com/r/mlb/hot.json?t=hour&limit=25',
            'NHL': 'https://www.reddit.com/r/hockey/hot.json?t=hour&limit=25',
            'WWE': 'https://www.reddit.com/r/wwe/hot.json?t=hour&limit=25',
            'WRESTLING': 'https://www.reddit.com/r/SquaredCircle/hot.json?t=hour&limit=25',
            'UFC': 'https://www.reddit.com/r/ufc/hot.json?t=hour&limit=25',
            'WNBA': 'https://www.reddit.com/r/wnba/hot.json?t=hour&limit=25',
            'VIDEO GAMES': 'https://www.reddit.com/r/gaming/hot.json?t=hour&limit=25',
            'Entertainment': 'https://www.reddit.com/r/entertainment/hot.json?t=hour&limit=25',
            'POP CULTURE': 'https://www.reddit.com/r/popheads/hot.json?t=hour&limit=25'
        }
        
        for category in selected_categories:
            if category in category_to_subreddit:
                sources.append(category_to_subreddit[category])
        
        return sources
        
    def filter_topics_by_categories(self, topics: List[Dict], selected_categories: List[str]) -> List[Dict]:
        """Filter topics to only include those matching selected categories"""
        if not selected_categories:
            return topics
            
        filtered_topics = []
        for topic in topics:
            topic_category = topic.get('category', '').upper()
            title_lower = topic.get('title', '').lower()
            
            # Check if topic category matches any selected category
            for selected_cat in selected_categories:
                selected_upper = selected_cat.upper()
                
                # Exact category match
                if selected_upper == topic_category:
                    filtered_topics.append(topic)
                    break
                    
                # For WWE/WRESTLING, also check title keywords
                if selected_upper in ['WWE', 'WRESTLING']:
                    wrestling_keywords = ['wwe', 'wrestling', 'wrestle', 'raw', 'smackdown', 'nxt', 'aew', 'tna', 'wrestlemania', 'royal rumble']
                    if any(keyword in title_lower for keyword in wrestling_keywords):
                        filtered_topics.append(topic)
                        break
                        
                # For other categories, use broader matching
                elif selected_upper in topic_category or topic_category in selected_upper:
                    filtered_topics.append(topic)
                    break
                    
        return filtered_topics
        
    def scrape_reddit(self, url: str) -> List[Dict]:
        """Scrape trending topics from Reddit"""
        topics = []
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            for post in data['data']['children'][:3]:  # Top 3 from each subreddit
                post_data = post['data']
                topics.append({
                    'title': post_data['title'],
                    'source': 'Reddit',
                    'url': f"https://reddit.com{post_data['permalink']}",
                    'score': post_data['score'],
                    'category': self.get_reddit_category(url)
                })
        except Exception as e:
            self.logger.error(f"Error scraping Reddit {url}: {e}")
            
        return topics
        
    def get_reddit_category(self, url: str) -> str:
        """Extract category from Reddit URL"""
        if 'r/sports' in url:
            return 'Sports'
        elif 'r/nfl' in url:
            return 'NFL'
        elif 'r/nba' in url:
            return 'NBA'
        elif 'r/mlb' in url:
            return 'MLB'
        elif 'r/nhl' in url:
            return 'NHL'
        elif 'r/wwe' in url:
            return 'WWE'
        elif 'r/SquaredCircle' in url:
            return 'WRESTLING'
        elif 'r/ufc' in url:
            return 'UFC'
        elif 'r/wnba' in url:
            return 'WNBA'
        elif 'r/movies' in url:
            return 'Entertainment'
        elif 'r/gaming' in url:
            return 'VIDEO GAMES'
        elif 'r/entertainment' in url:
            return 'Entertainment'
        elif 'r/popculture' in url or 'r/popheads' in url:
            return 'POP CULTURE'
        return 'General'
        
    def scrape_espn(self) -> List[Dict]:
        """Scrape trending sports stories from ESPN"""
        topics = []
        try:
            response = self.session.get('https://www.espn.com/', timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find trending headlines
            headlines = soup.find_all(['h1', 'h2', 'h3'], class_=re.compile(r'headline|title'))
            
            for headline in headlines[:5]:
                title = headline.get_text(strip=True)
                if title and len(title) > 10:
                    link = headline.find('a')
                    url = link['href'] if link else 'https://espn.com'
                    if not url.startswith('http'):
                        url = urljoin('https://espn.com', url)
                        
                    topics.append({
                        'title': title,
                        'source': 'ESPN',
                        'url': url,
                        'score': 0,
                        'category': 'Sports'
                    })
        except Exception as e:
            self.logger.error(f"Error scraping ESPN: {e}")
            
        return topics
        
    def scrape_imdb(self) -> List[Dict]:
        """Scrape trending movies from IMDB"""
        topics = []
        try:
            response = self.session.get('https://www.imdb.com/chart/moviemeter/', timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find trending movies
            movies = soup.find_all('td', class_='titleColumn')
            
            for movie in movies[:5]:
                title_elem = movie.find('a')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    url = urljoin('https://imdb.com', title_elem['href'])
                    
                    topics.append({
                        'title': f"Trending Movie: {title}",
                        'source': 'IMDB',
                        'url': url,
                        'score': 0,
                        'category': 'Movies'
                    })
        except Exception as e:
            self.logger.error(f"Error scraping IMDB: {e}")
            
        return topics
        
    def scrape_gaming_news(self) -> List[Dict]:
        """Scrape trending gaming news"""
        topics = []
        try:
            # IGN RSS feed
            feed = feedparser.parse('https://feeds.ign.com/ign/all')
            
            for entry in feed.entries[:3]:
                topics.append({
                    'title': entry.title,
                    'source': 'IGN',
                    'url': entry.link,
                    'score': 0,
                    'category': 'Gaming'
                })
                
        except Exception as e:
            self.logger.error(f"Error scraping gaming news: {e}")
            
        return topics
        
    def scrape_entertainment_news(self) -> List[Dict]:
        """Scrape trending entertainment news"""
        topics = []
        try:
            # Entertainment Weekly RSS
            feed = feedparser.parse('https://ew.com/feed/')
            
            for entry in feed.entries[:3]:
                topics.append({
                    'title': entry.title,
                    'source': 'Entertainment Weekly',
                    'url': entry.link,
                    'score': 0,
                    'category': 'Entertainment'
                })
                
        except Exception as e:
            self.logger.error(f"Error scraping entertainment news: {e}")
            
        return topics
        
    def scrape_google_trends(self) -> List[Dict]:
        """Scrape Google Trends (simplified approach)"""
        topics = []
        try:
            # This is a simplified approach - in practice, you might need more sophisticated methods
            response = self.session.get('https://trends.google.com/trends/trendingsearches/daily', timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for trending search terms
            trend_elements = soup.find_all(['span', 'div'], class_=re.compile(r'trend|search'))
            
            for element in trend_elements[:3]:
                text = element.get_text(strip=True)
                if text and len(text) > 3 and len(text) < 50:
                    topics.append({
                        'title': f"Trending: {text}",
                        'source': 'Google Trends',
                        'url': f"https://trends.google.com/trends/explore?q={text}",
                        'score': 0,
                        'category': 'Trending'
                    })
                    
        except Exception as e:
            self.logger.error(f"Error scraping Google Trends: {e}")
            
        return topics
        
    def remove_duplicates(self, topics: List[Dict]) -> List[Dict]:
        """Remove duplicate topics based on title similarity"""
        unique_topics = []
        seen_titles = set()
        
        for topic in topics:
            title_lower = topic['title'].lower()
            # Simple deduplication - check if similar title already exists
            is_duplicate = False
            for seen_title in seen_titles:
                if self.calculate_similarity(title_lower, seen_title) > 0.7:
                    is_duplicate = True
                    break
                    
            if not is_duplicate:
                unique_topics.append(topic)
                seen_titles.add(title_lower)
                
        return unique_topics
        
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate simple text similarity"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
            
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
        
    def scrape_reddit_with_time_filter(self, url: str, max_hours: int) -> List[Dict]:
        """Scrape Reddit with time filtering"""
        topics = []
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            cutoff_time = datetime.now() - timedelta(hours=max_hours)
            
            for post in data['data']['children']:
                post_data = post['data']
                
                # Convert Reddit timestamp to datetime
                post_time = datetime.fromtimestamp(post_data['created_utc'])
                
                # Skip if too old
                if post_time < cutoff_time:
                    continue
                    
                # Calculate time priority (newer = higher priority)
                hours_ago = (datetime.now() - post_time).total_seconds() / 3600
                time_priority = max(0, 100 - (hours_ago * 10))  # Decrease priority over time
                
                # Check for video content
                has_video = self.detect_video_content(post_data)
                
                topic = {
                    'title': post_data['title'],
                    'source': 'Reddit',
                    'url': f"https://reddit.com{post_data['permalink']}",
                    'score': post_data['score'],
                    'comments': post_data.get('num_comments', 0),
                    'category': self.get_reddit_category(url),
                    'posted_time': post_time,
                    'hours_ago': round(hours_ago, 1),
                    'time_priority': time_priority,
                    'engagement_score': 0,  # Will be calculated later
                    'has_video': has_video
                }
                
                topics.append(topic)
                
        except Exception as e:
            self.logger.error(f"Error scraping Reddit with time filter {url}: {e}")
            
        return topics
        
    def scrape_espn_with_time_filter(self, max_hours: int) -> List[Dict]:
        """Scrape ESPN with time filtering"""
        topics = []
        try:
            response = self.session.get('https://www.espn.com/', timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find recent headlines
            headlines = soup.find_all(['h1', 'h2', 'h3'], class_=re.compile(r'headline|title'))
            
            for headline in headlines:
                title = headline.get_text(strip=True)
                if title and len(title) > 10:
                    link = headline.find('a')
                    url = link['href'] if link else 'https://espn.com'
                    if not url.startswith('http'):
                        url = urljoin('https://espn.com', url)
                    
                    # Estimate time (ESPN doesn't provide exact timestamps in main page)
                    hours_ago = random.uniform(0.5, max_hours)  # Random within time window
                    time_priority = max(0, 100 - (hours_ago * 10))
                    
                    # Detect video content
                    has_video = self.detect_video_content({'title': title, 'url': url})
                    
                    topics.append({
                        'title': title,
                        'source': 'ESPN',
                        'url': url,
                        'score': 0,
                        'comments': 0,
                        'category': 'Sports',
                        'posted_time': datetime.now() - timedelta(hours=hours_ago),
                        'hours_ago': round(hours_ago, 1),
                        'time_priority': time_priority,
                        'engagement_score': 0,
                        'has_video': has_video
                    })
                    
        except Exception as e:
            self.logger.error(f"Error scraping ESPN with time filter: {e}")
            
        return topics
        
    def scrape_imdb_with_time_filter(self, max_hours: int) -> List[Dict]:
        """Scrape IMDB with time filtering"""
        topics = []
        try:
            response = self.session.get('https://www.imdb.com/chart/moviemeter/', timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            movies = soup.find_all('td', class_='titleColumn')
            
            for movie in movies:
                title_elem = movie.find('a')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    url = urljoin('https://imdb.com', title_elem['href'])
                    
                    # Estimate time for trending movies
                    hours_ago = random.uniform(1, max_hours)
                    time_priority = max(0, 100 - (hours_ago * 10))
                    
                    # Detect video content
                    has_video = self.detect_video_content({'title': f"Trending Movie: {title}", 'url': url})
                    
                    topics.append({
                        'title': f"Trending Movie: {title}",
                        'source': 'IMDB',
                        'url': url,
                        'score': 0,
                        'comments': 0,
                        'category': 'Entertainment',
                        'posted_time': datetime.now() - timedelta(hours=hours_ago),
                        'hours_ago': round(hours_ago, 1),
                        'time_priority': time_priority,
                        'engagement_score': 0,
                        'has_video': has_video
                    })
                    
        except Exception as e:
            self.logger.error(f"Error scraping IMDB with time filter: {e}")
            
        return topics
        
    def scrape_gaming_news_with_time_filter(self, max_hours: int) -> List[Dict]:
        """Scrape gaming news with time filtering"""
        topics = []
        try:
            feed = feedparser.parse('https://feeds.ign.com/ign/all')
            
            for entry in feed.entries:
                # Parse entry time
                entry_time = datetime(*entry.published_parsed[:6])
                hours_ago = (datetime.now() - entry_time).total_seconds() / 3600
                
                if hours_ago > max_hours:
                    continue
                    
                time_priority = max(0, 100 - (hours_ago * 10))
                
                # Detect video content
                has_video = self.detect_video_content({'title': entry.title, 'url': entry.link})
                
                topics.append({
                    'title': entry.title,
                    'source': 'IGN',
                    'url': entry.link,
                    'score': 0,
                    'comments': 0,
                    'category': 'VIDEO GAMES',
                    'posted_time': entry_time,
                    'hours_ago': round(hours_ago, 1),
                    'time_priority': time_priority,
                    'engagement_score': 0,
                    'has_video': has_video
                })
                
        except Exception as e:
            self.logger.error(f"Error scraping gaming news with time filter: {e}")
            
        return topics
        
    def scrape_entertainment_news_with_time_filter(self, max_hours: int) -> List[Dict]:
        """Scrape entertainment news with time filtering"""
        topics = []
        try:
            feed = feedparser.parse('https://ew.com/feed/')
            
            for entry in feed.entries:
                entry_time = datetime(*entry.published_parsed[:6])
                hours_ago = (datetime.now() - entry_time).total_seconds() / 3600
                
                if hours_ago > max_hours:
                    continue
                    
                time_priority = max(0, 100 - (hours_ago * 10))
                
                # Detect video content
                has_video = self.detect_video_content({'title': entry.title, 'url': entry.link})
                
                topics.append({
                    'title': entry.title,
                    'source': 'Entertainment Weekly',
                    'url': entry.link,
                    'score': 0,
                    'comments': 0,
                    'category': 'Entertainment',
                    'posted_time': entry_time,
                    'hours_ago': round(hours_ago, 1),
                    'time_priority': time_priority,
                    'engagement_score': 0,
                    'has_video': has_video
                })
                
        except Exception as e:
            self.logger.error(f"Error scraping entertainment news with time filter: {e}")
            
        return topics
        
    def scrape_google_trends_with_time_filter(self, max_hours: int) -> List[Dict]:
        """Scrape Google Trends with time filtering"""
        topics = []
        try:
            response = self.session.get('https://trends.google.com/trends/trendingsearches/daily', timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            trend_elements = soup.find_all(['span', 'div'], class_=re.compile(r'trend|search'))
            
            for element in trend_elements:
                text = element.get_text(strip=True)
                if text and len(text) > 3 and len(text) < 50:
                    hours_ago = random.uniform(0.5, max_hours)
                    time_priority = max(0, 100 - (hours_ago * 10))
                    
                    # Detect video content
                    has_video = self.detect_video_content({'title': f"Trending: {text}", 'url': f"https://trends.google.com/trends/explore?q={text}"})
                    
                    topics.append({
                        'title': f"Trending: {text}",
                        'source': 'Google Trends',
                        'url': f"https://trends.google.com/trends/explore?q={text}",
                        'score': 0,
                        'comments': 0,
                        'category': 'POP CULTURE',
                        'posted_time': datetime.now() - timedelta(hours=hours_ago),
                        'hours_ago': round(hours_ago, 1),
                        'time_priority': time_priority,
                        'engagement_score': 0,
                        'has_video': has_video
                    })
                    
        except Exception as e:
            self.logger.error(f"Error scraping Google Trends with time filter: {e}")
            
        return topics
        
    def filter_and_score_content(self, topics: List[Dict]) -> List[Dict]:
        """Filter and score content based on quality and engagement"""
        filtered_topics = []
        
        for topic in topics:
            title_lower = topic['title'].lower()
            
            # Check exclusion patterns
            should_exclude = False
            for pattern in self.exclude_patterns:
                if re.search(pattern, title_lower):
                    should_exclude = True
                    break
                    
            if should_exclude:
                continue
                
            # Calculate engagement score
            engagement_score = self.calculate_engagement_score(topic)
            topic['engagement_score'] = engagement_score
            
            # Only include topics with decent engagement or high time priority
            if engagement_score >= 30 or topic['time_priority'] >= 80:
                filtered_topics.append(topic)
                
        return filtered_topics
        
    def calculate_engagement_score(self, topic: Dict) -> int:
        """Calculate engagement score based on various factors"""
        score = 0
        title_lower = topic['title'].lower()
        
        # Base score from Reddit upvotes/comments
        if topic['source'] == 'Reddit':
            score += min(topic['score'] / 10, 50)  # Up to 50 points from upvotes
            score += min(topic['comments'] / 5, 30)  # Up to 30 points from comments
            
        # Quality keyword bonus
        for keyword in self.quality_keywords:
            if re.search(keyword, title_lower):
                score += 20
                break
                
        # Time priority bonus
        score += topic['time_priority'] / 5  # Up to 20 points from recency
        
        # Source reliability bonus
        source_bonus = {
            'ESPN': 15,
            'IMDB': 15,
            'IGN': 10,
            'Entertainment Weekly': 10,
            'Google Trends': 5,
            'Reddit': 0  # Already scored above
        }
        score += source_bonus.get(topic['source'], 0)
        
        # Length bonus (not too short, not too long)
        title_length = len(topic['title'])
        if 20 <= title_length <= 100:
            score += 10
            
        return int(score)
        
    def detect_video_content(self, post_data: Dict) -> bool:
        """Detect if a post contains video content"""
        title_lower = post_data.get('title', '').lower()
        domain = post_data.get('domain', '').lower()
        url = post_data.get('url', '').lower()
        selftext = post_data.get('selftext', '').lower()
        
        # Video keywords in title and selftext
        video_keywords = [
            'video', 'watch', 'stream', 'live', 'recording', 'clip', 'footage',
            'youtube', 'tiktok', 'instagram', 'twitch', 'vimeo', 'dailymotion',
            'highlight', 'highlights', 'replay', 'play', 'game', 'match',
            'gif', 'gfy', 'streamable', 'reddit.com/video', 'v.redd.it',
            'media', 'embed', 'player', 'watch?v=', 'youtu.be'
        ]
        
        # Check title and selftext for video keywords
        if any(keyword in title_lower for keyword in video_keywords):
            return True
        if any(keyword in selftext for keyword in video_keywords):
            return True
            
        # Check domain for video platforms
        video_domains = [
            'youtube.com', 'youtu.be', 'tiktok.com', 'instagram.com',
            'twitch.tv', 'vimeo.com', 'dailymotion.com', 'reddit.com/video',
            'streamable.com', 'gfycat.com', 'imgur.com', 'v.redd.it',
            'giphy.com', 'tenor.com', 'gfycat.com'
        ]
        
        if any(video_domain in domain or video_domain in url for video_domain in video_domains):
            return True
            
        # Check for Reddit video posts
        if post_data.get('is_video', False) or post_data.get('post_hint') == 'video':
            return True
            
        # Check for Reddit media posts that might contain videos
        if post_data.get('post_hint') in ['image', 'link'] and 'v.redd.it' in url:
            return True
            
        # Check for Reddit posts with video thumbnails
        if post_data.get('thumbnail') and post_data.get('thumbnail') != 'self':
            # If it has a thumbnail and it's not a self-post, it might be video content
            if any(keyword in title_lower for keyword in ['highlight', 'play', 'watch', 'video', 'clip']):
                return True
            
        # Check for video file extensions in URL
        video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm', '.gifv', '.gif']
        if any(ext in url for ext in video_extensions):
            return True
            
        # Check for Reddit media indicators
        if 'v.redd.it' in url or 'reddit.com/video' in url:
            return True
            
        # Check for embedded video indicators
        if any(indicator in url for indicator in ['embed', 'player', 'watch']):
            return True
            
        # Check for social media video indicators
        if any(platform in url for platform in ['youtube.com/watch', 'youtu.be/', 'tiktok.com/', 'instagram.com/p/']):
            return True
            
        return False
