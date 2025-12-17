from prompt_toolkit.patch_stdout import patch_stdout
import jsonpickle
import sqlite3

from Payload import Payload

def encode_payload(payload: Payload):
    return jsonpickle.encode(payload).encode()

def decode_payload(data):
    return jsonpickle.decode(data.decode())

def p_print(msg):
    with patch_stdout():
        print(msg)

def set_ellipsis(msg, size=7):
    return (msg[:size-1] + "…") if len(msg) > size else msg

# demo storage
def get_user(id):
    conn = sqlite3.connect("database.sqlite")
    record = conn.cursor() \
        .execute("SELECT username, private_key FROM users WHERE id = ?", (id,)) \
        .fetchone()
    conn.close()
    if not record:
        raise ValueError(f"User with id {id} not found")
    return record[0], record[1]