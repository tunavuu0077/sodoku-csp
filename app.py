"""Máy chủ HTTP cục bộ: kết nối website và thuật toán CSP."""
import os
import json
from dataclasses import asdict
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from sudoku_solver import METHODS, solve, validate_board

STATIC = Path(__file__).resolve().parent / 'static'

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != '/api/solve':
            self.send_json({'error': 'Không tìm thấy API.'}, 404)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 8192:
                raise ValueError('Kích thước yêu cầu không hợp lệ.')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError('Dữ liệu không hợp lệ.')
            board = data.get('board')
            if not isinstance(board, list) or any(not isinstance(r, list) for r in board):
                raise ValueError('Bảng phải là danh sách các hàng.')
            validate_board(board)
            methods = METHODS if data.get('compare') is True else (data.get('method'),)
            if any(m not in METHODS for m in methods):
                raise ValueError('Phương pháp giải không hợp lệ.')
            results = [dict(method=m, **asdict(solve(board, m))) for m in methods]
            self.send_json({'results': results})
        except (ValueError, TypeError) as exc:
            self.send_json({'error': str(exc)}, 400)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    host = '0.0.0.0' if 'PORT' in os.environ else '127.0.0.1'
    server = ThreadingHTTPServer((host, port), Handler)
    print(f'Sudoku CSP running on port {port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
