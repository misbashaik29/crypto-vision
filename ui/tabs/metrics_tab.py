from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
class MetricsTab(QWidget):
    def __init__(self):
        super().__init__()
        l=QVBoxLayout(self)
        l.addWidget(QLabel("METRICS DASHBOARD"))
        self.lbl=QLabel("Run encryption to see NPCR, UACI, Entropy, Correlation, PSNR, MSE")
        l.addWidget(self.lbl)
    def update_metrics(self, metrics, results):
        txt="\n".join([f"{k}: {v:.4f}" if isinstance(v,float) else f"{k}: {v}" for k,v in metrics.items()])
        self.lbl.setText(txt)