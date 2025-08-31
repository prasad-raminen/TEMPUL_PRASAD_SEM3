// ESP32 Ultrasonic Sensor with Device Signature
// This code works with the Enhanced Serial Monitor

#define TRIG_PIN 2
#define ECHO_PIN 4

// Device signature for auto-detection
const String DEVICE_SIGNATURE = "ESP32_SENSOR_DATA";

unsigned long lastPrint = 0;
const unsigned long printInterval = 100; // Print every 100ms for ~10Hz sampling rate

void setup() {
  Serial.begin(115200);  // High baud rate for better sampling
  
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  
  delay(2000); // Wait for serial to initialize
  
  // Send device signature on startup
  Serial.println("=== " + DEVICE_SIGNATURE + " ===");
  Serial.println("Device: ESP32 Ultrasonic Sensor");
  Serial.println("Sampling Rate: ~10 Hz");
  Serial.println("Unit: cm");
  Serial.println("================================");
}

void loop() {
  unsigned long currentTime = millis();
  
  // Control sampling rate
  if (currentTime - lastPrint >= printInterval) {
    float distance = getDistance();
    
    // Send data with signature (for auto-detection)
    Serial.println(DEVICE_SIGNATURE + ": " + String(distance, 2));
    
    lastPrint = currentTime;
  }
  
  // Small delay to prevent overwhelming the serial buffer
  delay(10);
}

float getDistance() {
  // Clear the trigger pin
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  
  // Send a 10 microsecond pulse
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  
  // Read the echo pin
  long duration = pulseIn(ECHO_PIN, HIGH, 30000); // 30ms timeout
  
  // Calculate distance (speed of sound = 343 m/s)
  float distance = (duration * 0.034) / 2;
  
  // Return reasonable values (filter out noise)
  if (distance > 0 && distance < 400) {
    return distance;
  } else {
    return -1; // Invalid reading
  }
}
