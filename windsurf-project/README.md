# Instagram Report Telegram Bot

A powerful Telegram bot for Instagram reporting with 24/7 operation and multi-user support.

## Features

- 🔐 **Instagram Login Integration** - Secure login through the bot
- 📊 **Multiple Report Types** - 15 different report categories
- 📈 **Report Tracking** - Track number of reports sent
- 👥 **Multi-User Support** - Works for all users
- ⚙️ **Admin Panel** - Control and monitoring features
- 🚀 **24/7 Operation** - Runs continuously without interruption
- 🛡️ **Secure & Private** - Encrypted credential storage

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Bot
Edit `telegram_report_bot.py` and update:
- `BOT_TOKEN` - Your Telegram bot token
- `ADMIN_ID` - Your Telegram user ID for admin access

### 3. Run the Bot
```bash
python telegram_report_bot.py
```

## Bot Commands

- `/start` - Start the bot and see welcome message
- `/help` - View help and support information

## Report Types

1. Spam/محتوى غير مهم
2. Self Harm/انتحار
3. Sale/تجاري
4. Nudity/اباحي
5. Violence/عنف
6. Hate Speech/خطاب
7. Harassment/مضايقة
8. Impersonation/انتحال
9. Business Impersonation
10. Copyright/حقوق

## Free Hosting Setup

For 24/7 operation without your laptop:

### Option 1: PythonAnywhere
1. Create account at pythonanywhere.com
2. Upload bot files
3. Install requirements
4. Create scheduled task to run bot continuously

### Option 2: Heroku
1. Install Heroku CLI
2. Create `Procfile`:
```
web: python telegram_report_bot.py
```
3. Deploy to Heroku

### Option 3: Replit
1. Create new Repl
2. Upload bot files
3. Use "Always On" feature

## Usage

1. Start the bot with `/start`
2. Click "Start" button
3. Login with Instagram credentials (format: `username:password`)
4. Select report type
5. Send target username
6. Bot will automatically send the report

## Admin Features

- View total statistics
- Monitor active users
- Control bot settings

## Security

- Credentials are encrypted
- Sessions are stored securely
- Admin access protected
- Multi-user isolation

## Support

For support, contact the admin or check the help menu in the bot.

---

**Bot Token:** 8428149686:AAHVlQPvh4Op0wyAmDcVbuHTg2iA4JYPxvc
**Admin ID:** 5573464477
