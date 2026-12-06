import os
import socket
import threading
import tkinter as tk
from http.server import HTTPServer, BaseHTTPRequestHandler
import cgi

PORT = 8080
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "FlashShare")
os.makedirs(SAVE_DIR, exist_ok=True)

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

class FlashShareHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        html = f"""
        <html>
        <head>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>FlashShare PC</title>
            <style>
                body {{ font-family: sans-serif; background: #121212; color: white; text-align: center; padding: 30px; }}
                .box {{ background: #1e1e1e; padding: 25px; border-radius: 15px; max-width: 400px; margin: auto; }}
                input[type=file] {{ margin: 20px 0; color: white; }}
                button {{ background: #00e676; color: black; border: none; padding: 12px 25px; font-size: 16px; border-radius: 8px; font-weight: bold; cursor: pointer; }}
            </style>
        </head>
        <body>
            <div class="box">
                <h2>⚡ FlashShare PC</h2>
                <p>Send files from your phone to PC</p>
                <form method="POST" enctype="multipart/form-data">
                    <input type="file" name="file" multiple required><br>
                    <button type="submit">Send to PC</button>
                </form>
            </div>
        </body>
        </html>
        """
        self.wfile.write(html.encode("utf-8"))

    def do_POST(self):
        form = cgi.FieldStorage(
            fp=self.rfile,
            headers=self.headers,
            environ={'REQUEST_METHOD': 'POST', 'CONTENT_TYPE': self.headers['Content-Type']}
        )
        files = form['file'] if isinstance(form['file'], list) else [form['file']]
        saved_names = []
        for item in files:
            if item.filename:
                filepath = os.path.join(SAVE_DIR, os.path.basename(item.filename))
                with open(filepath, 'wb') as f:
                    f.write(item.file.read())
                saved_names.append(item.filename)
        
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"<h2 style='font-family:sans-serif;text-align:center;margin-top:50px;color:green;'>Sent Successfully!</h2>")
        if saved_names and app_instance:
            app_instance.log_message(f"Received: {', '.join(saved_names)}")

class FlashShareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FlashShare for Windows")
        self.root.geometry("450x380")
        self.root.configure(bg="#121212")

        tk.Label(root, text="⚡ FlashShare PC", font=("Segoe UI", 18, "bold"), bg="#121212", fg="#00e676").pack(pady=15)
        
        ip = get_local_ip()
        tk.Label(root, text="Open this link on your Phone Browser:", font=("Segoe UI", 10), bg="#121212", fg="#aaaaaa").pack()
        
        url_entry = tk.Entry(root, font=("Consolas", 14, "bold"), justify="center", bg="#1e1e1e", fg="white", bd=0)
        url_entry.insert(0, f"http://{ip}:{PORT}")
        url_entry.configure(state="readonly")
        url_entry.pack(pady=8, ipadx=10, ipady=6)

        tk.Button(root, text="📂 Open Received Files Folder", font=("Segoe UI", 11, "bold"), bg="#2979ff", fg="white", bd=0, padx=15, pady=8, command=self.open_folder).pack(pady=10)

        self.log_box = tk.Text(root, height=8, width=50, bg="#1e1e1e", fg="#00e676", font=("Consolas", 9), bd=0)
        self.log_box.pack(pady=10, padx=20)
        self.log_message(f"Server started at http://{ip}:{PORT}")
        self.log_message(f"Files save to: {SAVE_DIR}")

    def log_message(self, msg):
        self.log_box.insert(tk.END, f"> {msg}\n")
        self.log_box.see(tk.END)

    def open_folder(self):
        os.startfile(SAVE_DIR)

def start_server():
    server = HTTPServer(("0.0.0.0", PORT), FlashShareHandler)
    server.serve_forever()

app_instance = None
if __name__ == "__main__":
    threading.Thread(target=start_server, daemon=True).start()
    root = tk.Tk()
    app_instance = FlashShareApp(root)
    root.mainloop()
