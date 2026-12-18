from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QComboBox, QSpinBox, QHBoxLayout
from ui.engines.utils.generator import feynman, toffoli, fredkin, peres

class GateAnalyzerTab(QWidget):
    def __init__(self):
        super().__init__()
        l = QVBoxLayout(self)
        l.addWidget(QLabel("GATE ANALYZER - Feynman / Toffoli / Fredkin / Peres"))
        row = QHBoxLayout()
        self.gate = QComboBox(); self.gate.addItems(["Feynman","Toffoli","Fredkin","Peres"])
        self.a = QSpinBox(); self.a.setMaximum(65535); self.a.setValue(100)
        self.b = QSpinBox(); self.b.setMaximum(65535); self.b.setValue(50)
        self.c = QSpinBox(); self.c.setMaximum(65535); self.c.setValue(20)
        self.btn = QPushButton("Apply Gate"); self.btn.clicked.connect(self.run)
        row.addWidget(self.gate); row.addWidget(QLabel("A:")); row.addWidget(self.a); row.addWidget(QLabel("B:")); row.addWidget(self.b); row.addWidget(QLabel("C:")); row.addWidget(self.c); row.addWidget(self.btn)
        l.addLayout(row)
        self.out = QLabel("Output will appear here")
        l.addWidget(self.out)
        l.addWidget(QLabel("Feynman: (a, a^b) | Toffoli: c ^ (a&b) | Fredkin: swap if a=1 | Peres: Toffoli+Feynman"))
    def run(self):
        g=self.gate.currentText(); a=self.a.value(); b=self.b.value(); c=self.c.value()
        if g=="Feynman": res=feynman(a,b)
        elif g=="Toffoli": res=toffoli(a,b,c)
        elif g=="Fredkin": res=fredkin(a,b,c)
        else: res=peres(a,b,c)
        self.out.setText(f"{g} Input ({a},{b},{c}) -> Output {res}")