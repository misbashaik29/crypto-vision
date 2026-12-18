import numpy as np

# ---------- REVERSIBLE GATES ----------
def feynman(a, b):
    return a, (a ^ b) & 0xFFFF

def toffoli(a, b, c):
    return a, b, (c ^ (a & b)) & 0xFFFF

def fredkin(a, b, c):
    if a & 1:
        return a, c, b
    return a, b, c

def peres(a, b, c):
    return a, (a ^ b) & 0xFFFF, (c ^ (a & b)) & 0xFFFF

def permute_16bit(x):
    y = 0
    for i in range(16):
        if (x >> i) & 1:
            y |= 1 << (15 - i)
    return y

# ---------- CHAOS MAPS ----------
def logistic_key_stream(n, r=3.99, x0=0.5, seed=12345):
    np.random.seed(seed)
    x = x0
    out = np.zeros(n, dtype=np.uint16)
    for i in range(n):
        x = r * x * (1 - x)
        out[i] = int(x * 65535) & 0xFFFF
    return out

def pwlcm_key_stream(n, p=0.4, x0=0.5, seed=12345):
    x = x0
    out = np.zeros(n, dtype=np.uint16)
    for i in range(n):
        if x < p:
            x = x / p
        else:
            x = (1 - x) / (1 - p)
        out[i] = int(x * 65535) & 0xFFFF
    return out

def henon_key_stream(n, a=1.4, b=0.3, x0=0.5, seed=12345):
    x, y = x0, 0.0
    out = np.zeros(n, dtype=np.uint16)
    for i in range(n):
        x_new = 1 - a * x * x + y
        y = b * x
        x = x_new
        out[i] = int(abs(x) * 65535) % 65536
    return out

def get_key_stream(config, n):
    if config.chaos_map == "PWLCM":
        return pwlcm_key_stream(n, p=config.p, x0=config.x0, seed=config.key_seed)
    elif config.chaos_map == "Henon":
        return henon_key_stream(n, a=config.a, b=config.b, x0=config.x0, seed=config.key_seed)
    else:
        return logistic_key_stream(n, r=config.r, x0=config.x0, seed=config.key_seed)

# ---------- ENCRYPT / DECRYPT ----------
def encrypt_pixel(pixel, key):
    hi = (pixel >> 8) & 0xFF
    lo = pixel & 0xFF
    k_lo = key & 0xFF
    k_hi = (key >> 8) & 0xFF
    _, lo = feynman(hi, lo)
    _, _, lo = toffoli(hi, k_lo, lo)
    _, hi, lo = fredkin(k_lo, hi, lo)
    _, lo, _ = peres(hi, lo, k_hi)
    x = ((hi << 8) | lo) & 0xFFFF
    x = permute_16bit(x)
    x = (x ^ key) & 0xFFFF
    return x

def decrypt_pixel(pixel, key):
    x = (pixel ^ key) & 0xFFFF
    x = permute_16bit(x)
    hi = (x >> 8) & 0xFF
    lo = x & 0xFF
    k_lo = key & 0xFF
    k_hi = (key >> 8) & 0xFF
    _, lo, _ = peres(hi, lo, k_hi)
    _, hi, lo = fredkin(k_lo, hi, lo)
    _, _, lo = toffoli(hi, k_lo, lo)
    _, lo = feynman(hi, lo)
    return ((hi << 8) | lo) & 0xFFFF

def encrypt_image(image, config):
    flat = image.flatten()
    keys = get_key_stream(config, len(flat))
    enc = np.zeros_like(flat, dtype=np.uint16)
    for r in range(config.rounds):
        for i in range(len(flat)):
            k = int(keys[i]) ^ (r * 7919)
            k = k & 0xFFFF
            val = flat[i] if r == 0 else enc[i]
            enc[i] = encrypt_pixel(int(val), k)
    return enc.reshape(image.shape), keys

def decrypt_image(enc_image, config, keys):
    flat = enc_image.flatten()
    cur = flat.copy()
    for r in reversed(range(config.rounds)):
        for i in range(len(flat)):
            k = int(keys[i]) ^ (r * 7919)
            k = k & 0xFFFF
            cur[i] = decrypt_pixel(int(cur[i]), k)
    return cur.reshape(enc_image.shape)

# ---------- METRICS ----------
def calc_metrics(orig, enc, dec):
    orig_f = orig.astype(float)
    enc_f = enc.astype(float)
    mse_enc = float(np.mean((orig_f - enc_f) ** 2))
    psnr_enc = float(20 * np.log10(65535 / np.sqrt(mse_enc))) if mse_enc != 0 else 999.0
    mse_dec = float(np.mean((orig_f - dec.astype(float)) ** 2))
    diff = (orig != enc)
    npcr = float(np.mean(diff) * 100)
    uaci = float(np.mean(np.abs(orig_f - enc_f) / 65535.0) * 100)
    hist, _ = np.histogram(enc, bins=256, range=(0, 65535))
    p = hist / hist.sum()
    p = p[p > 0]
    entropy = float(-np.sum(p * np.log2(p)))
    corr = float(np.corrcoef(orig_f.flatten()[:10000], enc_f.flatten()[:10000])[0, 1])
    return {
        'mse_encrypted': mse_enc, 'psnr_encrypted': psnr_enc,
        'mse_decrypted': mse_dec, 'npcr': npcr, 'uaci': uaci,
        'entropy_encrypted': entropy, 'correlation': corr,
        'lossless': bool(np.array_equal(orig, dec))
    }
    return ((hi << 8) | lo) & 0xFFFF