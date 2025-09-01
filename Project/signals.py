from PyQt5.QtCore import QObject, pyqtSignal

class WorkerSignals(QObject):
    coord_received = pyqtSignal(float, float, float)
    status_update = pyqtSignal(str, str)
