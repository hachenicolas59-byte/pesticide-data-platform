"""
Desktop launcher for Pesticide Registration Data Platform.
Starts Flask backend in a background thread, then opens a native desktop window.
Falls back to system browser if WebView2 is not available.
"""
import os
import sys
import threading
import time
import webbrowser

# Ensure we can find the app module
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

from app import app


def start_flask():
    """Start Flask server in a daemon thread."""
    import logging
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    app.run(host='127.0.0.1', port=15123, debug=False, use_reloader=False, threaded=True)


def wait_for_server(timeout=15):
    """Wait until Flask is responding."""
    import urllib.request
    start = time.time()
    while time.time() - start < timeout:
        try:
            urllib.request.urlopen('http://127.0.0.1:15123/', timeout=1)
            return True
        except Exception:
            time.sleep(0.3)
    return False


def try_webview():
    """Try to open a native desktop window via pywebview. Returns True on success."""
    try:
        import webview
        webview.create_window(
            title='\u519C\u836F\u767B\u8BB0\u6570\u636E\u68C0\u7D22\u5206\u6790\u5E73\u53F0',
            url='http://127.0.0.1:15123/',
            width=1400,
            height=900,
            min_size=(1000, 600),
            text_select=True,
        )
        webview.start()
        return True
    except Exception:
        return False


def open_browser():
    """Open the app in the system's default browser."""
    webbrowser.open('http://127.0.0.1:15123/')
    # Keep the process alive so Flask keeps serving
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


def main():
    # Start Flask in background
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()

    # Wait for server to be ready
    if not wait_for_server():
        sys.exit(1)

    # Try native window first, fall back to system browser
    if not try_webview():
        open_browser()


if __name__ == '__main__':
    main()
