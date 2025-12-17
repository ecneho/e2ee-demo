import time
from dataclasses import dataclass

@dataclass
class Client:
    username: str
    public_key: str

class Type:
    Message = "MSG" # Client to Client: client message
    # Client joins = Ask for the key table
    Sync    = "SYN" # Client to Server: key table sync ask
    Table   = "TBL" # Server to Client: key table sync res
    # Client joins = Add key to the table
    Key     = "KEY" # Server to Client: client public key
    # Client leaves = Remove key from the table
    Finish  = "FIN" # Client to Server: client left
    Remove  = "RMV" # Server to Client: key table clear entry

class Payload:
    class Base:
        def __init__(self, type_: str):
            self._data = {
                "type": type_,
                "timestamp": time.time(),
            }

        def __repr__(self):
            return str(self._data)

        @property
        def type(self) -> str:
            return self._data["type"]

        @property
        def timestamp(self) -> float:
            return self._data["timestamp"]

    class Message(Base):
        def __init__(self, username: str, content: str):
            super().__init__(Type.Message)
            self._data.update({
                "username": username,
                "content": content,
            })

        @property
        def username(self) -> str:
            return self._data["username"]

        @property
        def content(self) -> str:
            return self._data["content"]

    class Sync(Base):
        def __init__(self, username: str, public_key: str):
            super().__init__(Type.Sync)
            self._data.update({
                "username": username,
                "public_key": public_key,
            })

        @property
        def username(self) -> str:
            return self._data["username"]

        @property
        def public_key(self) -> str:
            return self._data["public_key"]

    class Key(Base):
        def __init__(self, username: str, public_key: str):
            super().__init__(Type.Sync)
            self._data.update({
                "username": username,
                "public_key": public_key,
            })

        @property
        def username(self) -> str:
            return self._data["username"]

        @property
        def public_key(self) -> str:
            return self._data["public_key"]

    class Table(Base):
        def __init__(self, table):
            super().__init__(Type.Table)
            self._data.update({
                "table": table,
            })

        @property
        def table(self):
            return self._data["table"]

    class Finish(Base):
        def __init__(self):
            super().__init__(Type.Finish)

    class Remove(Base):
        def __init__(self, username):
            super().__init__(Type.Remove)
            self._data.update({
                "username": username,
            })

        @property
        def username(self):
            return self._data["username"]