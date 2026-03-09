#!/usr/bin/env python3
"""
Daily Digest - 内容追踪系统
MVP Implementation
"""

import os
import sys
import json
import yaml
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class Config:
    """Configuration manager"""
    def __init__(self, config_path: str = "config/subscriptions.yaml"):
        self.config_path = config_path
        self.config = self._load()
    
    def _load(self) -> Dict:
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def get_youtube_subs(self) -> List[Dict]:
        return self.config.get('youtube', [])
    
    def get_reddit_subs(self) -> List[Dict]:
        return self.config.get('reddit', [])
    
    def get_max_summary_length(self) -> int:
        return self.config.get('output', {}).get('max_summary_length', 150)

class DedupStore:
    """Simple JSON-based deduplication store"""
    
    def __init__(self, store_path: str = "data/processed.json"):
        self.store_path = store_path
        self.processed = self._load()
    
    def _load(self) -> Dict[str, str]:
        """Load processed items with their timestamps"""
        if os.path.exists(self.store_path):
            with open(self.store_path, 'r') as f:
                return json.load(f)
        return {}
    
    def _save(self):
        """Save processed items"""
        os.makedirs(os.path.dirname(self.store_path), exist_ok=True)
        with open(self.store_path, 'w') as f:
            json.dump(self.processed, f, indent=2)
    
    def is_processed(self, item_id: str) -> bool:
        return item_id in self.processed
    
    def mark_processed(self, item_id: str):
        self.processed[item_id] = datetime.now().isoformat()
        self._save()
    
    def cleanup_old(self, days: int = 30):
        """Remove items older than specified days"""
        cutoff = datetime.now() - timedelta(days=days)
        self.processed = {
            k: v for k, v in self.processed.items()
            if datetime.fromisoformat(v) > cutoff
        }
        self._save()

class SimpleSummarizer:
    """Simple summarizer (fallback when summarize skill not available)"""
    
    def summarize(self, text: str, max_length: int = 150) -> str:
        """Extract first few sentences as summary"""
        if not text:
            return "无内容"
        
        # Clean text
        text = text.strip().replace('\n', ' ')
        
        # Split into sentences (simple approach)
        sentences = []
        for sent in text.split('. '):
            sent = sent.strip()
            if sent:
                if not sent.endswith('.'):
                    sent += '.'
                sentences.append(sent)
        
        # Build summary
        summary = ""
        for sent in sentences[:3]:  # Take first 3 sentences
            if len(summary) + len(sent) < max_length:
                summary += sent + " "
            else:
                break
        
        return summary.strip() or text[:max_length] + "..."

