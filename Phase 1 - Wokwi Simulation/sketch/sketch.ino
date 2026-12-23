// AquaGuard: overhead tank level, pump control and night-time leak detection (23IO601 P16)
const int TRIG = 2, ECHO = 3, PUMP = 7, LEAK_LED = 6, BUZ = 8, FLOW = A0, NIGHT = 4;
const int TANK_CM = 200; // empty tank: sensor to bottom = 200 cm
const int LOW_PCT = 25, FULL_PCT = 95;
const int LEAK_FLOW = 100; // flow reading above this at night = possible leak
bool pumpOn = false;
unsigned long leakSince = 0;

long readCm() {
  digitalWrite(TRIG, LOW); delayMicroseconds(2);
  digitalWrite(TRIG, HIGH); delayMicroseconds(10); digitalWrite(TRIG, LOW);
  long us = pulseIn(ECHO, HIGH, 30000);
  return us == 0 ? TANK_CM : us / 58;
}

void setup() {
  pinMode(TRIG, OUTPUT); pinMode(ECHO, INPUT); pinMode(PUMP, OUTPUT);
  pinMode(LEAK_LED, OUTPUT); pinMode(BUZ, OUTPUT); pinMode(NIGHT, INPUT_PULLUP);
  Serial.begin(9600); Serial.println("time_ms,level_pct,pump,flow,night,leak");
}

void loop() {
  int level = 100 - (int)(constrain(readCm(), 0L, (long)TANK_CM) * 100 / TANK_CM);
  if (level <= LOW_PCT) pumpOn = true; // start pump when low
  if (level >= FULL_PCT) pumpOn = false; // stop before overflow
  digitalWrite(PUMP, pumpOn); // relay IN

  int flow = analogRead(FLOW); // potentiometer stands in for a flow sensor
  bool night = digitalRead(NIGHT) == LOW; // slide switch: 1 am - 4 am, nobody uses water
  if (night && flow > LEAK_FLOW) { if (!leakSince) leakSince = millis(); } else leakSince = 0;
  bool leak = leakSince && millis() - leakSince > 5000; // continuous flow for 5 s at night
  digitalWrite(LEAK_LED, leak);
  if (leak) tone(BUZ, 900, 200);

  Serial.print(millis()); Serial.print(','); Serial.print(level); Serial.print(',');
  Serial.print(pumpOn);
  Serial.print(','); Serial.print(flow); Serial.print(','); Serial.print(night);
  Serial.print(',');
  Serial.println(leak);
  delay(1000);
}
