#!/usr/bin/env python3
"""YouTube CLI for OpenClaw - YouTube Data API client"""

import os
import sys
import argparse
import json
from datetime import datetime
from urllib import request, parse

API_KEY = os.getenv('YOUTUBE_API_KEY')
BASE_URL = 'https://www.googleapis.com/youtube/v3'

def api_call(endpoint, params):
    """Make API call to YouTube"""
    if not API_KEY:
        print("Error: Set YOUTUBE_API_KEY environment variable")
        sys.exit(1)
    
    params['key'] = API_KEY
    url = f"{BASE_URL}/{endpoint}?{parse.urlencode(params)}"
    
    try:
        with request.urlopen(url, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"API Error: {e}")
        return None

def search_videos(query, max_results=10):
    """Search YouTube videos"""
    params = {
        'part': 'snippet',
        'q': query,
        'type': 'video',
        'maxResults': max_results,
        'order': 'relevance'
    }
    
    data = api_call('search', params)
    if not data:
        return
    
    print(f"\n{'='*60}")
    print(f"🔍 YouTube Search: '{query}'")
    print(f"{'='*60}\n")
    
    for item in data.get('items', []):
        video_id = item['id']['videoId']
        snippet = item['snippet']
        
        print(f"🎬 {snippet['title']}")
        print(f"   Channel: {snippet['channelTitle']}")
        print(f"   Published: {snippet['publishedAt'][:10]}")
        print(f"   URL: https://youtube.com/watch?v={video_id}")
        print(f"   Description: {snippet['description'][:100]}...")
        print()

def get_channel_videos(channel_id, max_results=10):
    """Get videos from a channel"""
    # First get uploads playlist ID
    params = {
        'part': 'contentDetails',
        'id': channel_id
    }
    
    channel_data = api_call('channels', params)
    if not channel_data or not channel_data.get('items'):
        print(f"Channel not found: {channel_id}")
        return
    
    uploads_playlist = channel_data['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    
    # Get videos from uploads playlist
    params = {
        'part': 'snippet',
        'playlistId': uploads_playlist,
        'maxResults': max_results
    }
    
    data = api_call('playlistItems', params)
    if not data:
        return
    
    print(f"\n{'='*60}")
    print(f"📺 Channel Videos (latest {max_results})")
    print(f"{'='*60}\n")
    
    for item in data.get('items', []):
        snippet = item['snippet']
        video_id = snippet['resourceId']['videoId']
        
        print(f"🎬 {snippet['title']}")
        print(f"   Published: {snippet['publishedAt'][:10]}")
        print(f"   URL: https://youtube.com/watch?v={video_id}")
        print()

def get_video_details(video_id):
    """Get detailed video information"""
    params = {
        'part': 'snippet,statistics,contentDetails',
        'id': video_id
    }
    
    data = api_call('videos', params)
    if not data or not data.get('items'):
        print(f"Video not found: {video_id}")
        return
    
    video = data['items'][0]
    snippet = video['snippet']
    stats = video['statistics']
    content = video['contentDetails']
    
    print(f"\n{'='*60}")
    print(f"🎬 Video Details")
    print(f"{'='*60}\n")
    print(f"Title: {snippet['title']}")
    print(f"Channel: {snippet['channelTitle']}")
    print(f"Published: {snippet['publishedAt'][:10]}")
    print(f"Duration: {content['duration']}")
    print(f"Views: {stats.get('viewCount', 'N/A')}")
    print(f"Likes: {stats.get('likeCount', 'N/A')}")
    print(f"Comments: {stats.get('commentCount', 'N/A')}")
    print(f"\nDescription:\n{snippet['description'][:500]}...")

def get_new_uploads(channel_id, max_results=5):
    """Get newest uploads from channel"""
    get_channel_videos(channel_id, max_results)

def main():
    parser = argparse.ArgumentParser(description='YouTube CLI for OpenClaw')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search videos')
    search_parser.add_argument('--query', '-q', required=True, help='Search query')
    search_parser.add_argument('--max-results', '-n', type=int, default=10)
    
    # Channel command
    channel_parser = subparsers.add_parser('channel', help='Get channel videos')
    channel_parser.add_argument('--channel-id', '-c', required=True, help='Channel ID')
    channel_parser.add_argument('--max-results', '-n', type=int, default=10)
    
    # Video command
    video_parser = subparsers.add_parser('video', help='Get video details')
    video_parser.add_argument('--video-id', '-v', required=True, help='Video ID')
    
    # Uploads command
    uploads_parser = subparsers.add_parser('uploads', help='Get latest uploads')
    uploads_parser.add_argument('--channel-id', '-c', required=True, help='Channel ID')
    uploads_parser.add_argument('--max-results', '-n', type=int, default=5)
    
    args = parser.parse_args()
    
    if args.command == 'search':
        search_videos(args.query, args.max_results)
    elif args.command == 'channel':
        get_channel_videos(args.channel_id, args.max_results)
    elif args.command == 'video':
        get_video_details(args.video_id)
    elif args.command == 'uploads':
        get_new_uploads(args.channel_id, args.max_results)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
