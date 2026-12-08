// S11 release box: Arduino Nano. Holds the cylinder behind the gate and the pocket at rest until the start pad is
// pressed; then drops the gate, lights the LED and drives the pocket along x: centre = rest + 80 mm * sin(0.5 t),
// t in s since the press. RESET: gate up, LED off, the stage homes and returns to rest. See BUILD.md section 5.
#include <Servo.h>

const int PIN_PAD = 2, PIN_RESET = 3, PIN_LED = 4, PIN_STEP = 5, PIN_DIR = 6, PIN_EN = 7, PIN_HOME = 8, PIN_SERVO = 9;
const float STEPS_PER_MM = 80.0;     // 200 steps x 16 microsteps / 40 mm per turn (GT2 belt, 20-tooth pulley)
const float HOME_TO_REST_MM = 150.0; // from the home switch to the rest position (pocket centre x = -40): set in check (f)
const float AMPLITUDE_MM = 80.0, OMEGA = 0.5;            // as in the simulation: peak speed 40 mm/s, period 12.57 s
const int GATE_UP_DEG = 95, GATE_DOWN_DEG = 20;          // finger 15 mm above the lane / 2 mm below it: check (d)
const int DIR_SIGN = 1;              // +1 if a positive step count moves the pocket towards +x; else -1
const unsigned long DEBOUNCE_US = 5000, MIN_STEP_US = 150;

Servo gate;
long pos = 0;                        // steps from the home switch
bool running = false;
unsigned long t0 = 0, lastStep = 0;

void stepOnce(int dir) {             // dir +1 = towards +x
  digitalWrite(PIN_DIR, dir * DIR_SIGN > 0 ? HIGH : LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_STEP, HIGH); delayMicroseconds(3); digitalWrite(PIN_STEP, LOW);
  pos += dir;
}

void moveTo(long target, float mmPerS) {   // blocking move at a constant speed
  unsigned long dt = (unsigned long)(1e6 / (mmPerS * STEPS_PER_MM));
  while (pos != target) { stepOnce(target > pos ? 1 : -1); delayMicroseconds(dt); }
}

void homeAndRest() {
  running = false;
  digitalWrite(PIN_LED, LOW);
  gate.write(GATE_UP_DEG);
  digitalWrite(PIN_EN, LOW);                                       // driver on
  unsigned long dt = (unsigned long)(1e6 / (15.0 * STEPS_PER_MM));
  while (digitalRead(PIN_HOME) == HIGH) { stepOnce(-1); delayMicroseconds(dt); }   // towards -x until the switch closes
  pos = 0;
  moveTo(lround(5.0 * STEPS_PER_MM), 5.0);                         // back off the switch
  moveTo(lround(HOME_TO_REST_MM * STEPS_PER_MM), 20.0);
}

bool pressed(int pin) {              // closed (LOW) for DEBOUNCE_US without a break
  if (digitalRead(pin) == HIGH) return false;
  unsigned long s = micros();
  while (micros() - s < DEBOUNCE_US) if (digitalRead(pin) == HIGH) return false;
  return true;
}

void setup() {
  pinMode(PIN_PAD, INPUT_PULLUP); pinMode(PIN_RESET, INPUT_PULLUP); pinMode(PIN_HOME, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT); pinMode(PIN_STEP, OUTPUT); pinMode(PIN_DIR, OUTPUT); pinMode(PIN_EN, OUTPUT);
  gate.attach(PIN_SERVO);
  homeAndRest();
}

void loop() {
  if (pressed(PIN_RESET)) { homeAndRest(); return; }
  if (!running) {
    if (pressed(PIN_PAD)) {          // the one start of this episode; later presses do nothing until RESET
      t0 = micros(); running = true;
      digitalWrite(PIN_LED, HIGH);
      gate.write(GATE_DOWN_DEG);
    }
    return;
  }
  float t = (micros() - t0) * 1e-6;
  long target = lround((HOME_TO_REST_MM + AMPLITUDE_MM * sin(OMEGA * t)) * STEPS_PER_MM);
  if (target != pos && micros() - lastStep >= MIN_STEP_US) { stepOnce(target > pos ? 1 : -1); lastStep = micros(); }
}
