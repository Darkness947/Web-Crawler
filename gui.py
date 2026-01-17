import logging
import threading
import queue
import time
from flask import Flask, render_template, request, Response, jsonify
from crawler_engine.crawler import CrawlerEngine
from crawler_engine.logging_config import setup_logging

app = Flask(__name__)

# --- Log Streaming Setup ---
log_queue = queue.Queue()

class QueueHandler(logging.Handler):
    def emit(self, record):
        try:
            msg = self.format(record)
            log_queue.put(msg)
        except Exception:
            self.handleError(record)

# Setup root logger to feed into the queue
logger = setup_logging(logging.DEBUG, "crawler.log")
queue_handler = QueueHandler()
queue_handler.setFormatter(logging.Formatter('[%(levelname)s] %(message)s'))
logger.addHandler(queue_handler)

# --- Crawler Control ---
crawler_thread = None
crawler_bot = None
stop_event = threading.Event()

def run_crawler(url, depth, delay, db, domain_lock):
    global crawler_bot
    try:
        crawler_bot = CrawlerEngine(
            start_url=url, 
            max_depth=depth, 
            db_path=db, 
            delay=delay
        )
        # Note: PolitenessPolicy in crawler.py defaults to True, we could expose it if needed
        # crawler_bot.policy.domain_lock = domain_lock 
        
        logger.info("Initializing UI Crawl...")
        crawler_bot.run()
    except Exception as e:
        logger.error(f"Thread Error: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_crawl():
    global crawler_thread
    
    if crawler_thread and crawler_thread.is_alive():
        return jsonify({"status": "error", "message": "Crawler is already running"}), 400
        
    data = request.json
    url = data.get('url')
    depth = int(data.get('depth', 2))
    delay = float(data.get('delay', 1.0))
    # db = data.get('db', 'gui_data.db') 
    # Use a fixed DB for GUI or generate one? Let's use a standard one.
    db = "gui_crawl.db"
    
    crawler_thread = threading.Thread(
        target=run_crawler,
        args=(url, depth, delay, db, True)
    )
    crawler_thread.daemon = True
    crawler_thread.start()
    
    return jsonify({"status": "success", "message": "Crawler started"})

@app.route('/api/stop', methods=['POST'])
def stop_crawl():
    # Since the current Crawler implementation doesn't have a 'stop' flag exposed easily
    # (it runs in a while loop), we'd need to modify CrawlerEngine to check a flag.
    # For now, we unfortunately can't safely kill a thread in Python.
    # FUTURE IMPROVEMENT: Add self.running flag to CrawlerEngine.
    logger.warning("Stop function requested but soft-stop not implemented in Engine yet. Wait for completion.")
    return jsonify({"status": "warning", "message": "Soft stop signal sent (Not fully implemented)"})

@app.route('/stream')
def stream_logs():
    def generate():
        while True:
            try:
                # Non-blocking get
                msg = log_queue.get(timeout=1.0)
                yield f"data: {msg}\n\n"
            except queue.Empty:
                # Send heartbeat to keep connection alive
                yield f"data: HB\n\n"
    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    # Run slightly different port to avoid conflicts
    print("Starship Ready. Access at http://localhost:5000")
    app.run(debug=True, use_reloader=False)
