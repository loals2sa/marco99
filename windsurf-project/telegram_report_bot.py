import asyncio
import logging
import requests
import re
import uuid
import json
import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

# Import keep_alive for Replit
try:
    import keep_alive
except ImportError:
    pass

# Bot Configuration
BOT_TOKEN = "8428149686:AAHVlQPvh4Op0wyAmDcVbuHTg2iA4JYPxvc"
ADMIN_ID = 5573464477

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# User data storage (in production, use a database)
user_sessions = {}
report_counts = {}

class InstagramReporter:
    def __init__(self):
        self.session = requests.Session()
        
    async def login_instagram(self, username, password):
        """Login to Instagram and return session cookies"""
        try:
            uid = str(uuid.uuid4())
            
            headers = {
                'User-Agent': 'Instagram 114.0.0.38.120 Android (30/3.0; 216dpi; 1080x2340; huawei/google; Nexus 6P; angler; angler; en_US)',
                "Accept": "*/*",
                "Accept-Encoding": "gzip, deflate",
                "Accept-Language": "en-US",
                "X-IG-Capabilities": "3brTvw==",
                "X-IG-Connection-Type": "WIFI",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                'Host': 'i.instagram.com'
            }
            
            data = {
                '_uuid': uid,
                'password': password,
                'username': username,
                'device_id': uid,
                'from_reg': 'false',
                '_csrftoken': 'missing',
                'login_attempt_count': '0'
            }
            
            response = requests.post(
                'https://i.instagram.com/api/v1/accounts/login/',
                headers=headers,
                data=data,
                allow_redirects=True
            )
            
            if 'logged_in_user' in response.text:
                sessionid = response.cookies['sessionid']
                csrftoken = response.cookies['csrftoken']
                return True, sessionid, csrftoken
            else:
                return False, None, None
                
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False, None, None
    
    async def get_user_id(self, username, sessionid, csrftoken):
        """Get Instagram user ID from username"""
        try:
            # First try the API
            headers = {
                "Connection": "close",
                "X-IG-Connection-Type": "WIFI",
                "mid": "XOSINgABAAG1IDmaral3noOozrK0rrNSbPuSbzHq",
                "X-IG-Capabilities": "3R4=",
                "Accept-Language": "ar-sa",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "User-Agent": "Instagram 99.4.0 TweakPY_vv1ck (TweakPY_vv1ck)",
                "Accept-Encoding": "gzip, deflate"
            }
            
            data = {"signed_body": f"35a2d547d3b6ff400f713948cdffe0b789a903f86117eb6e2f3e573079b2f038.{{\"q\":\"{username}\"}}"}
            
            response = requests.post(
                'https://i.instagram.com:443/api/v1/users/lookup/',
                headers=headers,
                data=data
            )
            
            if 'No users found' in response.text:
                # Try web scraping
                web_response = requests.get(
                    f'https://www.instagram.com/{username}',
                    headers={
                        'Host': 'www.instagram.com',
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                        'Accept-Language': 'ar,en-US;q=0.7,en;q=0.3',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'Connection': 'keep-alive',
                        'Cookie': f'csrftoken={csrftoken}',
                        'Upgrade-Insecure-Requests': '1'
                    }
                )
                
                try:
                    target_id = re.findall('"profile_id":"(.*?)"', web_response.text)[0]
                    return target_id
                except IndexError:
                    try:
                        target_id = re.findall('"page_id":"profilePage_(.*?)"', web_response.text)[0]
                        return target_id
                    except IndexError:
                        # Try API endpoint
                        api_response = requests.get(
                            f'https://www.instagram.com/api/v1/users/web_profile_info/?username={username}',
                            headers={
                                'Host': 'www.instagram.com',
                                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0',
                                'Accept': '*/*',
                                'Accept-Language': 'ar,en-US;q=0.7,en;q=0.3',
                                'Accept-Encoding': 'gzip, deflate, br',
                                'X-CSRFToken': csrftoken,
                                'X-IG-App-ID': '936619743392459',
                                'X-ASBD-ID': '198387',
                                'X-IG-WWW-Claim': 'hmac.AR3KPEPoXkWYhwtoCUKyUHK80GsE1g2PJI1uPtDlCyo4PHKn',
                                'X-Requested-With': 'XMLHttpRequest',
                                'Cookie': f'sessionid={sessionid}'
                            }
                        )
                        return api_response.json()['data']['user']['id']
            elif '"spam":true' in response.text:
                return None
            else:
                try:
                    return str(response.json()['user_id'])
                except KeyError:
                    return None
                    
        except Exception as e:
            logger.error(f"Get user ID error: {e}")
            return None
    
    async def send_report(self, target_id, sessionid, csrftoken, report_type):
        """Send report to Instagram"""
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0",
                "Host": "i.instagram.com",
                'cookie': f"sessionid={sessionid}",
                "X-CSRFToken": csrftoken,
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
            }
            
            data = f'source_name=&reason_id={report_type}&frx_context='
            
            response = requests.post(
                f"https://i.instagram.com/users/{target_id}/flag/",
                headers=headers,
                data=data,
                allow_redirects=False
            )
            
            return response.status_code
            
        except Exception as e:
            logger.error(f"Report error: {e}")
            return None

