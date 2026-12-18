from dataclasses import dataclass, field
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
