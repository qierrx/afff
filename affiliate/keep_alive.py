from flask import Flask
from threading import Thread
import os
import logging

# Flask loglarını gizle (Terminali kirletmesin)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is ALIVE and running 7/24! 🚀"

def run():
    # Render'ın verdiği rastgele portu al, yoksa 8080 kullan
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()
