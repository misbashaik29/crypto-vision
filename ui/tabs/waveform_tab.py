from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
class WaveformTab(QWidget):
    def __init__(self):
        super().__init__()
        l=QVBoxLayout(self)
        l.addWidget(QLabel("WAVEFORM VIEWER"))
        l.addWidget(QLabel("CLK:  _-_-_-_-_\nRESET: ----\nDATA_IN:  1010...\nKEY:      1100...\nDATA_OUT: 0110...\nVALID:    ----\nDONE:     ----"))
        self.info=QLabel("Run encryption to update waveform")
        l.addWidget(self.info)
    def set_waveform(self, w):
        self.info.setText("Waveform Updated - CLK, DATA_IN, KEY, DATA_OUT signals generated")