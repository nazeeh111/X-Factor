"""Fixed data and preprocessing for the dictionary update comparisons.

Paths below are relative to the experiment root, the parent of proposal.
Only local, pinned photos are read. The images are never embedded in a log.
"""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import imageio.v3 as iio
import numpy as np
from sporco import signal

HOME = Path(__file__).resolve().parents[2]
SPORCO = HOME / "code" / "sporco"
MIR = HOME / "data" / "mir"
COLOR = SPORCO / "sporco" / "data"
PINS = {
    "im65.jpg": "84941b47e7a32bb5cca8a815521c1119dbe489662afbff04738f2f05768effa1",
    "im344.jpg": "c79e5be1b8f13df127cd010414f350b75cf565b323a60295f78b8478400a5b71",
    "im10862.jpg": "85e5f38f5b789b36a8abe4d6ef7b5acf20748503604b17bb189d0a72e5839794",
    "im15086.jpg": "10b12b4ae62e9884320922cd9914e1842f86b4a60f663dfe993cb42dbb8e3e39",
    "barbara.png": "61ce3bead097f17d7359b5466975b91938f5ba03822c3771707e42891576842b",
    "kodim23.png": "34d8f029d2eae3ed37b65e2f94fd2c319923ebfae0fa8bff5f001e2565b7d80f",
    "monarch.png": "c2435a5e37c04658824d26124ab27c3943e7b95b0eeeb27effa6439f81ff5ca9",
    "sail.png": "7b8a3b23c79bf83b233915e2199c190589c40980d54d20eb3bf446a33c6e0461",
    "tulips.png": "6f7fa671ce446f85c47fcda0ba9658f22b9824baf3c1abfae7051448665c37d1",
}


def digest(a):
    return sha256(np.ascontiguousarray(a).view(np.uint8)).hexdigest()


@lru_cache(None)
def photo(name):
    path = (MIR if name.endswith(".jpg") else COLOR) / name
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError("Changed input: " + name)
    pixels = iio.imread(path)
    if pixels.ndim != 3 or pixels.shape[2] != 3 or pixels.dtype != np.uint8:
        raise ValueError("Expected an 8-bit color image")
    return pixels


def patches(k, n, seed, *, source, channels, correlation="natural", dtype=np.float64):
    gen = np.random.default_rng(seed)
    names = [name for name in PINS if name.endswith(".jpg" if source == "mir" else ".png")]
    names = [str(name) for name in gen.permutation(names)]
    crops = []
    extracted = []
    for j in range(k):
        name = names[j % len(names)]
        raw = photo(name)
        for _ in range(500):
            x = int(gen.integers(0, raw.shape[0] - n + 1))
            y = int(gen.integers(0, raw.shape[1] - n + 1))
            data = raw[x:x+n, y:y+n]
            key = dict(photo=name, x=x, y=y, sha256=PINS[name], crop_sha256=digest(data))
            if all(other["crop_sha256"] != key["crop_sha256"] for other in crops):
                break
        else:
            raise ValueError("Ran out of distinct crops")
        crops.append(key)
        rgb = data.astype(dtype)
        if channels == 1:
            data = np.rint(signal.rgb2gray(rgb))[:, :, None]
        else:
            data = rgb[:, :, :channels]
        extracted.append(data / 255)
    values = np.stack(extracted, axis=-1)
    if correlation == "decorrelate":
        # A sensitivity intervention only. Preserve each channel's marginal data.
        values = np.stack([np.roll(values[:, :, c], c, axis=-1) for c in range(channels)], axis=2)
    elif correlation == "copy":
        values = np.repeat(values[:, :, 0:1], channels, axis=2)
    elif correlation != "natural":
        raise ValueError("Unsupported channel perturbation")
    _, s = signal.tikhonov_filter(values, 5.0, 16)
    corr = None
    if channels > 1:
        r = np.corrcoef(np.moveaxis(s, 2, 0).reshape(channels, -1))
        corr = float(np.mean(r[np.triu_indices(channels, k=1)]))
    else:
        s = s[:, :, 0]
    meta = dict(seed=seed, source=source, images=crops, size=n, k=k, channels=channels,
                tikhonov=5, pad=16, channel_test=correlation, mean_correlation=corr,
                dtype=s.dtype.name, shape=list(s.shape), signal_sha256=digest(s))
    return s, meta


def problem(layout, k, n, m, seed, *, channels=3, source=None, dtype=np.float64,
            correlation="natural", support=8):
    gray = layout == "gray"
    channels = 1 if gray else channels
    source = source or ("mir" if gray else "examples")
    s, meta = patches(k, n, seed, source=source, channels=channels,
                      correlation=correlation, dtype=dtype)
    shape = (support, support) + ((channels,) if layout == "vector" else ()) + (m,)
    init_seed = seed + 10000
    d0 = np.random.default_rng(init_seed).standard_normal(shape).astype(dtype)
    meta.update(layout=layout, filters=m, support=support, draw=dict(seed=init_seed, sha256=digest(d0)))
    return s, d0, meta
