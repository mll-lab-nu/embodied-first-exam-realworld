// S12 moving bridge puck relay: the scene controller (Arduino Uno or Nano).
//
// It runs the three devices of the scene on fixed programs from one start moment:
//   kicker  a micro servo whose arm sweeps a quarter turn and kicks the puck along -x;
//   bridge  a 28BYJ-48 geared stepper (ULN2003 board) turning the bridge clockwise (seen from above) at 0.35 rad/s;
//   gate    a micro servo repeating the gate's 2.6 s cycle: open to 1.45 rad in a 0.3 s cosine ramp, 0.6 s open,
//           a 0.6 s cosine ramp back to closed, 1.1 s closed (the simulation's profile, from the start).
// Buttons and lights: ARM (push button to GND), amber "armed" LED, green start lamp.
//
// Sequence: the operator presses ARM (or sends 'a'): the bridge turns on to its next start position (long side along
// x), the gate closes, the kicker swings back to its start, the amber LED lights. The first byte 'g' that arrives on
// the serial port after that is the start: the green lamp lights and the three devices start at once. The robot's
// driver sends 'g' at every control step (files/BUILD.md), so the start is the robot's first control step. The devices
// stop RUN_S seconds after the start, or at the next ARM. Each start and stop is reported on the serial port
// ("START", "STOP"); '?' prints the state. 'g' while not armed is ignored.
//
// Tuning (files/BUILD.md, checks (c) to (e)): KICK_MS sets the puck's speed; the *_US values set the servos' angles.

#include <Servo.h>

// ---- pins
const int PIN_KICKER = 9, PIN_GATE = 10;
const int PIN_STEP[4] = {4, 5, 6, 7};          // ULN2003 IN1..IN4
const int PIN_ARM = 2, PIN_LED_ARMED = 12, PIN_LAMP = 11;

// ---- kicker: pulse widths at the start (arm pointing +y) and at the end (arm pointing -x), and the sweep time
const int KICK_START_US = 1000, KICK_END_US = 1950;
const unsigned long KICK_MS = 300;             // longer = slower puck; tune for 550 +- 30 mm/s

// ---- gate: pulse width closed (leaf on the doorway line) and per degree of opening (towards +x)
const int GATE_CLOSED_US = 1000;
const float GATE_US_PER_DEG = 10.6;            // measure: open 83.1 deg must put the leaf on its mark
const float GATE_PERIOD = 2.6, GATE_OPEN = 1.45, GATE_RAMP = 0.3, GATE_HOLD = 0.6, GATE_CLOSE = 0.6;

// ---- bridge: half steps per output turn of the 28BYJ-48 (64 x 63.684), direction, speed
const float STEPS_PER_TURN = 4075.77;
const int BRIDGE_DIR = 1;                      // +1 or -1: whichever turns the bridge clockwise seen from above
const float BRIDGE_RATE = 0.35;                // rad/s
const float ARM_STEP_RATE = 450.0;             // half steps/s while arming (at most 9 s to the next start position)
const unsigned long RUN_S = 60;

const int HALF_SEQ[8][4] = {{1,0,0,0},{1,1,0,0},{0,1,0,0},{0,1,1,0},{0,0,1,0},{0,0,1,1},{0,0,0,1},{1,0,0,1}};

Servo kicker, gate;
enum State { IDLE, ARMING, ARMED, RUNNING } state = IDLE;
long stepPos = 0;                               // half steps since power-on, in the bridge's turning direction
int seqIdx = 0;
long armTarget = 0;
unsigned long tStart = 0, tNextStep = 0;        // micros
long runSteps = 0;

void coils(int i) { for (int k = 0; k < 4; k++) digitalWrite(PIN_STEP[k], HALF_SEQ[i][k]); }
void coilsOff() { for (int k = 0; k < 4; k++) digitalWrite(PIN_STEP[k], 0); }
void stepOnce() { seqIdx = (seqIdx + BRIDGE_DIR + 8) % 8; coils(seqIdx); stepPos++; }

