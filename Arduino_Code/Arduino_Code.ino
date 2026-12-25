#include <Wire.h>
#include <SparkFun_ADXL345.h>

ADXL345 adxl = ADXL345();

void setup() {
  Serial.begin(115200);      // much faster than 9600

  adxl.powerOn();
  Wire.setClock(400000);     // fast I2C (default is 100 kHz)

  adxl.setRangeSetting(2);   // +/- 2g
  adxl.setRate(800);         // sensor produces 800 readings per second
}

void loop() {
  int x, y, z;
  adxl.readAccel(&x, &y, &z);

  Serial.print(x);
  Serial.print(',');
  Serial.print(y);
  Serial.print(',');
  Serial.println(z);
}