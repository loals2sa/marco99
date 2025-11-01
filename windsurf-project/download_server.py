import http.server
import socketserver
import os
import webbrowser
from pathlib import Path

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

def start_server():
    """Start local server to download files"""
    
    os.chdir('/home/fouad/CascadeProjects/windsurf-project')
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"🚀 Server started at: http://localhost:{PORT}")
        print(f"📁 Download your files from: http://localhost:{PORT}/telegram_bot_complete.zip")
        print(f"🖼️  Image file: http://localhost:{PORT}/photo_2025-11-01_11-31-43.jpg")
        print(f"📄 Instructions: http://localhost:{PORT}/DEPLOY_NOW.txt")
        print("\n📋 **Files Available for Download:**")
        print("✅ telegram_bot_complete.zip - All files in one")
        print("✅ DEPLOY_NOW.txt - Quick instructions")
        print("✅ telegram_report_bot.py - Main bot file")
        print("✅ requirements.txt - Dependencies")
        print("✅ photo_2025-11-01_11-31-43.jpg - Welcome image")
        print("\n🛑 Press Ctrl+C to stop server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped")
            httpd.shutdown()

if __name__ == "__main__":
    start_server()
