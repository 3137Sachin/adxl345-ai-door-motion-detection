#include <SparkFun_ADXL345.h>

ADXL345 adxl = ADXL345();

void setup() {
  Serial.begin(9600);

  adxl.powerOn();

  adxl.setRangeSetting(2); // +/- 2g
}

void loop() {
  int x, y, z;

  adxl.readAccel(&x, &y, &z);

  Serial.print("X: ");
  Serial.print(x);

  Serial.print(" | Y: ");
  Serial.print(y);

  Serial.print(" | Z: ");
  Serial.println(z);

  delay(500);
}