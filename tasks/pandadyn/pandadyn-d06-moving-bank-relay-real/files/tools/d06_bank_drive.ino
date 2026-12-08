// D06 bank drive: the board's centre moves offset = 90 sin(2 pi t / 9.42 s) mm along (-0.71, 0.71) about (-40, -32),
// for as long as the switch is on. The carriage moves the same way along the drive's rail (the push rod is rigid).
// Arduino Nano + TMC2209: STEP D2, DIR D3, EN D4 (low = on), MS1 and MS2 low (1/8 microsteps); end stop D5 (to GND,
// pressed at the drive's far end, away from the board); on/off switch D6 (to GND = on).
// GT2 belt, 20-tooth pulley, 1/8 microsteps: 40 steps per mm (peak 60 mm/s = 2400 steps/s).
const int STEP = 2, DIR = 3, EN = 4, ENDSTOP = 5, SWITCH = 6;
const float STEPS_PER_MM = 40.0;
const float HOME_TO_MIDDLE_MM = 110.0;   // end stop 20 mm beyond the stroke's far end
const float AMPLITUDE_MM = 90.0, PERIOD_S = 9.42;
const int DIR_SIGN = 1;                  // flip to -1 if +steps move the board away from the drive
long pos = 0;                            // steps from the middle of the stroke, towards the board (-0.71, 0.71) positive
bool running = false;
unsigned long t_last;
float phase = 0;                         // rad, kept in 0..2 pi (no overflow over long runs)

void stepOnce(int dir) {                 // dir +1 towards the board's (-0.71, 0.71) end
  digitalWrite(DIR, (dir * DIR_SIGN) > 0 ? HIGH : LOW);
  delayMicroseconds(2);
  digitalWrite(STEP, HIGH); delayMicroseconds(3); digitalWrite(STEP, LOW);
  pos += dir;
}

void home() {
  digitalWrite(EN, LOW);
  while (digitalRead(ENDSTOP) == HIGH) { stepOnce(-1); delayMicroseconds(2500); }   // about 10 mm/s to the end stop
  pos = -(long)(HOME_TO_MIDDLE_MM * STEPS_PER_MM);
  while (pos < 0) { stepOnce(+1); delayMicroseconds(1200); }                         // to the middle, about 20 mm/s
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
  phase += 2.0 * PI * (now - t_last) * 1e-6 / PERIOD_S;       // unsigned difference: safe across the micros() wrap
  t_last = now;
  if (phase >= 2.0 * PI) phase -= 2.0 * PI;
  long target = lround(AMPLITUDE_MM * STEPS_PER_MM * sin(phase));
  if (target > pos) stepOnce(+1);
  else if (target < pos) stepOnce(-1);
}
