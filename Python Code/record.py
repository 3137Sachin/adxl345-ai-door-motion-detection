"""Record accelerometer data from the Arduino into a labeled CSV file.

The Arduino sends one "time_ms,x,y,z" line per sample at 400 Hz. This script
saves SECONDS of samples to <label>_<date>_<time>.csv.

Usage:
    python record.py <label>      e.g. python record.py knock

Settings:
    PORT     serial port of the Arduino (COM4, /dev/cu.usbmodem..., etc.)
    BAUD     must match Serial.begin() in the Arduino sketch
    SECONDS  length of each recording

Requires: pyserial
"""
import sys
import time

import serial  # pip install pyserial

PORT = "COM4"    # change to your Arduino's port
BAUD = 115200    # must match Serial.begin() in the sketch
SECONDS = 10     # length of each recording

label = sys.argv[1] if len(sys.argv) > 1 else "sample"
filename = f"{label}_{time.strftime('%Y%m%d_%H%M%S')}.csv"

with serial.Serial(PORT, BAUD, timeout=1) as arduino:
    time.sleep(2)                  # the board restarts when the port opens
    arduino.reset_input_buffer()
    arduino.readline()             # throw away a possibly partial line

    print(f"Recording '{label}' for {SECONDS} s (Ctrl+C to stop early)...")
    count = 0

    with open(filename, "w") as f:
        f.write("time_ms,x,y,z\n")
        end = time.time() + SECONDS
        try:
            while time.time() < end:
                line = arduino.readline().decode(errors="ignore").strip()
                parts = line.split(",")
                # keep only complete rows of 4 numbers
                if len(parts) == 4 and all(p.lstrip("-").isdigit() for p in parts):
                    f.write(line + "\n")
                    count += 1
        except KeyboardInterrupt:
            pass

print(f"Saved {count} samples to {filename}")