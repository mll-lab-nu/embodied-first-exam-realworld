// D10 moving grasp handover: the controller of the belt conveyor and the slot's linear stage (files/BUILD.md).
// Arduino Uno or Nano. Library: AccelStepper (Mike McCauley), from the Arduino library manager.
//
// RESET (operator's button): belt off; the stage homes on its switch at the -y end, then drives the slot's centre to
//   y = -19 mm and waits; the ARMED lamp lights.
// START (the dome button the robot presses), only when ARMED: at that moment the belt starts (PWM_BELT) and the slot's
//   centre follows y = -19 + 200 sin(0.175 t) mm, t in s since the press, for RUN_S seconds; then everything stops.
//   Later presses do nothing until the next RESET.
//
// Calibrate once (files/BUILD.md, section 4): STEPS_PER_MM, Y_HOME_MM (the slot centre's y when the carriage touches the
// home switch, measured on the layout sheet) and PWM_BELT (belt at 80 mm/s).
#include <AccelStepper.h>

const int PIN_STEP = 9, PIN_DIR = 8, PIN_EN = 7;       // stepper driver (TMC2209 or A4988 in step/dir mode)
const int PIN_BELT = 6;                                 // PWM to the belt motor's driver
const int PIN_START = 2, PIN_RESET = 3, PIN_HOME = 5;   // buttons and home switch to GND (internal pull-ups)
const int PIN_ARMED = 4;                                // ARMED lamp (LED with resistor)

const float STEPS_PER_MM = 80.0;     // GT2 belt, 20-tooth pulley, 200 steps/rev, 1/16 microstepping
const float Y_HOME_MM = -330.0;      // slot centre y (mm, world frame) with the carriage on the home switch
const float SIGN = 1.0;              // +1 if positive steps move the slot towards +y, else -1
const float Y0_MM = -19.0, AMP_MM = 200.0, OMEGA = 0.175;   // the simulation's slot law
const int PWM_BELT = 180;            // 0..255: belt speed 80 mm/s (calibrate)
const float RUN_S = 60.0;

AccelStepper stage(AccelStepper::DRIVER, PIN_STEP, PIN_DIR);
enum State { IDLE, ARMED, RUNNING } state = IDLE;
unsigned long t0_us = 0, last_us = 0;   // the target is updated every 5 ms, the motor stepped every loop

long stepsFor(float y_mm) { return lround(SIGN * (y_mm - Y_HOME_MM) * STEPS_PER_MM); }

void beltOn(bool on) { analogWrite(PIN_BELT, on ? PWM_BELT : 0); }

void homeAndPark() {
  beltOn(false);
  digitalWrite(PIN_ARMED, LOW);
  stage.setMaxSpeed(40.0 * STEPS_PER_MM);
  stage.setAcceleration(200.0 * STEPS_PER_MM);
  stage.setSpeed(-SIGN * 30.0 * STEPS_PER_MM);           // slowly towards -y until the switch closes
  while (digitalRead(PIN_HOME) == HIGH) stage.runSpeed();
  stage.setCurrentPosition(0);
  stage.moveTo(stepsFor(Y0_MM));
  while (stage.distanceToGo() != 0) stage.run();
  state = ARMED;
  digitalWrite(PIN_ARMED, HIGH);
}

void setup() {
  pinMode(PIN_START, INPUT_PULLUP); pinMode(PIN_RESET, INPUT_PULLUP); pinMode(PIN_HOME, INPUT_PULLUP);
  pinMode(PIN_ARMED, OUTPUT); pinMode(PIN_BELT, OUTPUT); pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, LOW);                              // driver enabled
  beltOn(false);
}

void loop() {
  if (digitalRead(PIN_RESET) == LOW) { state = IDLE; homeAndPark(); }
  if (state == ARMED && digitalRead(PIN_START) == LOW) {
    state = RUNNING; t0_us = micros();
    digitalWrite(PIN_ARMED, LOW);
    beltOn(true);
    stage.setMaxSpeed(60.0 * STEPS_PER_MM);               // above the law's 35 mm/s, so the stage keeps up
    stage.setAcceleration(400.0 * STEPS_PER_MM);
  }
  if (state == RUNNING) {
    float t = (micros() - t0_us) * 1e-6;
    if (t > RUN_S) { beltOn(false); state = IDLE; return; }
    if (micros() - last_us >= 5000) { last_us = micros(); stage.moveTo(stepsFor(Y0_MM + AMP_MM * sin(OMEGA * t))); }
    stage.run();
  }
}
