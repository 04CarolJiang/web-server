import socket
import os
import threading
import time
import email.utils

WEB_ROOT = 'www'
PORT = 8080
log_lock = threading.Lock()

def log_request(client_ip, request_line, status_code):
    with log_lock:
        with open('server.log', 'a') as f:
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"{client_ip} - - [{timestamp}] \"{request_line}\" {status_code}\n")

def get_content_type(filename):
    if filename.endswith('.html'):
        return 'text/html'
    elif filename.endswith('.jpg') or filename.endswith('.jpeg'):
        return 'image/jpeg'
    elif filename.endswith('.png'):
        return 'image/png'
    elif filename.endswith('.css'):
        return 'text/css'
    elif filename.endswith('.js'):
        return 'application/javascript'
    else:
        return 'application/octet-stream'

def handle_client(client_socket, client_addr):
    client_ip = client_addr[0]
    
    client_socket.settimeout(5)
    
    while True:
        try:
            request_data = client_socket.recv(4096).decode('utf-8', errors='ignore')
        except socket.timeout:
            break
        if not request_data:
            break
        
        
        lines = request_data.split('\r\n')
        if not lines:
            break
        request_line = lines[0]
        parts = request_line.split()
        if len(parts) < 2:
            
            response = "HTTP/1.1 400 Bad Request\r\n\r\n"
            client_socket.sendall(response.encode())
            log_request(client_ip, request_line, 400)
            break
        
        method = parts[0]
        path = parts[1]
        # http_version = parts[2] if len(parts) > 2 else 'HTTP/1.1'
        
        
        headers = {}
        for line in lines[1:]:
            if ': ' in line:
                key, value = line.split(': ', 1)
                headers[key] = value
        
        
        if method not in ['GET', 'HEAD']:
            response = "HTTP/1.1 405 Method Not Allowed\r\nAllow: GET, HEAD\r\n\r\n"
            client_socket.sendall(response.encode())
            log_request(client_ip, request_line, 405)
            break
        
        
        if '..' in path:
            response = "HTTP/1.1 403 Forbidden\r\n\r\n"
            client_socket.sendall(response.encode())
            log_request(client_ip, request_line, 403)
            break
        
        
        if path == '/':
            filename = 'index.html'
        else:
            filename = path[1:]  
        filepath = os.path.join(WEB_ROOT, filename)
        
        
        if not os.path.exists(filepath):
            response = "HTTP/1.1 404 Not Found\r\n\r\n"
            client_socket.sendall(response.encode())
            log_request(client_ip, request_line, 404)
            break
        
        
        file_stat = os.stat(filepath)
        last_modified = file_stat.st_mtime
        last_modified_str = email.utils.formatdate(last_modified, usegmt=True)
        content_type = get_content_type(filename)
        file_size = file_stat.st_size
        
        
        if_modified_since = headers.get('If-Modified-Since')
        if if_modified_since:
            try:
                client_time = email.utils.parsedate_to_datetime(if_modified_since).timestamp()
                if last_modified <= client_time:
                    
                    response = "HTTP/1.1 304 Not Modified\r\n"
                    response += f"Last-Modified: {last_modified_str}\r\n"
                    response += "\r\n"
                    client_socket.sendall(response.encode())
                    log_request(client_ip, request_line, 304)
                    
                    conn_h = headers.get('Connection', '').lower()
                    if conn_h == 'close':
                        break
                    else:
                        continue  
            except:
                pass
    
        content_type = get_content_type(filename)
        file_size = file_stat.st_size
        
        if method == 'HEAD':
            content = b''
        else:
            with open(filepath, 'rb') as f:
                content = f.read()
       
       
        response_line = f"HTTP/1.1 200 OK\r\n"
        headers_str = f"Content-Type: {content_type}\r\n"
        headers_str += f"Content-Length: {file_size}\r\n"
        headers_str += f"Last-Modified: {last_modified_str}\r\n"
        headers_str += f"Connection: keep-alive\r\n"  
        headers_str += "\r\n"
        response = response_line + headers_str
        client_socket.sendall(response.encode() + content)
        log_request(client_ip, request_line, 200)
        
        
        conn_h = headers.get('Connection', '').lower()
        if conn_h == 'close':
            break
        
    
    client_socket.close()

def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('127.0.0.1', 8080))
    server_socket.listen(5)
    print("Multi-threaded Web Server running on http://127.0.0.1:8080")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            client_socket, client_addr = server_socket.accept()
            thread = threading.Thread(target=handle_client, args=(client_socket, client_addr))
            thread.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server_socket.close()

if __name__ == '__main__':
    main()








