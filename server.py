import socket
import threading
import time
import os

players = []
player_id = 0
lock = threading.Lock()

def handle_client(conn, addr, pid):
    print(f"[{pid}] Player connected")
    conn.send(f"CONNECTED:{pid}\n".encode())
    
    with lock:
        if len(players) < 2:
            conn.send("WAITING\n".encode())
    
    # Ждем второго игрока
    while True:
        with lock:
            if len(players) >= 2:
                break
        time.sleep(1)
    
    # Отправляем обоим игрокам сигнал начала
    conn.send("MATCH_START\n".encode())
    print(f"[{pid}] Match started")
    
    # Просто пересылаем всё, что приходит
    while True:
        try:
            data = conn.recv(1024).decode()
            if not data:
                break
            print(f"[{pid}] Got: {data}")
            with lock:
                for p in players:
                    if p[0] != conn:
                        p[0].send(data.encode())
        except:
            break
    
    with lock:
        players.remove((conn, pid))
    print(f"[{pid}] Disconnected")

def start_server():
    port = int(os.environ.get("PORT", 8889))
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', port))
    server.listen(2)
    
    print(f"SERVER ON PORT {port}")
    print("WAITING FOR PLAYERS...")
    
    global player_id
    while True:
        conn, addr = server.accept()
        player_id += 1
        with lock:
            players.append((conn, player_id))
        print(f"Player {player_id} connected")
        threading.Thread(target=handle_client, args=(conn, addr, player_id), daemon=True).start()

start_server()
