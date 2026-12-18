from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QDoubleSpinBox, QHBoxLayout
from ui.engines.utils.generator import logistic_key_stream

class ChaosStudioTab(QWidget):
    def __init__(self):
        super().__init__()
        l=QVBoxLayout(self)
        l.addWidget(QLabel("CHAOS KEY STUDIO - Key Sensitivity Demo"))
        row=QHBoxLayout()
        self.x0=QDoubleSpinBox(); self.x0.setRange(0.01,0.99); self.x0.setValue(0.5)
        self.x1=QDoubleSpinBox(); self.x1.setRange(0.01,0.99); self.x1.setValue(0.51)
        self.btn=QPushButton("Compare x0=0.5 vs 0.51"); self.btn.clicked.connect(self.run)
        row.addWidget(QLabel("x0-1:")); row.addWidget(self.x0); row.addWidget(QLabel("x0-2:")); row.addWidget(self.x1); row.addWidget(self.btn)
        l.addLayout(row)
        self.out=QLabel("Click Compare to see sensitivity")
        l.addWidget(self.out)
        l.addWidget(QLabel("Logistic Map: x(n+1) = r * x(n) * (1-x(n)), r=3.99"))
    def run(self):
        k1=logistic_key_stream(10, x0=self.x0.value())
        k2=logistic_key_stream(10, x0=self.x1.value())
        self.out.setText(f"Key1: {list(k1[:5])}\nKey2: {list(k2[:5])}\nSmall change 0.01 -> Completely different keys = High Sensitivity!")