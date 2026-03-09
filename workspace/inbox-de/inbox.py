#!/usr/bin/env python3
"""
Inbox De-clutter - 邮件自动摘要系统
MVP Implementation
"""

import os
import sys
import yaml
import re
from datetime import datetime
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class Config:
    """Configuration manager"""
    def __init__(self, config_path: str = "config/inbox-config.yaml"):
        self.config_path = config_path
        self.config = self._load()
    
    def _load(self) -> Dict:
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        return {}
    
    def get_exclude_patterns(self) -> List[str]:
        return self.config.get('filters', {}).get('exclude_senders', [])
    
    def get_priority_rules(self) -> Dict:
        return self.config.get('filters', {}).get('priority_rules', {})
    
    def get_max_emails(self) -> int:
        return self.config.get('output', {}).get('max_emails', 20)
    
    def get_max_summary_length(self) -> int:
        return self.config.get('output', {}).get('max_summary_length', 150)

class EmailClassifier:
    """Classify emails by priority"""
    
    def __init__(self, config: Config):
        self.config = config
        self.rules = config.get_priority_rules()
    
    def classify(self, email: Dict[str, Any]) -> str:
        """Classify email as high/medium/low priority"""
        sender = email.get('from', '').lower()
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        
        text = f"{subject} {body}"
        
        # Check high priority
        for keyword in self.rules.get('high', {}).get('keywords', []):
            if keyword.lower() in text:
                return 'high'
        
        # Check medium priority
        for keyword in self.rules.get('medium', {}).get('keywords', []):
            if keyword.lower() in text:
                return 'medium'
        
        # Check low priority
        for keyword in self.rules.get('low', {}).get('keywords', []):
            if keyword.lower() in text:
                return 'low'
        
        # Default to medium
        return 'medium'
    
    def should_exclude(self, email: Dict[str, Any]) -> bool:
        """Check if email should be excluded"""
        sender = email.get('from', '').lower()
        exclude_patterns = self.config.get_exclude_patterns()
        
        for pattern in exclude_patterns:
            if pattern.lower() in sender:
                return True
        
        return False

class SimpleSummarizer:
    """Simple email summarizer"""
    
    def __init__(self, max_length: int = 150):
        self.max_length = max_length
    
    def summarize(self, email: Dict[str, Any]) -> str:
        """Generate summary from email"""
        body = email.get('body', '')
        
        if not body:
            return "无内容"
        
        # Clean body
        body = body.strip().replace('\n', ' ')
        
        # Extract first few sentences
        sentences = []
        for sent in re.split(r'[.!?。！？]\s+', body):
            sent = sent.strip()
            if len(sent) > 10:  # Filter out very short fragments
                sentences.append(sent)
        
        # Build summary
        summary = ""
        for sent in sentences[:2]:  # First 2 sentences
            if len(summary) + len(sent) < self.max_length:
                summary += sent + ". "
            else:
                break
        
        result = summary.strip()
        if not result:
            result = body[:self.max_length] + "..." if len(body) > self.max_length else body
        
        return result
    
    def extract_action_items(self, email: Dict[str, Any]) -> List[str]:
        """Extract action items from email"""
        body = email.get('body', '').lower()
        actions = []
        
        # Simple pattern matching for action items
        action_patterns = [
            r'please\s+(.+?)(?:\.|\n)',
            r'need\s+to\s+(.+?)(?:\.|\n)',
            r'请(.+?)(?:。|\n)',
            r'需要(.+?)(?:。|\n)',
        ]
        
        for pattern in action_patterns:
            matches = re.findall(pattern, body)
            actions.extend(matches[:2])  # Max 2 per pattern
        
        return actions[:3]  # Max 3 action items

