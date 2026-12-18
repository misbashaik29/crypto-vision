from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox, QSpinBox, QDoubleSpinBox, QFileDialog
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt
from PyQt6.QtCore import pyqtSignal
import numpy as np
from PIL import Image
from config import EncryptionConfig, SimResults
from ui.engines.utils.generator import encrypt_image, decrypt_image, calc_metrics
import time

class EncryptionLabTab(QWidget):
    simulation_finished = pyqtSignal(object)
    waveform_ready = pyqtSignal(object)
    metrics_ready = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.config = EncryptionConfig()
        self.results = SimResults()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        self.map_combo = QComboBox(); self.map_combo.addItems(["Logistic","PWLCM","Henon"])
        self.round_spin = QSpinBox(); self.round_spin.setRange(1,10); self.round_spin.setValue(3)
        self.seed_spin = QSpinBox(); self.seed_spin.setRange(1,999999); self.seed_spin.setValue(12345)
        self.x0_spin = QDoubleSpinBox(); self.x0_spin.setRange(0.01,0.99); self.x0_spin.setValue(0.5)
        top.addWidget(QLabel("Map:")); top.addWidget(self.map_combo)
        top.addWidget(QLabel("Rounds:")); top.addWidget(self.round_spin)
        top.addWidget(QLabel("Seed:")); top.addWidget(self.seed_spin)
        top.addWidget(QLabel("x0:")); top.addWidget(self.x0_spin)
        layout.addLayout(top)

        btn_row = QHBoxLayout()
        self.load_btn = QPushButton("Load Image"); self.load_btn.clicked.connect(self._load_image)
        self.gen_btn = QPushButton("Generate Test Image (128x128)"); self.gen_btn.clicked.connect(self._gen_image)
        self.enc_btn = QPushButton("RUN ENCRYPTION"); self.enc_btn.clicked.connect(self._run_encryption)
        self.dec_btn = QPushButton("RUN DECRYPTION"); self.dec_btn.clicked.connect(self._run_decryption)
        btn_row.addWidget(self.load_btn); btn_row.addWidget(self.gen_btn); btn_row.addWidget(self.enc_btn); btn_row.addWidget(self.dec_btn)
        layout.addLayout(btn_row)

        self.status = QLabel("Ready - Generate Test Image")
        layout.addWidget(self.status)
        self.info = QLabel("Original: - | Encrypted: - | Decrypted: -")
        layout.addWidget(self.info)
        self.metrics_label = QLabel("Metrics will appear here after encryption")
        layout.addWidget(self.metrics_label)

        img_row = QHBoxLayout()
        self.orig_label = QLabel("Original"); self.orig_label.setFixedSize(250,250); self.orig_label.setStyleSheet("border:1px solid white;")
        self.enc_label = QLabel("Encrypted"); self.enc_label.setFixedSize(250,250); self.enc_label.setStyleSheet("border:1px solid white;")
        self.dec_label = QLabel("Decrypted"); self.dec_label.setFixedSize(250,250); self.dec_label.setStyleSheet("border:1px solid white;")
        img_row.addWidget(self.orig_label); img_row.addWidget(self.enc_label); img_row.addWidget(self.dec_label)
        layout.addLayout(img_row)

    def _read_config(self):
        self.config.chaos_map = self.map_combo.currentText()
        self.config.rounds = self.round_spin.value()
        self.config.key_seed = self.seed_spin.value()
        self.config.x0 = self.x0_spin.value()

    def _load_image(self):
        path,_ = QFileDialog.getOpenFileName(self,"Load Image","","Images (*.png *.jpg *.bmp)")
        if not path: return
        img = Image.open(path).convert("L").resize((128,128))
        arr = (np.array(img).astype(np.uint16) * 257)
        self.results.original_image = arr
        self.results.encrypted_image = None
        self.results.decrypted_image = None
        self.results.key_stream = None
        self.status.setText(f"Loaded: {path}")
        self.info.setText("Original: (128, 128) | Encrypted: - | Decrypted: -")
        self.metrics_label.setText("Metrics will appear here after encryption")
        self.enc_label.clear(); self.enc_label.setText("Encrypted")
        self.dec_label.clear(); self.dec_label.setText("Decrypted")
        self._show_images()

    def _gen_image(self):
        x = np.arange(128, dtype=np.uint16)
        y = np.arange(128, dtype=np.uint16)[:,None]
        img = ((x.astype(int)*256 + y.astype(int)*256) % 65536).astype(np.uint16)
        self.results.original_image = img
        self.results.encrypted_image = None
        self.results.decrypted_image = None
        self.results.key_stream = None
        self.status.setText("Test Image Generated - 128x128 16-bit")
        self.enc_label.clear(); self.enc_label.setText("Encrypted")
        self.dec_label.clear(); self.dec_label.setText("Decrypted")
        self._show_images()

    def _run_encryption(self):
        if self.results.original_image is None: self._gen_image()
        self._read_config()
        t0=time.time()
        enc, keys = encrypt_image(self.results.original_image, self.config)
        self.results.encrypted_image = enc
        self.results.key_stream = keys
        self.results.encryption_time_s = time.time()-t0
        dec = decrypt_image(enc, self.config, keys)
        self.results.decrypted_image = dec
        metrics = calc_metrics(self.results.original_image, enc, dec)
        self.results.lossless = metrics['lossless']
        self.info.setText(f"Original: {self.results.original_image.shape} | Encrypted: {enc.shape} | Time: {self.results.encryption_time_s:.3f}s")
        self.metrics_label.setText(f"Entropy: {metrics['entropy_encrypted']:.2f} | NPCR: {metrics['npcr']:.2f}% | UACI: {metrics['uaci']:.2f}% | Corr: {metrics['correlation']:.4f} | Lossless: {metrics['lossless']}")
        self.status.setText("Encryption Complete - Lossless Verified!" if metrics['lossless'] else "Encryption Complete")
        self.simulation_finished.emit(self.results)
        self._show_images()
        self.metrics_ready.emit(metrics)
        self.waveform_ready.emit(None)

    def _run_decryption(self):
        if self.results.encrypted_image is None:
            self.status.setText("Run Encryption First!"); return
        self._read_config()
        dec = decrypt_image(self.results.encrypted_image, self.config, self.results.key_stream)
        self.results.decrypted_image = dec
        self.status.setText(f"Decryption Done - Lossless: {np.array_equal(self.results.original_image, dec)}")
        self._show_images()

    def _show_images(self):
        def to_pix(arr):
            a = (arr.astype(float) / 65535.0 * 255).astype(np.uint8)
            img = Image.fromarray(a, mode="L")
            q = QImage(img.tobytes(), img.width, img.height, img.width, QImage.Format.Format_Grayscale8)
            return QPixmap.fromImage(q).scaled(250,250, Qt.AspectRatioMode.KeepAspectRatio)
        if self.results.original_image is not None:
            self.orig_label.setPixmap(to_pix(self.results.original_image))
        if self.results.encrypted_image is not None:
            self.enc_label.setPixmap(to_pix(self.results.encrypted_image))
        if self.results.decrypted_image is not None:
            self.dec_label.setPixmap(to_pix(self.results.decrypted_image))