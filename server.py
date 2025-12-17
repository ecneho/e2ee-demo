from Payload import Payload, Client
from dotenv import load_dotenv
import jsonpickle
import threading
import socket
import os

load_dotenv()
address = os.getenv("ADDRESS")
port = int(os.getenv("PORT"))
connections = []
clients = {}

lock = threading.Lock()
def client_loop(conn, addr):
    while True:
        try:
            data = conn.recv(4096)
            if not data:
                pass

            payload = jsonpickle.decode(data.decode())
            match payload:
                case Payload.Message() as message:
                    print("-> MSG")
                    print(message.content)
                case Payload.Sync() as sync:
                    print("-> SYN")
                    print("<- TBL")
                    new_data = Payload.Table(table = clients)
                    data = jsonpickle.encode(new_data).encode()
                    conn.sendall(data)
                    clients[addr] = (
                        Client(
                            username = sync.username,
                            public_key = sync.public_key,
                        )
                    )
                    key = Payload.Key(
                        username = sync.username,
                        public_key = sync.public_key,
                    )
                    data = jsonpickle.encode(key).encode()
                    with lock:
                        for c in (c for c in connections if c is not conn):
                            if c != conn:
                                c.sendall(data)
                    continue
                case Payload.Finish():
                    print("-> FIN")
                    print("Disconnected:", addr)
                    client = clients.pop(addr)
                    print ("<- RMV")
                    new_data = Payload.Remove(
                        username = client.username
                    )
                    data = jsonpickle.encode(new_data).encode()

            with lock:
                for c in connections:
                    if c != conn:
                        c.sendall(data)
        except (ConnectionResetError, OSError):
            break
    with lock:
        connections.remove(conn)
    conn.close()

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind((address, port))
sock.listen()
print("Server listening on", sock.getsockname())

while True:
    conn, addr = sock.accept()
    print("Connected:", addr)
    with lock:
        connections.append(conn)
    threading.Thread(target=client_loop, args=(conn, addr), daemon=True).start()
