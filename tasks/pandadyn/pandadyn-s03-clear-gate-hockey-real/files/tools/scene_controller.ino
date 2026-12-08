// Scene controller: one Arduino (Uno or Nano) that starts the scene's own motion when the robot's tool first breaks
// an IR light beam: a ball or block release (a hobby servo swinging a latch) and/or a belt-driven linear stage that
// follows a sine. The operator arms it during the scene setup; it then waits, still, for the beam.
//
// Wiring (5 V logic):
//   pin 2  break-beam receiver output (open collector, LOW while the beam is broken; S03: a through-beam sensor pair,
//          NPN "dark-on" output);
//          the sensors on their own 12-24 V supply, common GND; the internal pull-up is used
//   pin 6  ARM push button to GND (internal pull-up)
//   pin 13 LED (the board's own LED, or one on the box): off = not armed, on = armed and waiting, blinking = running
//   pin 9  release servo signal (MG90S or SG90; its own 5 V supply, common GND)
//   pin 3  stepper driver STEP, pin 4 DIR, pin 8 ENABLE (LOW = on), e.g. a TMC2209 or A4988 at 1/16 microstep
//   pin 5  stage home switch to GND (normally open, closed at the stage's home end), internal pull-up
// Serial at 115200 baud prints every state change with millis(): useful for the dry run, not needed in the trials.
//
// Sequence: power on -> the servo goes to LATCH_DEG (holding), the stage homes. Press ARM -> the stage drives to its
// start position, the servo is checked at LATCH_DEG, the LED turns on. The first time the beam is broken after that
// (debounced: BEAM_DEBOUNCE_MS), the scene clock starts: the stage follows
//   x(t) = START_MM + AMPLITUDE_MM * sin(2 pi t / PERIOD_S)        (mm from the stage's centre, t from the trigger)
// for RUN_S seconds and then stops where it is; the servo swings to RELEASE_DEG at t = RELEASE_DELAY_MS and back to
// LATCH_DEG RELEASE_HOLD_MS later. Press ARM again at any time to stop everything (the stage holds, the LED goes off).
//
// Set the constants below to the task's values (files/BUILD.md of the task). USE_STAGE / USE_RELEASE switch the two
// devices on or off.

#include <Servo.h>

// ---- the task's values -------------------------------------------------------------------------------------------
const bool  USE_RELEASE      = true;
const bool  USE_STAGE        = false;   // S03: no stage
const long  RELEASE_DELAY_MS = 100;     // trigger -> servo opens (S03: the striker is released)
const long  RELEASE_HOLD_MS  = 400;     // servo stays open, then closes again
const int   LATCH_DEG        = 20;      // servo angle that holds the latch shut
const int   RELEASE_DEG      = 110;     // servo angle that opens it
const float AMPLITUDE_MM     = 200.0;   // stage sine amplitude
const float PERIOD_S         = 31.416;  // stage sine period (2 pi * amplitude / peak speed)
const float START_MM         = 0.0;     // stage position at the trigger, mm from the stage's centre (+ = DIR HIGH)
const float RUN_S            = 60.0;    // the stage stops after this many seconds
// ---- the hardware ------------------------------------------------------------------------------------------------
const float STEPS_PER_MM     = 80.0;    // GT2 belt, 20-tooth pulley, 200-step motor, 1/16 microstep
const float HOME_TO_CENTRE_MM = 250.0;  // from the home switch to the stage's centre (measured once, BUILD.md)
const float MAX_SPEED_MM_S   = 120.0;   // for homing and for driving to the start position
const long  BEAM_DEBOUNCE_MS = 3;

const int PIN_BEAM = 2, PIN_STEP = 3, PIN_DIR = 4, PIN_HOME = 5, PIN_ARM = 6, PIN_EN = 8, PIN_SERVO = 9, PIN_LED = 13;

Servo latch;
long  posSteps = 0;           // stage position in steps from its centre
enum State { IDLE, ARMED, RUNNING } state = IDLE;
unsigned long tTrigger = 0, tLastStep = 0;
bool released = false, closedAgain = false;

