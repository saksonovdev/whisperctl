"""A timeout is not evidence that the local listener has stopped."""
import socket
import sys


def refused(connect=socket.create_connection):
    try:
        with connect(('127.0.0.1', 18765), timeout=4):
            return False
    except ConnectionRefusedError:
        return True


if __name__ == '__main__':
    try:
        if not refused():
            sys.exit('Listener still accepts connections')
    except OSError as exc:
        sys.exit(f'Cannot confirm shutdown: {exc}')
