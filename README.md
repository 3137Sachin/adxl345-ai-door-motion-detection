# adxl345-ai-door-motion-detection
Real-time door motion classification and anomaly detection using Arduino Uno, ADXL345 accelerometer, Python, and machine learning.


"C:\Users\Sachin Karki\Documents\.venv\Scripts\python.exe" "C:\Users\Sachin Karki\Documents\GitHub\adxl345-ai-door-motion-detection\Python Code\train_data.py" 
door_open.csv: 48022 samples, label 'door_open'
idle.csv: 48022 samples, label 'idle'
knock.csv: 48021 samples, label 'knock'

Training windows: {'idle': 357, 'door_open': 165, 'knock': 103}

              precision    recall  f1-score   support

   door_open       1.00      0.98      0.99        52
        idle       1.00      1.00      1.00       117
       knock       0.97      1.00      0.98        31

    accuracy                           0.99       200
   macro avg       0.99      0.99      0.99       200
weighted avg       1.00      0.99      1.00       200

Confusion matrix (rows = actual, columns = predicted)
           door_open  idle  knock
door_open         51     0      1
idle               0   117      0
knock              0     0     31

Saved door_model.joblib

Process finished with exit code 0

Keep the door still for 4 seconds...
Ready. Press Ctrl+C to stop.
13:39:48  knock
13:39:50  knock
13:39:53  knock
13:39:57  door_open
13:40:02  door_close
13:40:06  knock
13:40:08  door_open
13:40:18  knock
13:40:19  door_close
13:40:27  knock
13:40:29  knock
13:40:30  door_open
13:40:47  knock

Stopped.
