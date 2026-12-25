# ADXL345 AI Door Motion Detection

Detects **knocks** and **door open/close** events in real time using an ADXL345
accelerometer, an Arduino and a Random Forest classifier written in Python.

## How it works

```
ADXL345 --I2C--> Arduino --USB serial--> Python --> knock / door_open / door_close
```

1. The Arduino samples acceleration on three axes at 400 Hz.
2. Python cuts the stream into 1-second windows.
3. Each window is reduced to time and frequency features.
4. A Random Forest classifies it as `idle`, `knock` or `door_open` (door movement).
5. Door movements alternate between `door_open` and `door_close`.

## Hardware

- Arduino Uno or Nano
- ADXL345 accelerometer breakout
- USB data cable

| ADXL345 | Arduino |
|---|---|
| VCC | 3.3V |
| GND | GND |
| SDA | A4 |
| SCL | A5 |

The ADXL345 is a 3.3 V part, so use a logic level shifter on SDA and SCL with a
5 V board. Some breakouts also need CS tied to 3.3 V to select I2C; check your
board's guide.

Mount the sensor firmly on the door, and keep the same position and orientation
for recording and detection.

## Project files

| File | Purpose |
|---|---|
| `Arduino_Code/Arduino_Code.ino` | Streams `time_ms,x,y,z` over serial |
| `Python Code/sample_data.py` | Records labeled CSV files |
| `Python Code/train.py` | Trains and evaluates the model |
| `Python Code/realtime_test.py` | Live event detection |

## Setup

1. In the Arduino IDE, install the **SparkFun ADXL345** library.
2. Upload `Arduino_Code.ino`.
3. Install the Python packages:

```bash
cd "Python Code"
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install pyserial numpy pandas scikit-learn joblib
```

4. Set `PORT` in `sample_data.py` and `realtime_test.py`. Close the Arduino Serial
   Monitor before running them.

## Usage

### 1. Record data

```bash
python sample_data.py idle
python sample_data.py knock
python sample_data.py door_open       # open and close the door during the recording
```

Put the CSV files in a `data` folder inside `Python Code`, or set `DATA_DIR` in
`train.py`.

### 2. Train

```bash
python train.py
```

This prints precision, recall and a confusion matrix, and saves
`door_model.joblib`.

### 3. Detect

Close the door, run the script and keep still until it says `Ready`.

```bash
python realtime_test.py
```

Sample output:

```
Keep the door still for 4 seconds...
Ready. Press Ctrl+C to stop.
13:39:48  knock
13:39:57  door_open
13:40:02  door_close
```

### 4. Hardware Setup and Testing

<img width="6016" height="4016" alt="DSC_5198" src="https://github.com/user-attachments/assets/169d5ac7-44c1-4b2a-960b-1fe7479f9f6b" />

https://github.com/user-attachments/assets/ca0d87e3-c982-4ac9-bbd4-f6be5236929e

## Limitations

- Open and close are not told apart by the model. The script alternates them, so
  a missed or extra detection reverses the order until restarted.
- Door close detection is less reliable than intended.
- Test scores from `train.py` come from the same recording sessions as the
  training data, so real-world accuracy is lower.
- The model is specific to the door and sensor placement it was trained on.

## Future improvements

- Record open and close as separate classes
- Collect data across more sessions
- Measure live accuracy with a fixed set of test actions
- Plot the raw X, Y and Z acceleration for each recording to check and clean the
  data before training
- Add Philips Hue integration to control lights from detected events
