import requests
import time
from threading import Thread

def keep_alive():
    """Keep the bot alive by making HTTP requests"""
    while True:
        try:
            # This helps keep the Repl awake
            requests.get('https://httpbin.org/get', timeout=10)
            time.sleep(300)  # Ping every 5 minutes
        except:
            time.sleep(60)

# Start keep_alive in background
Thread(target=keep_alive, daemon=True).start()
