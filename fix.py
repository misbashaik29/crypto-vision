import os
# This will create all missing files automatically
os.makedirs("ui/engines/utils", exist_ok=True)
os.makedirs("ui/tabs/widgets", exist_ok=True)
for p in ["ui/__init__.py","ui/engines/__init__.py","ui/engines/utils/__init__.py","ui/tabs/__init__.py","ui/tabs/widgets/__init__.py"]:
    open(p,"w").close()

open("config.py","w").write('''from dataclasses import dataclass, field
THEME = {'bg_surface': '#1e1e2e', 'accent_cyan': '#00d4ff'}
GATE_INFO = {'Feynman': {'inputs': 2, 'quantum_cost': 1, 'desc': 'CNOT'},'Toffoli': {'inputs': 3, 'quantum_cost': 5, 'desc': 'CCNOT'},'Fredkin': {'inputs': 3, 'quantum_cost': 5, 'desc': 'Controlled Swap'},'Peres': {'inputs': 3, 'quantum_cost': 4, 'desc': 'Toffoli + Feynman'},}
TECH_NODES = {'65nm': {'VDD': 1.0, 'Vth_n': 0.28},'45nm': {'VDD': 0.9, 'Vth_n': 0.25},}
@dataclass
class EncryptionConfig:
    chaos_map: str = "Logistic"
    r: float = 3.99
    x0: float = 0.5
    p: float = 0.4
    a: float = 1.4
    b: float = 0.3
    key_seed: int = 12345
    rounds: int = 3
    gate_order: list = field(default_factory=lambda: ["Feynman","Toffoli","Fredkin","Peres"])
    image_size: int = 128
    tech_node: str = "65nm"
    clock_freq_mhz: float = 100.0
@dataclass
class SimResults:
    original_image: object = None
    encrypted_image: object = None
    decrypted_image: object = None
    key_stream: object = None
    gate_traces: object = None
    encryption_time_s: float = 0.0
    lossless: bool = True
''')

open("main.py","w").write('''import sys
from PyQt6.QtWidgets import QApplication
from main_window import MainWindow
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
''')

open("main_window.py","w").write('''from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QTabWidget, QStatusBar
from config import EncryptionConfig, SimResults
from ui.tabs.encryption_lab_tab import EncryptionLabTab
from ui.tabs.gate_analyzer_tab import GateAnalyzerTab
from ui.tabs.chaos_studio_tab import ChaosStudioTab
from ui.tabs.waveform_tab import WaveformTab
from ui.tabs.metrics_tab import MetricsTab
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CryptoVision VLSI Simulator")
        self.setMinimumSize(1200, 700)
        self._config = EncryptionConfig()
        self._results = SimResults()
        self._last_metrics = {}
        central = QWidget(); self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        self._tabs = QTabWidget()
        self._enc_lab = EncryptionLabTab()
        self._gate_analyzer = GateAnalyzerTab()
        self._chaos_studio = ChaosStudioTab()
        self._waveform_tab = WaveformTab()
        self._metrics_tab = MetricsTab()
        self._tabs.addTab(self._enc_lab, "ENCRYPTION LAB")
        self._tabs.addTab(self._gate_analyzer, "GATE ANALYZER")
        self._tabs.addTab(self._chaos_studio, "CHAOS KEY STUDIO")
        self._tabs.addTab(self._waveform_tab, "WAVEFORM VIEWER")
        self._tabs.addTab(self._metrics_tab, "METRICS DASHBOARD")
        layout.addWidget(self._tabs)
        self._enc_lab.simulation_finished.connect(self._on_finished)
        self._enc_lab.metrics_ready.connect(self._on_metrics)
        self._enc_lab.waveform_ready.connect(lambda w: self._waveform_tab.set_waveform(w))
        self._status = QStatusBar(); self.setStatusBar(self._status)
        self._status.showMessage("Ready - Generate Test Image to begin")
    def _on_finished(self, results):
        self._results = results
        self._status.showMessage(f"Encryption complete - {results.encryption_time_s:.3f}s")
    def _on_metrics(self, metrics):
        self._last_metrics = metrics
        self._metrics_tab.update_metrics(metrics, self._results)
        self._status.showMessage(f"Entropy: {metrics.get('entropy_encrypted',0):.2f} | NPCR: {metrics.get('npcr',0):.2f}%")
''')
print("Created config.py, main.py, main_window.py - OK")
print("Now you need to paste other files - I will give next fix file")