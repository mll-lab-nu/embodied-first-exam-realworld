// D01 cart drive: x = -150 + 100 sin(2 pi t / 15.7 s) mm, for as long as the switch is on.
// Arduino Nano + TMC2209: STEP D2, DIR D3, EN D4 (low = on); end stop D5 (to GND, pressed at the -x end);
// on/off switch D6 (to GND = on). GT2 belt, 20-tooth pulley, 1/16 microsteps: 80 steps per mm.
const int STEP = 2, DIR = 3, EN = 4, ENDSTOP = 5, SWITCH = 6;
const float STEPS_PER_MM = 80.0;
const float HOME_TO_MIDDLE_MM = 120.0;   // end stop at cart centre x = -270, middle of the stroke at x = -150
const float AMPLITUDE_MM = 100.0, PERIOD_S = 15.7;
const int DIR_SIGN = 1;                  // flip to -1 if +steps move the cart towards -x
long pos = 0;                            // steps from the middle of the stroke, +x positive
bool running = false;
unsigned long t_last;
float phase = 0;                        // rad, kept in 0..2 pi (no overflow over long runs)

void stepOnce(int dir) {                 // dir +1 towards +x
  digitalWrite(DIR, (dir * DIR_SIGN) > 0 ? HIGH : LOW);
  delayMicroseconds(2);
  digitalWrite(STEP, HIGH); delayMicroseconds(3); digitalWrite(STEP, LOW);
  pos += dir;
}

void home() {
  digitalWrite(EN, LOW);
  while (digitalRead(ENDSTOP) == HIGH) { stepOnce(-1); delayMicroseconds(1200); }   // about 10 mm/s to the end stop
  pos = -(long)(HOME_TO_MIDDLE_MM * STEPS_PER_MM);
  while (pos < 0) { stepOnce(+1); delayMicroseconds(600); }                          // to the middle, about 20 mm/s
  delay(500);
}

void setup() {
  pinMode(STEP, OUTPUT); pinMode(DIR, OUTPUT); pinMode(EN, OUTPUT);
  pinMode(ENDSTOP, INPUT_PULLUP); pinMode(SWITCH, INPUT_PULLUP);
  digitalWrite(EN, HIGH);
}

void loop() {
  bool on = digitalRead(SWITCH) == LOW;
  if (on && !running) { home(); running = true; phase = 0; t_last = micros(); }
  if (!on) { running = false; digitalWrite(EN, HIGH); return; }
  unsigned long now = micros();
  phase += 2.0 * PI * (now - t_last) * 1e-6 / PERIOD_S;      // unsigned difference: safe across the micros() wrap
  t_last = now;
  if (phase >= 2.0 * PI) phase -= 2.0 * PI;
  long target = lround(AMPLITUDE_MM * STEPS_PER_MM * sin(phase));
  if (target > pos) stepOnce(+1);
  else if (target < pos) stepOnce(-1);
}
