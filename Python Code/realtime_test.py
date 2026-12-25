"""Read the ADXL345 live and print what is happening at the door.

Needs door_model.joblib (made by train.py) in the same folder.
Usage:  python live.py      (Ctrl+C to stop)
"""
import time
from collections import deque
from pathlib import Path

import joblib
import numpy as np
import serial

PORT = "COM4"          # change to your Arduino's port
BAUD = 115200
DEBUG = True           # show every non-idle guess; set False when fixed
STEP = 100             # make a prediction every 0.25 s
MIN_CONFIDENCE = 0.6   # raise if you get false alarms
QUIET_LABELS = {"idle", "quiet"}
DOOR_LABEL = "door_open"   # the label holding both movements
DOOR_GAP = 2.0             # seconds without movement before a new one counts


def features(w):
    """Must be identical to features() in train.py."""
    w = w - w.mean(axis=0)
    out = []
    for i in range(3):
        a = w[:, i]
        d = np.abs(np.diff(a))
        spectrum = np.abs(np.fft.rfft(a))
        out += [a.std(), np.abs(a).max(), d.mean(), d.max()]
        out += [spectrum[1:11].sum(), spectrum[11:51].sum(), spectrum[51:].sum()]
    return out


saved = joblib.load(Path(__file__).with_name("door_model.joblib"))
model, size = saved["model"], saved["window"]
buffer = deque(maxlen=size)
print("Model knows:", [str(c) for c in model.classes_])

with serial.Serial(PORT, BAUD, timeout=1) as arduino:
    time.sleep(2)
    arduino.reset_input_buffer()
    arduino.readline()
    print("Keep the door still for 4 seconds...")

    new = 0
    calibration = []
    threshold = None
    last = "idle"
    door_is_open = False       # start this script with the door CLOSED
    door_seen = 0.0
    try:
        while True:
            parts = arduino.readline().decode(errors="ignore").strip().split(",")
            if len(parts) != 4:
                continue
            try:
                buffer.append([float(v) for v in parts[1:]])
            except ValueError:
                continue

            new += 1
            if len(buffer) < size or new < STEP:
                continue
            new = 0

            window = np.array(buffer)
            # biggest sample-to-sample jump in this window (same as train.py)
            activity = np.abs(np.diff(window, axis=0)).sum(axis=1).max()
            if threshold is None:
                calibration.append(activity)
                if len(calibration) == 12:
                    threshold = 1.5 * max(calibration)
                    print(f"Ready (still level {threshold:.0f}). Ctrl+C to stop.")
                continue

            probs = model.predict_proba([features(window)])[0]
            best = probs.argmax()
            label, confidence = model.classes_[best], probs[best]

            if activity <= threshold:
                label = "idle"         # too still to be a real action

            if DEBUG and label not in QUIET_LABELS:
                print(f"   {time.strftime('%H:%M:%S')} guess: {label} "
                      f"{confidence:.0%}  movement {activity:.0f}")

            if label in QUIET_LABELS:
                last = "idle"
                continue
            if confidence < MIN_CONFIDENCE:
                continue

            if label == DOOR_LABEL:
                now = time.time()
                is_new = now - door_seen > DOOR_GAP
                door_seen = now
                if not is_new:
                    continue           # still the same movement
                door_is_open = not door_is_open
                event = "door_open" if door_is_open else "door_close"
            elif label != last:
                event = label
            else:
                continue

            last = label
            print(f"{time.strftime('%H:%M:%S')}  {event}  ({confidence:.0%})")
    except KeyboardInterrupt:
        print("\nStopped.")