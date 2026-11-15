// swap blocks: the button's press logger board (any Arduino-compatible board with USB serial, e.g. an Arduino Nano).
// The button's normally-open contact between pin 2 and GND; the internal pull-up keeps the pin high while released.
// Prints one line per change, debounced 20 ms: "D <ms>" when pressed, "U <ms>" when released (<ms> = millis()).
// files/tools/press_logger.py on the robot PC reads these lines and writes press_log.csv into the trial folder.
const int PIN = 2;
const unsigned long DEBOUNCE_MS = 20;
int state = HIGH, last = HIGH;
unsigned long changed = 0;

void setup() {
  pinMode(PIN, INPUT_PULLUP);
  Serial.begin(115200);
  state = last = digitalRead(PIN);
}

void loop() {
  int r = digitalRead(PIN);
  if (r != last) { last = r; changed = millis(); }
  if (r != state && millis() - changed >= DEBOUNCE_MS) {
    state = r;
    Serial.print(state == LOW ? "D " : "U ");
    Serial.println(changed);
  }
}
