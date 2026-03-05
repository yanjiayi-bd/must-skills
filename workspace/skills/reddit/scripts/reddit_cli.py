#!/usr/bin/env python3
"""Reddit CLI for OpenClaw - Reddit API client"""

import os
import sys
import argparse
import json
from urllib import request, parse

CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
USERNAME = os.getenv('REDDIT_USERNAME')
PASSWORD = os.getenv('REDDIT_PASSWORD')
USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'OpenClawBot/1.0')

BASE_URL = 'https://www.reddit.com'
OAUTH_URL = 'https://oauth.reddit.com'

def get_access_token():
    """Get OAuth access token"""
    if not CLIENT_ID or not CLIENT_SECRET:
        print("Error: Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET")
        sys.exit(1)
    
    import base64
    auth = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    
    headers = {
        'Authorization': f'Basic {auth}',
        'User-Agent': USER_AGENT
    }
    
    data = parse.urlencode({
        'grant_type': 'password',
        'username': USERNAME,
        'password': PASSWORD
    }).encode()
    
    req = request.Request(
        f'{BASE_URL}/api/v1/access_token',
        data=data,
        headers=headers,
        method='POST'
    )
    
    try:
        with request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('access_token')
    except Exception as e:
        print(f"Auth Error: {e}")
        return None

def api_call(endpoint, params=None, use_oauth=True):
    """Make API call to Reddit"""
    token = get_access_token()
    if not token:
        return None
    
    url_base = OAUTH_URL if use_oauth else BASE_URL
    url = f"{url_base}/{endpoint}"
    if params:
        url += f"?{parse.urlencode(params)}"
    
    headers = {
        'Authorization': f'Bearer {token}',
        'User-Agent': USER_AGENT
    }
    
    try:
        req = request.Request(url, headers=headers)
        with request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"API Error: {e}")
        return None

def get_subreddit_posts(name, sort='hot', limit=10, time_period='day'):
    """Get posts from a subreddit"""
    endpoint = f'r/{name}/{sort}'
    params = {'limit': limit}
    
    if sort == 'top':
        params['t'] = time_period
    
    data = api_call(endpoint, params)
    if not data:
        return
    
    print(f"\n{'='*60}")
    print(f"📱 r/{name} - {sort.upper()} (last {limit})")
    print(f"{'='*60}\n")
    
    for post in data.get('data', {}).get('children', []):
        p = post['data']
        
        print(f"⬆️ {p['score']} | 💬 {p['num_comments']} | 🏆 {p.get('total_awards_received', 0)} awards")
        print(f"📌 {p['title']}")
        print(f"   👤 u/{p['author']} | 📅 {datetime.fromtimestamp(p['created_utc']).strftime('%Y-%m-%d')}")
        
        if p.get('selftext'):
            text = p['selftext'][:200].replace('\n', ' ')
            print(f"   📝 {text}...")
        
        print(f"   🔗 https://reddit.com{p['permalink']}")
        print()

def search_reddit(query, limit=10, sort='relevance', time_period='week'):
    """Search Reddit"""
    params = {
        'q': query,
        'limit': limit,
        'sort': sort,
        't': time_period
    }
    
    data = api_call('search', params)
    if not data:
        return
    
    print(f"\n{'='*60}")
    print(f"🔍 Reddit Search: '{query}'")
    print(f"{'='*60}\n")
    
    for post in data.get('data', {}).get('children', []):
        p = post['data']
        subreddit = p.get('subreddit', 'unknown')
        
        print(f"📱 r/{subreddit}")
        print(f"⬆️ {p['score']} | 💬 {p['num_comments']}")
        print(f"📌 {p['title']}")
        print(f"   👤 u/{p['author']}")
        print(f"   🔗 https://reddit.com{p['permalink']}")
        print()

def get_user_profile(username):
    """Get user profile information"""
    data = api_call(f'user/{username}/about')
    if not data:
        return
    
    user = data.get('data', {})
    
    print(f"\n{'='*60}")
    print(f"👤 u/{username} Profile")
    print(f"{'='*60}\n")
    print(f"Karma: {user.get('link_karma', 0)} post | {user.get('comment_karma', 0)} comment")
    print(f"Account created: {datetime.fromtimestamp(user.get('created_utc', 0)).strftime('%Y-%m-%d')}")
    print(f"Is mod: {user.get('is_mod', False)}")
    print(f"Verified: {user.get('verified', False)}")

def get_popular_subreddits(limit=10):
    """Get popular subreddits"""
    data = api_call('subreddits/popular', {'limit': limit})
    if not data:
        return
    
    print(f"\n{'='*60}")
    print(f"🔥 Popular Subreddits")
    print(f"{'='*60}\n")
    
    for sub in data.get('data', {}).get('children', []):
        s = sub['data']
        print(f"📱 r/{s['display_name']}")
        print(f"   {s['subscribers']:,} subscribers")
        print(f"   {s.get('public_description', '')[:100]}...")
        print()

from datetime import datetime

def main():
    parser = argparse.ArgumentParser(description='Reddit CLI for OpenClaw')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Subreddit command
    sub_parser = subparsers.add_parser('subreddit', help='Get subreddit posts')
    sub_parser.add_argument('--name', '-n', required=True, help='Subreddit name')
    sub_parser.add_argument('--sort', '-s', default='hot', 
                          choices=['hot', 'new', 'top', 'rising'],
                          help='Sort order')
    sub_parser.add_argument('--limit', '-l', type=int, default=10)
    sub_parser.add_argument('--time', '-t', default='day',
                          choices=['hour', 'day', 'week', 'month', 'year', 'all'])
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search Reddit')
    search_parser.add_argument('--query', '-q', required=True)
    search_parser.add_argument('--limit', '-l', type=int, default=10)
    search_parser.add_argument('--sort', '-s', default='relevance')
    search_parser.add_argument('--time', '-t', default='week')
    
    # User command
    user_parser = subparsers.add_parser('user', help='Get user profile')
    user_parser.add_argument('--username', '-u', required=True)
    
    # Popular command
    pop_parser = subparsers.add_parser('popular', help='Get popular subreddits')
    pop_parser.add_argument('--limit', '-l', type=int, default=10)
    
    args = parser.parse_args()
    
    if args.command == 'subreddit':
        get_subreddit_posts(args.name, args.sort, args.limit, args.time)
    elif args.command == 'search':
        search_reddit(args.query, args.limit, args.sort, args.time)
    elif args.command == 'user':
        get_user_profile(args.username)
    elif args.command == 'popular':
        get_popular_subreddits(args.limit)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
