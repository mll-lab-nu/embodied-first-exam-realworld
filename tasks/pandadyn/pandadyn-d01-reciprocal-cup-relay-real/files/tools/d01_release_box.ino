// D01 release box: drops the ball 0.30 s after the start button is pressed, once per arming.
// Arduino Nano. Servo signal D9, start button D2 (to GND), arm button D3 (to GND), armed LED D4 (330 ohm to GND).
#include <Servo.h>

const int PIN_SERVO = 9, PIN_START = 2, PIN_ARM = 3, PIN_LED = 4;
const int CLOSED_DEG = 0, OPEN_DEG = 90;          // set so that "closed" holds the flap flat under the bore
const unsigned long DELAY_MS = 300;               // press -> open
Servo flap;
bool armed = false;

void setup() {
  pinMode(PIN_START, INPUT_PULLUP);
  pinMode(PIN_ARM, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  flap.attach(PIN_SERVO);
  flap.write(CLOSED_DEG);
}

void loop() {
  if (digitalRead(PIN_ARM) == LOW) {              // operator: close the flap and arm
    flap.write(CLOSED_DEG);
    armed = true;
    digitalWrite(PIN_LED, HIGH);
    delay(200);
  }
  if (armed && digitalRead(PIN_START) == LOW) {   // the right cup presses the start button
    unsigned long t0 = millis();
    armed = false;
    digitalWrite(PIN_LED, LOW);
    while (millis() - t0 < DELAY_MS) {}
    flap.write(OPEN_DEG);
  }
}