class DailyDigest:
    """Main Daily Digest class"""
    
    def __init__(self, config_path: str = "config/subscriptions.yaml"):
        self.config = Config(config_path)
        self.store = DedupStore()
        self.summarizer = SimpleSummarizer()
    
    def generate_id(self, url: str) -> str:
        """Generate unique ID from URL"""
        return hashlib.md5(url.encode()).hexdigest()[:12]
    
    def fetch_youtube(self) -> List[Dict[str, Any]]:
        """Fetch YouTube videos from subscribed channels"""
        items = []
        
        # Note: This is a mock implementation
        # In real implementation, would use youtube skill or API
        for sub in self.config.get_youtube_subs():
            print(f"Fetching from YouTube: {sub['name']}")
            
            # Mock data for demonstration
            mock_videos = [
                {
                    'title': f"Latest from {sub['name']}",
                    'url': f"https://youtube.com/watch?v=mock_{sub['channel']}",
                    'description': f"This is a sample video from {sub['name']} channel.",
                    'published': datetime.now().isoformat()
                }
            ]
            
            for video in mock_videos:
                item_id = self.generate_id(video['url'])
                if not self.store.is_processed(item_id):
                    video['id'] = item_id
                    video['source'] = sub['name']
                    video['platform'] = 'youtube'
                    items.append(video)
        
        return items
    
    def fetch_reddit(self) -> List[Dict[str, Any]]:
        """Fetch Reddit posts from subscribed subreddits"""
        items = []
        
        # Note: This is a mock implementation
        for sub in self.config.get_reddit_subs():
            print(f"Fetching from Reddit: {sub['name']}")
            
            # Mock data for demonstration
            mock_posts = [
                {
                    'title': f"Hot post in {sub['name']}",
                    'url': f"https://reddit.com{sub['subreddit']}/mock_post",
                    'content': f"This is a sample post from {sub['name']}.",
                    'score': 100,
                    'published': datetime.now().isoformat()
                }
            ]
            
            for post in mock_posts:
                item_id = self.generate_id(post['url'])
                if not self.store.is_processed(item_id):
                    post['id'] = item_id
                    post['source'] = sub['name']
                    post['platform'] = 'reddit'
                    items.append(post)
        
        return items
    
    def generate_summaries(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate summaries for items"""
        max_len = self.config.get_max_summary_length()
        
        for item in items:
            if item['platform'] == 'youtube':
                content = item.get('description', '')
            else:
                content = item.get('content', '')
            
            item['summary'] = self.summarizer.summarize(content, max_len)
        
        return items
    
    def format_digest(self, items: List[Dict[str, Any]]) -> str:
        """Format items into markdown digest"""
        today = datetime.now().strftime('%Y-%m-%d')
        lines = [f"📰 **Daily Digest** - {today}\n"]
        
        # Group by platform
        youtube_items = [i for i in items if i['platform'] == 'youtube']
        reddit_items = [i for i in items if i['platform'] == 'reddit']
        
        # YouTube section
        if youtube_items:
            lines.append("## 🎥 YouTube\n")
            
            # Group by channel
            by_channel = {}
            for item in youtube_items:
                channel = item['source']
                if channel not in by_channel:
                    by_channel[channel] = []
                by_channel[channel].append(item)
            
            for channel, channel_items in by_channel.items():
                lines.append(f"### {channel}")
                for item in channel_items:
                    lines.append(f"- **{item['title']}** | [观看]({item['url']})")
                    lines.append(f"  - 摘要: {item['summary']}")
                lines.append("")
        
        # Reddit section
        if reddit_items:
            lines.append("## 📱 Reddit\n")
            
            # Group by subreddit
            by_sub = {}
            for item in reddit_items:
                sub = item['source']
                if sub not in by_sub:
                    by_sub[sub] = []
                by_sub[sub].append(item)
            
            for sub, sub_items in by_sub.items():
                lines.append(f"### r/{sub}")
                for item in sub_items:
                    score = item.get('score', 0)
                    lines.append(f"- **{item['title']}** ({score}赞)")
                    lines.append(f"  - 摘要: {item['summary']}")
                lines.append("")
        
        if not items:
            lines.append("*今日无新内容*")
        
        return "\n".join(lines)
    
    def run(self) -> str:
        """Run full digest generation"""
        print("🔄 Generating Daily Digest...")
        
        # Fetch content
        youtube_items = self.fetch_youtube()
        reddit_items = self.fetch_reddit()
        
        all_items = youtube_items + reddit_items
        
        if not all_items:
            print("No new content found.")
            return "📰 **Daily Digest**\n\n*今日无新内容*"
        
        print(f"Found {len(all_items)} new items")
        
        # Generate summaries
        items = self.generate_summaries(all_items)
        
        # Format digest
        digest = self.format_digest(items)
        
        # Mark as processed
        for item in items:
            self.store.mark_processed(item['id'])
        
        print("✅ Digest generated!")
        return digest

def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Daily Digest - Content Tracker')
    parser.add_argument('--config', default='config/subscriptions.yaml', help='Config file path')
    parser.add_argument('--output', '-o', help='Output file (default: stdout)')
    
    args = parser.parse_args()
    
    digest = DailyDigest(args.config)
    result = digest.run()
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(result)
        print(f"Digest saved to {args.output}")
    else:
        print("\n" + "="*50)
        print(result)
        print("="*50)

if __name__ == '__main__':
    main()
