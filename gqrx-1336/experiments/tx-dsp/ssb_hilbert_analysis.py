#!/usr/bin/env python3
import math
import cmath

FS = 48000.0
VOICE_LOW = 300.0
VOICE_HIGH = 3000.0
STEP = 50.0

def hamming(n, length):
    return 0.54 - 0.46 * math.cos(2.0 * math.pi * n / (length - 1))

def hilbert_taps(ntaps):
    if ntaps % 2 == 0:
        raise ValueError("odd taps required")
    h = (ntaps - 1) // 2
    taps = [0.0] * ntaps
    gain = 0.0
    for i in range(1, h + 1):
        if i & 1:
            x = 1.0 / i
            taps[h + i] = x * hamming(h + i, ntaps)
            taps[h - i] = -x * hamming(h - i, ntaps)
            gain = taps[h + i] - gain
    gain = 2.0 * abs(gain)
    return [x / gain for x in taps]

def response(taps, frequency):
    w = 2.0 * math.pi * frequency / FS
    return sum(tap * cmath.exp(-1j * w * n) for n, tap in enumerate(taps))

def image_suppression_db(ntaps, frequency):
    taps = hilbert_taps(ntaps)
    h = (ntaps - 1) // 2
    w = 2.0 * math.pi * frequency / FS
    delay = cmath.exp(-1j * w * h)
    hilbert = response(taps, frequency)
    positive = 0.5 * (delay + 1j * hilbert)
    negative = 0.5 * (delay.conjugate() + 1j * hilbert.conjugate())
    p1 = abs(positive) ** 2
    p2 = abs(negative) ** 2
    wanted = max(p1, p2)
    image = max(min(p1, p2), 1e-300)
    return 10.0 * math.log10(wanted / image)

for ntaps in (129, 257, 511):
    f = VOICE_LOW
    values = []
    while f <= VOICE_HIGH + 1e-9:
        values.append((f, image_suppression_db(ntaps, f)))
        f += STEP
    worst_f, worst = min(values, key=lambda item: item[1])
    delay_ms = ((ntaps - 1) / 2.0) / FS * 1000.0
    print("ntaps=%d group_delay_ms=%.6f worst_image_suppression_db=%.6f at_hz=%.1f" % (ntaps, delay_ms, worst, worst_f))
