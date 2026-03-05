# Email Skill

IMAP/SMTP email client for OpenClaw.

## Setup

Set environment variables:
```bash
export EMAIL_IMAP_SERVER="imap.gmail.com"
export EMAIL_SMTP_SERVER="smtp.gmail.com"
export EMAIL_USERNAME="your-email@gmail.com"
export EMAIL_PASSWORD="your-app-password"
```

## Usage

### List unread emails
```bash
python3 /workspace/projects/workspace/skills/email/scripts/email_cli.py list --unread --limit 10
```

### Search emails
```bash
python3 /workspace/projects/workspace/skills/email/scripts/email_cli.py search --query "from:boss" --days 7
```

### Send email
```bash
python3 /workspace/projects/workspace/skills/email/scripts/email_cli.py send \
  --to "recipient@example.com" \
  --subject "Hello" \
  --body "Email body here"
```

### Read email content
```bash
python3 /workspace/projects/workspace/skills/email/scripts/email_cli.py read --uid 12345
```