class InboxDeClutter:
    """Main Inbox De-clutter class"""
    
    def __init__(self, config_path: str = "config/inbox-config.yaml"):
        self.config = Config(config_path)
        self.classifier = EmailClassifier(self.config)
        self.summarizer = SimpleSummarizer(self.config.get_max_summary_length())
    
    def fetch_emails(self) -> List[Dict[str, Any]]:
        """Fetch unread emails from email skill"""
        # Mock implementation - in real usage would call email skill
        mock_emails = [
            {
                'uid': 1,
                'from': 'boss@company.com',
                'subject': 'Re: 项目进度汇报 - urgent',
                'body': '请尽快提交Q1总结报告，deadline是今天下班前。需要包含关键指标和下一步计划。',
                'date': datetime.now().isoformat()
            },
            {
                'uid': 2,
                'from': 'team@company.com',
                'subject': '周会通知 - 周五下午',
                'body': '本周五下午3点召开团队周会，请大家准备好进度更新。会议地点在会议室A。',
                'date': datetime.now().isoformat()
            },
            {
                'uid': 3,
                'from': 'noreply@github.com',
                'subject': '[GitHub] Security alert for your repository',
                'body': 'We found a potential security vulnerability in one of your dependencies.',
                'date': datetime.now().isoformat()
            },
            {
                'uid': 4,
                'from': 'newsletter@tech.com',
                'subject': 'Weekly Tech Newsletter - Issue #42',
                'body': 'This week in tech: AI advancements, new frameworks, and industry news.',
                'date': datetime.now().isoformat()
            }
        ]
        
        return mock_emails
    
    def process_emails(self, emails: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Process and classify emails"""
        processed = {
            'high': [],
            'medium': [],
            'low': []
        }
        
        for email in emails:
            # Skip excluded emails
            if self.classifier.should_exclude(email):
                continue
            
            # Classify
            priority = self.classifier.classify(email)
            
            # Generate summary
            email['summary'] = self.summarizer.summarize(email)
            email['actions'] = self.summarizer.extract_action_items(email)
            
            processed[priority].append(email)
        
        return processed
    
    def format_digest(self, processed: Dict[str, List[Dict[str, Any]]]) -> str:
        """Format processed emails into markdown digest"""
        now = datetime.now().strftime('%Y-%m-%d %H:%M')
        lines = [f"📧 **邮件摘要** - {now}\n"]
        
        # High priority
        high_emails = processed.get('high', [])
        if high_emails:
            lines.append(f"## 🔴 高优先级 ({len(high_emails)}封)\n")
            for i, email in enumerate(high_emails, 1):
                lines.append(f"{i}. **{email['subject']}** - {email['from']}")
                lines.append(f"   - 摘要: {email['summary']}")
                if email['actions']:
                    lines.append(f"   - 行动项: {', '.join(email['actions'])}")
                lines.append("")
        
        # Medium priority
        medium_emails = processed.get('medium', [])
        if medium_emails:
            lines.append(f"## 🟡 中优先级 ({len(medium_emails)}封)\n")
            for i, email in enumerate(medium_emails, 1):
                lines.append(f"{i}. **{email['subject']}** - {email['from']}")
                lines.append(f"   - 摘要: {email['summary']}")
                lines.append("")
        
        # Low priority
        low_emails = processed.get('low', [])
        if low_emails:
            lines.append(f"## 🟢 低优先级 ({len(low_emails)}封)\n")
            for i, email in enumerate(low_emails, 1):
                lines.append(f"{i}. **{email['subject']}** - {email['from']}")
                lines.append(f"   - 摘要: {email['summary'][:80]}...")
                lines.append("")
        
        # Summary
        total = len(high_emails) + len(medium_emails) + len(low_emails)
        if total == 0:
            lines.append("*无新邮件*")
        else:
            lines.append(f"---\n**总计**: {total}封 | 🔴{len(high_emails)} 🟡{len(medium_emails)} 🟢{len(low_emails)}")
        
        return "\n".join(lines)
    
    def run(self) -> str:
        """Run full inbox de-clutter process"""
        print("📧 Processing inbox...")
        
        # Fetch emails
        emails = self.fetch_emails()
        print(f"Fetched {len(emails)} emails")
        
        # Process and classify
        processed = self.process_emails(emails)
        
        # Format digest
        digest = self.format_digest(processed)
        
        print("✅ Digest generated!")
        return digest

def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Inbox De-clutter - Email Summary')
    parser.add_argument('--config', default='config/inbox-config.yaml', help='Config file path')
    parser.add_argument('--output', '-o', help='Output file (default: stdout)')
    
    args = parser.parse_args()
    
    declutter = InboxDeClutter(args.config)
    result = declutter.run()
    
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
