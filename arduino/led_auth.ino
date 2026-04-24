const int LED_PIN = 13;
String incomingCommand = "";

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  if (Serial.available() > 0) {
    incomingCommand = Serial.readStringUntil('\n');
    incomingCommand.trim();

    if (incomingCommand == "LED_ON") {
      digitalWrite(LED_PIN, HIGH);
      Serial.println("LED ligado");
    } else if (incomingCommand == "LED_OFF") {
      digitalWrite(LED_PIN, LOW);
      Serial.println("LED desligado");
    } else {
      Serial.println("Comando desconhecido");
    }
  }
}
