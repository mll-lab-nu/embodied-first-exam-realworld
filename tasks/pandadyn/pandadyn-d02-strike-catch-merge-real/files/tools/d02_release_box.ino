// D02 release box: after the start button is pressed, opens gate 1 0.25 s later and gate 2 3.83 s later, once per
// arming. Arduino Nano. Servos: gate 1 on D9, gate 2 on D10 (power from the 5 V supply, common ground);
// start button D2 (to GND), arm button D3 (to GND), armed LED D4 (330 ohm to GND).
#include <Servo.h>

const int PIN_G1 = 9, PIN_G2 = 10, PIN_START = 2, PIN_ARM = 3, PIN_LED = 4;
const int CLOSED_DEG = 0, OPEN_DEG = 100;     // set so that "closed" holds the shutter on the lane floor and "open"
                                             // lifts it 60 mm (the full lift takes about 0.25 s)
const unsigned long T1_MS = 250, T2_MS = 3833;
Servo g1, g2;
bool armed = false;

void setup() {
  pinMode(PIN_START, INPUT_PULLUP);
  pinMode(PIN_ARM, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  g1.attach(PIN_G1); g2.attach(PIN_G2);
  g1.write(CLOSED_DEG); g2.write(CLOSED_DEG);
}

void loop() {
  if (digitalRead(PIN_ARM) == LOW) {          // operator: close both gates and arm
    g1.write(CLOSED_DEG); g2.write(CLOSED_DEG);
    armed = true;
    digitalWrite(PIN_LED, HIGH);
    delay(200);
  }
  if (armed && digitalRead(PIN_START) == LOW) {   // the cup presses the start button
    unsigned long t0 = millis();
    armed = false;
    digitalWrite(PIN_LED, LOW);
    while (millis() - t0 < T1_MS) {}
    g1.write(OPEN_DEG);
    while (millis() - t0 < T2_MS) {}
    g2.write(OPEN_DEG);
  }
}