float gateAngle(float t) {                      // rad, the simulation's profile
  float tau = fmod(t, GATE_PERIOD);
  if (tau < GATE_RAMP) return GATE_OPEN * (1 - cos(PI * tau / GATE_RAMP)) / 2;
  tau -= GATE_RAMP;
  if (tau < GATE_HOLD) return GATE_OPEN;
  tau -= GATE_HOLD;
  if (tau < GATE_CLOSE) return GATE_OPEN * (1 + cos(PI * tau / GATE_CLOSE)) / 2;
  return 0;
}
void gateWrite(float rad) { gate.writeMicroseconds(GATE_CLOSED_US + (int)(GATE_US_PER_DEG * rad * 180.0 / PI)); }

void stopAll(const char *why) {
  coilsOff(); gateWrite(0); digitalWrite(PIN_LAMP, LOW); digitalWrite(PIN_LED_ARMED, LOW);
  state = IDLE; Serial.print("STOP "); Serial.println(why);
}

void arm() {
  // the bridge is symmetric: a start position every half turn; go on to the next one (never backwards)
  float half = STEPS_PER_TURN / 2;
  long n = (long)ceil((stepPos + 1) / half);
  armTarget = (long)lround(n * half);
  gateWrite(0); kicker.writeMicroseconds(KICK_START_US);
  digitalWrite(PIN_LAMP, LOW); digitalWrite(PIN_LED_ARMED, LOW);
  tNextStep = micros(); state = ARMING;
  Serial.println("ARMING");
}

void start() {
  tStart = micros(); tNextStep = tStart; runSteps = 0;
  digitalWrite(PIN_LED_ARMED, LOW); digitalWrite(PIN_LAMP, HIGH);
  state = RUNNING; Serial.println("START");
}

void setup() {
  for (int k = 0; k < 4; k++) pinMode(PIN_STEP[k], OUTPUT);
  pinMode(PIN_ARM, INPUT_PULLUP); pinMode(PIN_LED_ARMED, OUTPUT); pinMode(PIN_LAMP, OUTPUT);
  kicker.attach(PIN_KICKER); gate.attach(PIN_GATE);
  kicker.writeMicroseconds(KICK_START_US); gateWrite(0); coilsOff();
  Serial.begin(115200);
  Serial.println("S12 scene controller ready: press ARM");
}

void loop() {
  static unsigned long lastPress = 0;
  if (digitalRead(PIN_ARM) == LOW && millis() - lastPress > 500) { lastPress = millis(); arm(); }
  while (Serial.available()) {
    char c = Serial.read();
    if (c == 'g' && state == ARMED) start();
    else if (c == 'a') arm();
    else if (c == '?') { Serial.print("STATE "); Serial.println(state); }
  }
  unsigned long now = micros();
  if (state == ARMING) {
    if (stepPos < armTarget) {
      if ((long)(now - tNextStep) >= 0) { stepOnce(); tNextStep += (unsigned long)(1e6 / ARM_STEP_RATE); }
    } else {
      coils(seqIdx);                            // keep the coils on: the bridge holds its start position
      digitalWrite(PIN_LED_ARMED, HIGH); state = ARMED; Serial.println("ARMED");
    }
  } else if (state == RUNNING) {
    float t = (now - tStart) * 1e-6;
    // kicker: a linear sweep over KICK_MS, then it stays at the end
    float f = min(1.0, t * 1000.0 / KICK_MS);
    kicker.writeMicroseconds(KICK_START_US + (int)(f * (KICK_END_US - KICK_START_US)));
    gateWrite(gateAngle(t));
    // bridge: the step count follows the clock exactly (no drift)
    long due = (long)(t * BRIDGE_RATE / (2 * PI) * STEPS_PER_TURN);
    if (runSteps < due) { stepOnce(); runSteps++; }
    if (t > RUN_S) stopAll("run time over");
  }
}
