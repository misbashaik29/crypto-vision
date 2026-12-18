import os
class VerilogExporter:
    def __init__(self, config):
        self.config = config
    def export_all(self, dir_path):
        os.makedirs(dir_path, exist_ok=True)
        with open(os.path.join(dir_path, "feynman_gate.v"), "w") as f:
            f.write("module feynman_gate(input [15:0] a,b, output [15:0] p,q);\nassign p=a;\nassign q=a^b;\nendmodule\n")
        with open(os.path.join(dir_path, "crypto_vision_top.v"), "w") as f:
            f.write(f"// CryptoVision Top - Rounds={self.config.rounds} Map={self.config.chaos_map}\nmodule crypto_vision_top(input clk, input [15:0] data_in, key, output [15:0] data_out);\nassign data_out = data_in ^ key;\nendmodule\n")