// S09 box stage: an Arduino (Nano or Uno) drives the box's linear module along a sine, as in the simulation:
//   y(t) = centre + AMPLITUDE_MM * sin(2 pi t / PERIOD_S)      (t from the start, + = towards +y, the arm's left)
// Amplitude 200 mm, period 31.4 s: peak speed 40 mm/s at the centre, slowest at the two ends.
//
// Wiring (5 V logic):
//   pin 3  stepper driver STEP, pin 4 DIR, pin 8 ENABLE (LOW = on): a TMC2209 (or A4988) at 1/8 microstep
//   pin 5  home switch to GND (normally open, closed at the stage's -y end), internal pull-up
//   pin 6  START push button to GND, pin 7 STOP push button to GND (internal pull-ups)
//   pin 13 LED: off = stopped, on = at the centre and waiting, blinking = running
// Serial at 115200 baud prints every state change with millis() (for the dry run).
//
// Power on: the stage homes (slowly towards -y until the switch closes), then drives to the centre and stops.
// START: if not at the centre, drive there; wait START_WAIT_MS; then run the sine (first towards +y) until STOP.
// STOP: the stage stops where it is and holds (the motor stays powered). START again begins a new run from the centre.
// Set HOME_TO_CENTRE_MM once (files/BUILD.md, check (e)); DIR_PLUS_Y flips the direction if +y runs the wrong way.

const float AMPLITUDE_MM      = 200.0;
const float PERIOD_S          = 31.416;   // 2 pi * 200 mm / 40 mm/s
const long  START_WAIT_MS     = 2000;
const float STEPS_PER_MM      = 40.0;     // GT2 belt, 20-tooth pulley (40 mm/turn), 200-step motor, 1/8 microstep
const float HOME_TO_CENTRE_MM = 280.0;    // from the home switch to the box at y = -250 (measured once)
const float SETUP_SPEED_MM_S  = 60.0;     // homing (a third of it) and driving to the centre
const bool  DIR_PLUS_Y        = true;     // DIR pin level that moves the box towards +y

const int PIN_STEP = 3, PIN_DIR = 4, PIN_HOME = 5, PIN_START = 6, PIN_STOP = 7, PIN_EN = 8, PIN_LED = 13;

long posSteps = 0;                        // from the centre, + = towards +y
enum State { STOPPED, WAITING, RUNNING } state = STOPPED;
unsigned long tStart = 0;

void say(const char *s) { Serial.print(millis()); Serial.print(" "); Serial.println(s); }

void stepOnce(int dir) {
  digitalWrite(PIN_DIR, (dir > 0) == DIR_PLUS_Y ? HIGH : LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_STEP, HIGH); delayMicroseconds(3); digitalWrite(PIN_STEP, LOW);
  posSteps += dir;
}

void moveTo(float mm, float speed) {      // blocking, set-up moves only
  long target = lround(mm * STEPS_PER_MM);
  unsigned long gap = (unsigned long)(1e6 / (speed * STEPS_PER_MM));
  while (posSteps != target) { stepOnce(target > posSteps ? 1 : -1); delayMicroseconds(gap); }
}

void home() {
  unsigned long gap = (unsigned long)(1e6 / (SETUP_SPEED_MM_S / 3 * STEPS_PER_MM));
  while (digitalRead(PIN_HOME) == HIGH) { stepOnce(-1); delayMicroseconds(gap); }
  posSteps = lround(-HOME_TO_CENTRE_MM * STEPS_PER_MM);
  say("homed");
}

bool pressed(int pin) {                   // a press, debounced
  if (digitalRead(pin) == HIGH) return false;
  delay(30);
  if (digitalRead(pin) == HIGH) return false;
  while (digitalRead(pin) == LOW) {}
  return true;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_HOME, INPUT_PULLUP); pinMode(PIN_START, INPUT_PULLUP); pinMode(PIN_STOP, INPUT_PULLUP);
  pinMode(PIN_STEP, OUTPUT); pinMode(PIN_DIR, OUTPUT); pinMode(PIN_EN, OUTPUT); pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_EN, LOW);
  home();
  moveTo(0.0, SETUP_SPEED_MM_S);
  say("at the centre: press START");
}

void loop() {
  if (state != RUNNING && pressed(PIN_START)) {
    moveTo(0.0, SETUP_SPEED_MM_S);
    digitalWrite(PIN_LED, HIGH); state = WAITING; tStart = millis() + START_WAIT_MS; say("waiting");
  }
  if (state != STOPPED && pressed(PIN_STOP)) {
    state = STOPPED; digitalWrite(PIN_LED, LOW); say("stopped");
  }
  if (state == WAITING && (long)(millis() - tStart) >= 0) { state = RUNNING; say("RUNNING"); }
  if (state == RUNNING) {
    unsigned long ms = millis() - tStart;
    digitalWrite(PIN_LED, (ms / 250) % 2);
    float t = ms / 1000.0;
    long target = lround(AMPLITUDE_MM * sin(2.0 * PI * t / PERIOD_S) * STEPS_PER_MM);
    if (target != posSteps) stepOnce(target > posSteps ? 1 : -1);   // at most one step per loop (peak 1600 steps/s)
  }
}
