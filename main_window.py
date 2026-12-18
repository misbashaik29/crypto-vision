from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QTabWidget, QStatusBar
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
