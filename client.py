from utils import encode_payload, decode_payload, get_user, p_print, set_ellipsis
from prompt_toolkit import PromptSession
from Payload import Payload, Client
from dotenv import load_dotenv
import threading
import socket
import sys
import os

# setup start
load_dotenv()
address = os.getenv("ADDRESS")
port = int(os.getenv("PORT"))
session = PromptSession()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((address, port))

username, private_key = get_user(sys.argv[1:][0])
public_key = private_key # derives from private key
# setup end

s.sendall(encode_payload(
    Payload.Sync(
        username=username,
        public_key=public_key
    )
))

print("[+] Connected to server")
exit_event = threading.Event()
users = [
    Client(username=username, public_key=public_key)
]

def show_users():
    p_print("* Active Users:")
    for cl in users:
        p_print(f"- {cl.username} (pk:…{cl.public_key[52:]})")

def handle_table(payload):
    p_print("[TBL recv] Key Table received.")
    show_users()
    values = payload.table.values()
    for cl in values:
        users.append(cl)

def handle_key(payload):
    p_print(f"* User joined: {payload.username}")
    p_print("[KEY recv] User P_Key received.")
    users.append(
        Client(
            username=payload.username,
            public_key=payload.public_key,
        )
    )

def handle_remove(payload):
    p_print("[RMV recv] P_Key Removal received.")
    p_print(f"* User left: {payload.username}")
    global users
    users = [user for user in users if user.username != payload.username]

def handle_message(payload):
    p_print(f"[*] {set_ellipsis(payload.username)}: {payload.content}")

def dispatch_payload(payload):
    match payload:
        case Payload.Table() as table:
            handle_table(table)
        case Payload.Key() as key:
            handle_key(key)
        case Payload.Remove() as remove:
            handle_remove(remove)
        case Payload.Message() as message:
            handle_message(message)

def recv_loop():
    try:
        while not exit_event.is_set():
            data = s.recv(4096)
            if not data:
                continue
            payload = decode_payload(data)
            dispatch_payload(payload)
    except ConnectionAbortedError:
        print("[!] Connection aborted")
    except ConnectionResetError:
        print("[!] Connection reset")
    except OSError:
        print("[!] Connection dropped")
    finally:
        exit_event.set()

def cmd_users():
    show_users()
    return None

def cmd_exit():
    exit_event.set()
    return None

commands = {
    "exit": cmd_exit,
    "users": cmd_users,
}

def parse_input(msg: str):
    cmd = msg.strip().lower()
    if cmd in commands:
        return commands[cmd]()
    else:
        sys.stdout.write("\033[F\033[K")
        print(f"[*] {set_ellipsis(username)}: {msg}")
        return Payload.Message(
            username = username,
            content = msg,
        )

def send_loop():
    try:
        while not exit_event.is_set():
            msg = session.prompt(">> ")
            payload = parse_input(msg)
            if not payload:
                continue
            s.sendall(encode_payload(payload = payload))
    except OSError:
        pass
    except KeyboardInterrupt:
        pass
    finally:
        try:
            s.sendall(encode_payload(payload = Payload.Finish()))
            s.close()
        except ConnectionAbortedError:
            pass
        except ConnectionResetError:
            pass

recv_thread = threading.Thread(target=recv_loop)
send_thread = threading.Thread(target=send_loop)

recv_thread.start()
send_thread.start()

recv_thread.join()
send_thread.join()