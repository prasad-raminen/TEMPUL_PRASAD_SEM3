// HC-SR04 Ultrasonic Sensor with Arduino
// Complete code for continuous distance measurement via serial communication

#define TRIG_PIN 5   // Trigger pin connected to Arduino digital pin 9
#define ECHO_PIN 18  // Echo pin connected to Arduino digital pin 10

unsigned long measurementCount = 0;

void setup() {
  // Initialize serial communication at 9600 baud rate
  Serial.begin(115200);
  
  // Configure pins
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  
  // Print header information
  Serial.println("========================================");
  Serial.println("Arduino + HC-SR04 Ultrasonic Sensor");
  Serial.println("========================================");
  Serial.println("Measuring distances continuously...");
  Serial.println("Range: 2cm to 400cm");
  Serial.println("----------------------------------------");
  Serial.println();
  
  // Allow sensor to stabilize
  delay(1000);
}

void loop() {
  // Increment measurement counter
  measurementCount++;
  
  // Clear the trigger pin by setting it LOW
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  
  // Trigger the sensor by sending a HIGH pulse for 10 microseconds
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  
  // Read the echo pin duration (time for sound wave to return)
  long duration = pulseIn(ECHO_PIN, HIGH);
  
  // Calculate distance in centimeters
  // Formula: distance = (duration * speed of sound) / 2
  // Speed of sound = 343 m/s = 0.0343 cm/microsecond
  float distanceCm = duration * 0.0343 / 2;
  
  // Calculate distance in inches
  float distanceInch = distanceCm / 2.54;
  
  // Get current time in milliseconds
  unsigned long currentTime = millis();
  
  // Display measurement number and timestamp
  Serial.print("Measurement #");
  Serial.print(measurementCount);
  Serial.print(" | Time: ");
  Serial.print(currentTime);
  Serial.print(" ms");
  Serial.println();
  
  // Display distance measurements
  Serial.print("Distance: ");
  Serial.print(distanceCm);
  Serial.print(" cm (");
  Serial.print(distanceInch);
  Serial.print(" inches)");
  
  // Add range indicators for better understanding
  if (distanceCm < 0.09) {
    Serial.print(" [TOO CLOSE - MIN 2cm]");
  } else if (distanceCm < 10) {
    Serial.print(" [VERY CLOSE]");
  } else if (distanceCm < 30) {
    Serial.print(" [CLOSE]");
  } else if (distanceCm < 100) {
    Serial.print(" [MEDIUM RANGE]");
  } else if (distanceCm < 200) {
    Serial.print(" [FAR]");
  } else if (distanceCm < 400) {
    Serial.print(" [VERY FAR]");
  } else {
    Serial.print(" [OUT OF RANGE]");
  }
  
  Serial.println();
  
  // Output in JSON format for easy data parsing
  Serial.print("JSON: {");
  Serial.print("\"measurement\":");
  Serial.print(measurementCount);
  Serial.print(",\"timestamp\":");
  Serial.print(currentTime);
  Serial.print(",\"distance_cm\":");
  Serial.print(distanceCm);
  Serial.print(",\"distance_inch\":");
  Serial.print(distanceInch);
  Serial.print(",\"raw_duration\":");
  Serial.print(duration);
  Serial.println("}");
  
  // Print separator line for readability
  Serial.println("----------------------------------------");
  
  // Wait 1 second before next measurement
  delay(1000);
}