void say(const char *s) { Serial.print(millis()); Serial.print(" "); Serial.println(s); }

void stepOnce(int dir) {      // one step towards +1 or -1
  digitalWrite(PIN_DIR, dir > 0 ? HIGH : LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_STEP, HIGH); delayMicroseconds(3); digitalWrite(PIN_STEP, LOW);
  posSteps += dir;
}

void moveTo(float mm) {        // blocking move at MAX_SPEED_MM_S (homing and set-up only)
  long target = lround(mm * STEPS_PER_MM);
  unsigned long gap = (unsigned long)(1e6 / (MAX_SPEED_MM_S * STEPS_PER_MM));
  while (posSteps != target) { stepOnce(target > posSteps ? 1 : -1); delayMicroseconds(gap); }
}

void home() {
  if (!USE_STAGE) return;
  digitalWrite(PIN_EN, LOW);
  unsigned long gap = (unsigned long)(1e6 / (0.3 * MAX_SPEED_MM_S * STEPS_PER_MM));
  while (digitalRead(PIN_HOME) == HIGH) { stepOnce(-1); delayMicroseconds(gap); }
  posSteps = lround(-HOME_TO_CENTRE_MM * STEPS_PER_MM);
  say("homed");
}

bool armPressed() {
  static bool last = HIGH; static unsigned long tChange = 0;
  bool now = digitalRead(PIN_ARM);
  if (now != last && millis() - tChange > 30) { tChange = millis(); last = now; return now == LOW; }
  return false;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BEAM, INPUT_PULLUP); pinMode(PIN_ARM, INPUT_PULLUP); pinMode(PIN_HOME, INPUT_PULLUP);
  pinMode(PIN_STEP, OUTPUT); pinMode(PIN_DIR, OUTPUT); pinMode(PIN_EN, OUTPUT); pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_EN, HIGH);
  if (USE_RELEASE) { latch.attach(PIN_SERVO); latch.write(LATCH_DEG); }
  home();
  say("idle: press ARM");
}

void loop() {
  if (armPressed()) {
    if (state == IDLE) {
      if (USE_RELEASE) latch.write(LATCH_DEG);
      if (USE_STAGE) { digitalWrite(PIN_EN, LOW); moveTo(START_MM); }
      released = closedAgain = false;
      state = ARMED; digitalWrite(PIN_LED, HIGH); say("armed: waiting for the beam");
    } else {
      state = IDLE; digitalWrite(PIN_LED, LOW); say("stopped by ARM");
    }
  }
  if (state == ARMED) {
    if (digitalRead(PIN_BEAM) == LOW) {
      unsigned long t0 = millis();
      while (digitalRead(PIN_BEAM) == LOW && millis() - t0 < (unsigned long)BEAM_DEBOUNCE_MS) {}
      if (digitalRead(PIN_BEAM) == LOW) { tTrigger = t0; state = RUNNING; say("TRIGGER"); }
    }
  } else if (state == RUNNING) {
    float t = (millis() - tTrigger) / 1000.0;
    digitalWrite(PIN_LED, ((millis() - tTrigger) / 250) % 2);
    if (USE_RELEASE && !released && millis() - tTrigger >= (unsigned long)RELEASE_DELAY_MS) {
      latch.write(RELEASE_DEG); released = true; say("released");
    }
    if (USE_RELEASE && released && !closedAgain && millis() - tTrigger >= (unsigned long)(RELEASE_DELAY_MS + RELEASE_HOLD_MS)) {
      latch.write(LATCH_DEG); closedAgain = true;
    }
    if (USE_STAGE) {
      if (t > RUN_S) { state = IDLE; digitalWrite(PIN_LED, LOW); say("stage run over"); return; }
      long target = lround((START_MM + AMPLITUDE_MM * sin(2.0 * PI * t / PERIOD_S)) * STEPS_PER_MM);
      if (target != posSteps) stepOnce(target > posSteps ? 1 : -1);   // at most one step per loop: < 10 kHz
    } else if (released && closedAgain) {
      state = IDLE; digitalWrite(PIN_LED, LOW); say("release done");
    }
  }
}
