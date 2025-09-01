import threading
from config import coord_socket

class CoordinatorThread(threading.Thread):
    def __init__(self, signals):
        super().__init__()
        self.signals = signals
        self.running = True

    def run(self):
        while self.running:
            try:
                msg = coord_socket.recv_json()
                self.signals.coord_received.emit(msg["x"], msg["y"], msg["z"])
            except Exception as e:
                self.signals.status_update.emit(f"Coord error: {str(e)}", "red")

    def stop(self):
        self.running = False
