#include <Wire.h>
#include <SparkFun_ADXL345.h>

ADXL345 adxl = ADXL345();

unsigned long nextSample = 0;

void setup() {
  Serial.begin(115200);
  adxl.powerOn();
  Wire.setClock(400000);
  adxl.setRangeSetting(2);
  adxl.setRate(400);
  nextSample = micros();
}

void loop() {
  if ((long)(micros() - nextSample) >= 0) {
    nextSample += 2500;              // 400 samples per second

    int x, y, z;
    adxl.readAccel(&x, &y, &z);

    Serial.print(millis());          // the missing 4th value
    Serial.print(',');
    Serial.print(x);
    Serial.print(',');
    Serial.print(y);
    Serial.print(',');
    Serial.println(z);
  }
}