from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
class MetricsWidget(QWidget):
    def __init__(self):
        super().__init__()
        l=QVBoxLayout(self); l.addWidget(QLabel("Metrics Widget"))