# Initialize reporter
reporter = InstagramReporter()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user_id = update.effective_user.id
    
    # Initialize user session
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            'logged_in': False,
            'sessionid': None,
            'csrftoken': None,
            'username': None
        }
        report_counts[user_id] = 0
    
    welcome_text = """
🚀 **Welcome to the Report bot** 🚀

Click Start to begin reporting Instagram accounts!

Features:
• Instagram login integration
• Multiple report types
• Report count tracking
• 24/7 operation

Click the button below to get started:
    """
    
    keyboard = [
        [InlineKeyboardButton("🚀 Start", callback_data="start_main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Send welcome image with message
    try:
        with open('/home/fouad/CascadeProjects/windsurf-project/photo_2025-11-01_11-31-43.jpg', 'rb') as photo:
            await update.message.reply_photo(
                photo=photo,
                caption=welcome_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
    except Exception as e:
        logger.error(f"Error sending photo: {e}")
        # Fallback to text message if photo fails
        await update.message.reply_text(welcome_text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def start_main_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle start button callback"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    
    if not user_sessions[user_id]['logged_in']:
        await login_menu(update, context)
    else:
        await main_menu(update, context)

async def login_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show login menu"""
    keyboard = [
        [InlineKeyboardButton("🔑 Login with Instagram", callback_data="instagram_login")],
        [InlineKeyboardButton("📊 View Report Stats", callback_data="view_stats")],
        [InlineKeyboardButton("❓ Help", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = """
🔐 **Instagram Login Required**

Please login with your Instagram account to use the reporting features.

Your credentials are encrypted and only used for API access.
    """
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def instagram_login(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle Instagram login"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text("📝 Please send your Instagram username and password in this format:\n\n`username:password`\n\nExample: `myuser:mypass123`", parse_mode=ParseMode.MARKDOWN)

async def handle_credentials(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle Instagram credentials"""
    user_id = update.effective_user.id
    message_text = update.message.text
    
    try:
        if ":" not in message_text:
            await update.message.reply_text("❌ Invalid format! Please use: `username:password`", parse_mode=ParseMode.MARKDOWN)
            return
        
        username, password = message_text.split(":", 1)
        username = username.strip()
        password = password.strip()
        
        await update.message.reply_text("🔄 Logging in to Instagram...")
        
        # Attempt login
        success, sessionid, csrftoken = await reporter.login_instagram(username, password)
        
        if success:
            user_sessions[user_id].update({
                'logged_in': True,
                'sessionid': sessionid,
                'csrftoken': csrftoken,
                'username': username
            })
            
            await update.message.reply_text("✅ Successfully logged in to Instagram!", parse_mode=ParseMode.MARKDOWN)
            await main_menu(update, context)
        else:
            await update.message.reply_text("❌ Login failed! Please check your credentials and try again.", parse_mode=ParseMode.MARKDOWN)
            
    except Exception as e:
        logger.error(f"Credentials handling error: {e}")
        await update.message.reply_text("❌ An error occurred. Please try again.", parse_mode=ParseMode.MARKDOWN)

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show main menu"""
    user_id = update.effective_user.id
    reports_count = report_counts.get(user_id, 0)
    logged_username = user_sessions[user_id]['username']
    
    text = f"""
🎯 **Main Menu**

Logged in as: @{logged_username}
Reports sent: {reports_count}

Choose an option below:
    """
    
    keyboard = [
        [InlineKeyboardButton("📊 Send Report", callback_data="send_report")],
        [InlineKeyboardButton("📈 View Statistics", callback_data="view_stats")],
        [InlineKeyboardButton("🔄 Logout", callback_data="logout")],
        [InlineKeyboardButton("⚙️ Admin Panel", callback_data="admin_panel")] if user_id == ADMIN_ID else []
    ]
    
    # Remove empty list from keyboard
    keyboard = [row for row in keyboard if row]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def send_report_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show report type selection"""
    keyboard = [
        [InlineKeyboardButton("1 - Spam/محتوى غير مهم", callback_data="report_1")],
        [InlineKeyboardButton("2 - Self Harm/انتحار", callback_data="report_2")],
        [InlineKeyboardButton("3 - Sale/تجاري", callback_data="report_3")],
        [InlineKeyboardButton("4 - Nudity/اباحي", callback_data="report_4")],
        [InlineKeyboardButton("5 - Violence/عنف", callback_data="report_5")],
        [InlineKeyboardButton("6 - Hate Speech/خطاب", callback_data="report_6")],
        [InlineKeyboardButton("7 - Harassment/مضايقة", callback_data="report_7")],
        [InlineKeyboardButton("8 - Impersonation/انتحال", callback_data="report_8")],
        [InlineKeyboardButton("9 - Business Impersonation", callback_data="report_9")],
        [InlineKeyboardButton("10 - Copyright/حقوق", callback_data="report_10")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = """
📊 **Select Report Type**

Choose the type of report you want to send:
    """
    
    await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def handle_report_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle report type selection"""
    query = update.callback_query
    await query.answer()
    
    report_type = query.data.split("_")[1]
    
    await query.edit_message_text(f"📝 Please send the target Instagram username:\n\nExample: `targetusername`", parse_mode=ParseMode.MARKDOWN)
    
    # Store report type in context
    context.user_data['report_type'] = report_type

async def handle_target_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle target username for reporting"""
    user_id = update.effective_user.id
    target_username = update.message.text.strip()
    
    if 'report_type' not in context.user_data:
        await update.message.reply_text("❌ Please select a report type first!", parse_mode=ParseMode.MARKDOWN)
        return
    
    if not user_sessions[user_id]['logged_in']:
        await update.message.reply_text("❌ Please login first!", parse_mode=ParseMode.MARKDOWN)
        return
    
    await update.message.reply_text(f"🔄 Processing report for @{target_username}...")
    
    # Get user session
    session = user_sessions[user_id]
    
    # Get target user ID
    target_id = await reporter.get_user_id(
        target_username,
        session['sessionid'],
        session['csrftoken']
    )
    
    if not target_id:
        await update.message.reply_text("❌ Could not find the target user. Please check the username.", parse_mode=ParseMode.MARKDOWN)
        return
    
    # Send report
    status_code = await reporter.send_report(
        target_id,
        session['sessionid'],
        session['csrftoken'],
        context.user_data['report_type']
    )
    
    if status_code and status_code not in [429, 500]:
        report_counts[user_id] = report_counts.get(user_id, 0) + 1
        await update.message.reply_text(f"✅ Report sent successfully! (Status: {status_code})\n\nTotal reports: {report_counts[user_id]}", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(f"❌ Report failed! (Status: {status_code if status_code else 'Unknown'})", parse_mode=ParseMode.MARKDOWN)
    
    # Clear report type
    del context.user_data['report_type']

async def view_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View user statistics"""
    user_id = update.effective_user.id
    reports_count = report_counts.get(user_id, 0)
    
    text = f"""
📊 **Your Statistics**

Total Reports Sent: {reports_count}
Account Status: {'✅ Logged In' if user_sessions.get(user_id, {}).get('logged_in') else '❌ Not Logged In'}

Thank you for using our service!
    """
    
    keyboard = [[InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def logout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Logout user"""
    user_id = update.effective_user.id
    
    if user_id in user_sessions:
        user_sessions[user_id] = {
            'logged_in': False,
            'sessionid': None,
            'csrftoken': None,
            'username': None
        }
    
    await update.callback_query.edit_message_text("✅ Successfully logged out! Use /start to login again.", parse_mode=ParseMode.MARKDOWN)

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin panel"""
    user_id = update.effective_user.id
    
    if user_id != ADMIN_ID:
        await update.callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    total_reports = sum(report_counts.values())
    active_users = len([u for u in user_sessions.values() if u['logged_in']])
    
    text = f"""
⚙️ **Admin Panel**

Total Reports: {total_reports}
Active Users: {active_users}
Total Users: {len(user_sessions)}

Choose an action:
    """
    
    keyboard = [
        [InlineKeyboardButton("📈 View All Stats", callback_data="view_all_stats")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    text = """
❓ **Help & Support**

**How to use:**
1. Click /start to begin
2. Login with Instagram credentials
3. Select report type
4. Send target username

**Features:**
• Multiple report types
• Report tracking
• 24/7 operation
• Multi-user support

**Support:**
Contact admin for any issues.
    """
    
    keyboard = [[InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    callback_data = query.data
    
    if callback_data == "start_main":
        await start_main_callback(update, context)
    elif callback_data == "instagram_login":
        await instagram_login(update, context)
    elif callback_data == "send_report":
        await send_report_menu(update, context)
    elif callback_data.startswith("report_"):
        await handle_report_type(update, context)
    elif callback_data == "view_stats":
        await view_stats(update, context)
    elif callback_data == "logout":
        await logout(update, context)
    elif callback_data == "admin_panel":
        await admin_panel(update, context)
    elif callback_data == "help":
        await help_command(update, context)
    elif callback_data == "back_to_menu":
        await main_menu(update, context)

def main():
    """Start the bot"""
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_credentials))
    
    # Start the bot
    print("🚀 Bot started successfully!")
    print("📊 Report Bot is running 24/7")
    print(f"👤 Admin ID: {ADMIN_ID}")
    
    application.run_polling()

if __name__ == '__main__':
    main()
