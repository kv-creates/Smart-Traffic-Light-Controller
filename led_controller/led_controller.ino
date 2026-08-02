/*
  LED Traffic Light Controller
  -----------------------------
  Receives commands over serial from the PC-side detection script and
  drives a standard Red / Yellow / Green LED traffic light.

  Serial protocol (115200 baud, newline-terminated):
    "GREEN_LONG" -> extend the green phase, then transition normally
    "NORMAL"     -> run one standard fixed-duration cycle

  Wiring (adjust pins below to match your build):
    RED_PIN    -> Red LED
    YELLOW_PIN -> Yellow LED
    GREEN_PIN  -> Green LED
*/

const int RED_PIN = 13;
const int YELLOW_PIN = 12;
const int GREEN_PIN = 14;

// Timing configuration (milliseconds)
const unsigned long GREEN_EXTEND_MS = 15000;  // extended green duration
const unsigned long YELLOW_MS       = 3000;   // yellow transition duration
const unsigned long NORMAL_RED_MS   = 5000;
const unsigned long NORMAL_PREP_MS  = 1000;   // red + yellow overlap
const unsigned long NORMAL_GREEN_MS = 5000;
const unsigned long NORMAL_YELLOW_MS = 2000;

void setLights(bool red, bool yellow, bool green) {
  digitalWrite(RED_PIN, red ? HIGH : LOW);
  digitalWrite(YELLOW_PIN, yellow ? HIGH : LOW);
  digitalWrite(GREEN_PIN, green ? HIGH : LOW);
}

void runExtendedGreenCycle() {
  setLights(false, false, true);   // green
  delay(GREEN_EXTEND_MS);
  setLights(false, true, false);   // yellow
  delay(YELLOW_MS);
  setLights(true, false, false);   // back to red
}

void runNormalCycle() {
  setLights(true, false, false);          // red
  delay(NORMAL_RED_MS);
  setLights(true, true, false);           // red + yellow (prepare to go)
  delay(NORMAL_PREP_MS);
  setLights(false, false, true);          // green
  delay(NORMAL_GREEN_MS);
  setLights(false, true, false);          // yellow
  delay(NORMAL_YELLOW_MS);
  setLights(true, false, false);          // back to red
}

void setup() {
  Serial.begin(115200);
  pinMode(RED_PIN, OUTPUT);
  pinMode(YELLOW_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);

  setLights(true, false, false);  // start safe: red
  Serial.println("LED controller ready. Waiting for commands...");
}

void loop() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "GREEN_LONG") {
      Serial.println("Command received: GREEN_LONG");
      runExtendedGreenCycle();
    } else if (command == "NORMAL") {
      Serial.println("Command received: NORMAL");
      runNormalCycle();
    } else if (command.length() > 0) {
      Serial.print("Unknown command ignored: ");
      Serial.println(command);
    }
  }
}
