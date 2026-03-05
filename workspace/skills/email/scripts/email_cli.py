#!/usr/bin/env python3
"""Email CLI for OpenClaw - IMAP/SMTP client"""

import os
import sys
import argparse
import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from pathlib import Path

# Config from environment
IMAP_SERVER = os.getenv('EMAIL_IMAP_SERVER', 'imap.gmail.com')
SMTP_SERVER = os.getenv('EMAIL_SMTP_SERVER', 'smtp.gmail.com')
USERNAME = os.getenv('EMAIL_USERNAME')
PASSWORD = os.getenv('EMAIL_PASSWORD')

def get_imap_connection():
    """Connect to IMAP server"""
    if not USERNAME or not PASSWORD:
        print("Error: Set EMAIL_USERNAME and EMAIL_PASSWORD environment variables")
        sys.exit(1)
    
    conn = imaplib.IMAP4_SSL(IMAP_SERVER)
    conn.login(USERNAME, PASSWORD)
    return conn

def get_smtp_connection():
    """Connect to SMTP server"""
    if not USERNAME or not PASSWORD:
        print("Error: Set EMAIL_USERNAME and EMAIL_PASSWORD environment variables")
        sys.exit(1)
    
    conn = smtplib.SMTP_SSL(SMTP_SERVER, 465)
    conn.login(USERNAME, PASSWORD)
    return conn

def list_emails(unread_only=False, limit=10, folder='INBOX'):
    """List emails from inbox"""
    conn = get_imap_connection()
    conn.select(folder)
    
    if unread_only:
        status, messages = conn.search(None, 'UNSEEN')
    else:
        status, messages = conn.search(None, 'ALL')
    
    if status != 'OK':
        print("No messages found")
        return
    
    msg_ids = messages[0].split()
    msg_ids = msg_ids[-limit:]  # Get last N messages
    
    print(f"\n{'='*60}")
    print(f"📧 {'UNREAD ' if unread_only else ''}EMAILS (last {limit})")
    print(f"{'='*60}\n")
    
    for msg_id in reversed(msg_ids):
        status, msg_data = conn.fetch(msg_id, '(RFC822)')
        if status != 'OK':
            continue
            
        msg = email.message_from_bytes(msg_data[0][1])
        subject = msg['subject'] or '(No Subject)'
        from_addr = msg['from'] or '(Unknown)'
        date = msg['date'] or '(No Date)'
        
        # Decode subject
        try:
            subject = email.header.decode_header(subject)[0][0]
            if isinstance(subject, bytes):
                subject = subject.decode('utf-8', errors='ignore')
        except:
            pass
        
        print(f"[{msg_id.decode()}] {subject}")
        print(f"    From: {from_addr}")
        print(f"    Date: {date}")
        print()
    
    conn.close()
    conn.logout()

def search_emails(query, days=7, folder='INBOX'):
    """Search emails by query"""
    conn = get_imap_connection()
    conn.select(folder)
    
    # Build search criteria
    since_date = (datetime.now() - timedelta(days=days)).strftime('%d-%b-%Y')
    search_criteria = f'(SINCE "{since_date}")'
    
    status, messages = conn.search(None, search_criteria)
    
    if status != 'OK':
        print("No messages found")
        return
    
    msg_ids = messages[0].split()
    results = []
    
    for msg_id in msg_ids:
        status, msg_data = conn.fetch(msg_id, '(RFC822)')
        if status != 'OK':
            continue
            
        msg = email.message_from_bytes(msg_data[0][1])
        subject = str(msg['subject'] or '')
        from_addr = str(msg['from'] or '')
        
        # Check if query matches
        query_lower = query.lower()
        if query_lower in subject.lower() or query_lower in from_addr.lower():
            results.append({
                'id': msg_id.decode(),
                'subject': msg['subject'] or '(No Subject)',
                'from': msg['from'] or '(Unknown)',
                'date': msg['date'] or '(No Date)'
            })
    
    conn.close()
    conn.logout()
    
    print(f"\n{'='*60}")
    print(f"🔍 SEARCH RESULTS: '{query}' (last {days} days)")
    print(f"{'='*60}\n")
    
    if not results:
        print("No matching emails found")
    else:
        for r in results:
            print(f"[{r['id']}] {r['subject']}")
            print(f"    From: {r['from']}")
            print(f"    Date: {r['date']}")
            print()

def read_email(uid, folder='INBOX'):
    """Read full email content"""
    conn = get_imap_connection()
    conn.select(folder)
    
    status, msg_data = conn.fetch(uid.encode(), '(RFC822)')
    if status != 'OK':
        print(f"Error: Could not fetch email {uid}")
        return
    
    msg = email.message_from_bytes(msg_data[0][1])
    
    print(f"\n{'='*60}")
    print(f"📧 EMAIL DETAILS")
    print(f"{'='*60}\n")
    print(f"Subject: {msg['subject'] or '(No Subject)'}")
    print(f"From: {msg['from'] or '(Unknown)'}")
    print(f"To: {msg['to'] or '(Unknown)'}")
    print(f"Date: {msg['date'] or '(No Date)'}")
    print(f"\n{'='*60}\n")
    
    # Get body
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == 'text/plain':
                try:
                    body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    break
                except:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
        except:
            body = "(Could not decode message body)"
    
    print(body[:2000] if len(body) > 2000 else body)
    
    if len(body) > 2000:
        print(f"\n... (truncated, total length: {len(body)} chars)")
    
    conn.close()
    conn.logout()

def send_email(to, subject, body, html=False):
    """Send an email"""
    msg = MIMEMultipart()
    msg['From'] = USERNAME
    msg['To'] = to
    msg['Subject'] = subject
    
    content_type = 'html' if html else 'plain'
    msg.attach(MIMEText(body, content_type, 'utf-8'))
    
    conn = get_smtp_connection()
    conn.sendmail(USERNAME, [to], msg.as_string())
    conn.quit()
    
    print(f"✅ Email sent successfully to {to}")

def main():
    parser = argparse.ArgumentParser(description='Email CLI for OpenClaw')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List emails')
    list_parser.add_argument('--unread', action='store_true', help='Show only unread')
    list_parser.add_argument('--limit', type=int, default=10, help='Number of emails')
    list_parser.add_argument('--folder', default='INBOX', help='Folder name')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search emails')
    search_parser.add_argument('--query', required=True, help='Search query')
    search_parser.add_argument('--days', type=int, default=7, help='Days to look back')
    search_parser.add_argument('--folder', default='INBOX', help='Folder name')
    
    # Read command
    read_parser = subparsers.add_parser('read', help='Read email content')
    read_parser.add_argument('--uid', required=True, help='Email UID')
    read_parser.add_argument('--folder', default='INBOX', help='Folder name')
    
    # Send command
    send_parser = subparsers.add_parser('send', help='Send email')
    send_parser.add_argument('--to', required=True, help='Recipient')
    send_parser.add_argument('--subject', required=True, help='Subject')
    send_parser.add_argument('--body', required=True, help='Body text')
    send_parser.add_argument('--html', action='store_true', help='Send as HTML')
    
    args = parser.parse_args()
    
    if args.command == 'list':
        list_emails(args.unread, args.limit, args.folder)
    elif args.command == 'search':
        search_emails(args.query, args.days, args.folder)
    elif args.command == 'read':
        read_email(args.uid, args.folder)
    elif args.command == 'send':
        send_email(args.to, args.subject, args.body, args.html)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
