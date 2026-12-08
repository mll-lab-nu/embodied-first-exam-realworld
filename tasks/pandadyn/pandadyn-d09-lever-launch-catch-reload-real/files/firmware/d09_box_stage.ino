// D09 box stage: moves the sliding box's centre along y as  y = -30 + 200 * sin(0.2 rad/s * t)  mm, without a break.
// Board: Arduino Nano or Uno; stepper driver with STEP/DIR inputs (e.g. TMC2209 in standalone mode, 1/16 microsteps);
// NEMA 17 motor, GT2 belt on a 20-tooth pulley (40 mm per turn): 200 * 16 / 40 = 80 steps per mm.
// Wiring: STEP D2, DIR D3, EN D4 (low = on), home switch D5 to GND (closed when the box is at its home end),
// start/stop button D6 to GND, lamp (LED + 1 k resistor) D7. Power the driver from 12 V; motor current about 0.8 A.
// At power-on the stage homes slowly towards the motor end (-y), then moves the box to the middle of its travel (y = -30)
// and waits. A press on the button starts the sine (from the middle, moving towards +y); the lamp is on while it runs.
// A second press stops it at once (the box stays where it is): press again to home and restart.

const int STEP = 2, DIR = 3, EN = 4, HOME = 5, BUTTON = 6, LAMP = 7;
const float STEPS_PER_MM = 80.0;
const float HOME_TO_MIDDLE_MM = 220.0;   // home switch at box centre y = -250, middle of travel at y = -30
const float AMPLITUDE_MM = 200.0;
const float OMEGA = 0.2;                 // rad/s: 31.4 s per cycle, 40 mm/s at most
const int DIR_PLUS_Y = HIGH;             // set so that a positive move goes towards +y (away from the motor)

long pos = 0;                            // steps from the middle of the travel, + towards +y
bool running = false;
const unsigned long PERIOD_US = 31415927UL;  // 2 pi / OMEGA, in microseconds
unsigned long last = 0, elapsed = 0;     // elapsed: microseconds into the current cycle

void stepOnce(int dir) {
  digitalWrite(DIR, dir > 0 ? DIR_PLUS_Y : !DIR_PLUS_Y);
  delayMicroseconds(2);
  digitalWrite(STEP, HIGH); delayMicroseconds(3); digitalWrite(STEP, LOW);
  pos += dir;
}

void moveTo(long target, unsigned int us_per_step) {
  while (pos != target) { stepOnce(target > pos ? 1 : -1); delayMicroseconds(us_per_step); }
}

void homeAndCentre() {
  digitalWrite(LAMP, LOW);
  while (digitalRead(HOME) == HIGH) { stepOnce(-1); delayMicroseconds(1200); }   // about 10 mm/s towards the motor
  pos = -(long)(HOME_TO_MIDDLE_MM * STEPS_PER_MM);
  moveTo(0, 600);                                                                 // about 20 mm/s to the middle
}

bool pressed() {
  if (digitalRead(BUTTON) == LOW) { delay(30); while (digitalRead(BUTTON) == LOW) {} delay(30); return true; }
  return false;
}

void setup() {
  pinMode(STEP, OUTPUT); pinMode(DIR, OUTPUT); pinMode(EN, OUTPUT); pinMode(LAMP, OUTPUT);
  pinMode(HOME, INPUT_PULLUP); pinMode(BUTTON, INPUT_PULLUP);
  digitalWrite(EN, LOW);
  homeAndCentre();
}

void loop() {
  if (!running) {
    if (pressed()) {
      if (pos != 0) homeAndCentre();
      running = true; elapsed = 0; last = micros(); digitalWrite(LAMP, HIGH);
    }
    return;
  }
  if (digitalRead(BUTTON) == LOW) { pressed(); running = false; digitalWrite(LAMP, LOW); return; }
  unsigned long now = micros();
  elapsed += now - last;                                              // unsigned difference: safe across the wrap
  last = now;
  if (elapsed >= PERIOD_US) elapsed -= PERIOD_US;
  float phase = TWO_PI * (float)elapsed / (float)PERIOD_US;           // = OMEGA * t, without drift
  long target = lround(AMPLITUDE_MM * sin(phase) * STEPS_PER_MM);     // at most 3200 steps/s
  if (target != pos) stepOnce(target > pos ? 1 : -1);
}
