import http.server
import socketserver
import socket
import os
import json

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

class EFLAppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        if self.path == '/api/sync':
            sync_file = os.path.join(DIRECTORY, "..", "efl_phone_sync.json")
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            if os.path.exists(sync_file):
                with open(sync_file, "r", encoding="utf-8") as f:
                    self.wfile.write(f.read().encode('utf-8'))
            else:
                self.wfile.write(b'{}')
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/sync':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Save to sync file
            sync_file = os.path.join(DIRECTORY, "..", "efl_phone_sync.json")
            with open(sync_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # Respond OK
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'{"status":"success","message":"Synced to PC successfully!"}')
        else:
            self.send_error(404, "Endpoint not found")

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

if __name__ == "__main__":
    local_ip = get_local_ip()
    print("=" * 60)
    print("📱 EFL x APTIS B2 - MOBILE APP SERVER CHO ĐIỆN THOẠI ANDROID")
    print("=" * 60)
    print(f"\n👉 1. Trên điện thoại Android (cùng Wi-Fi), mở trình duyệt Chrome và truy cập:")
    print(f"      http://{local_ip}:{PORT}")
    print(f"\n👉 2. Bấm vào dấu 3 chấm góc trên Chrome -> Chọn 'Cài đặt ứng dụng' (hoặc 'Thêm vào màn hình chính')")
    print(f"      App sẽ xuất hiện như một ứng dụng độc lập trên điện thoại của bạn!")
    print(f"\n👉 3. Trên máy tính này, bạn cũng có thể mở trực tiếp tại:")
    print(f"      http://localhost:{PORT}")
    print("=" * 60)
    print("Máy chủ đang chạy... Bấm Ctrl+C để dừng.")
    
    with socketserver.TCPServer(("", PORT), EFLAppHandler) as httpd:
        httpd.serve_forever()
