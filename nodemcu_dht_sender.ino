/*
 * ============================================================
 *  DHT Sensor → NodeMCU → Flask Server → Streamlit Dashboard
 * ============================================================
 * Board  : NodeMCU 1.0 (ESP-12E Module)
 * Sensor : DHT11 connected to pin D4
 *
 * Wiring:
 *   DHT VCC  → NodeMCU 3V3
 *   DHT DATA → NodeMCU D4
 *   DHT GND  → NodeMCU GND
 *
 * Before uploading:
 *   1. Set WIFI_SSID and WIFI_PASSWORD to your network
 *   2. Set SERVER_IP to your PC's local IP (run `ipconfig` in cmd)
 *   3. Change DHTTYPE to DHT22 if you are using a DHT22 sensor
 * ============================================================
 */

#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <DHT.h>

// ── Configuration ──────────────────────────────────────────
const char* WIFI_SSID     = "Chicken biryani";       // <-- change this
const char* WIFI_PASSWORD = "12345678";   // <-- change this
const char* SERVER_IP     = "172.20.112.205";        // Your PC's IP on this WiFi network
const int   SERVER_PORT   = 5050;

// DHT Sensor setup
#define DHTPIN   D4       // Data pin connected to D4
#define DHTTYPE  DHT22    // Change to DHT22 if you have a DHT22

// How often to send data (milliseconds)
const unsigned long SEND_INTERVAL = 30000; // 30 seconds
// ───────────────────────────────────────────────────────────

DHT dht(DHTPIN, DHTTYPE);
WiFiClient wifiClient;

unsigned long lastSendTime = 0;

void setup() {
  Serial.begin(115200);
  delay(100);

  Serial.println();
  Serial.println("============================================");
  Serial.println("  DHT Sensor → Flask Server Sender");
  Serial.println("============================================");

  // Start DHT sensor
  dht.begin();
  Serial.println("DHT sensor initialized.");

  // Connect to WiFi
  Serial.print("Connecting to WiFi: ");
  Serial.println(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int attempt = 0;
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    attempt++;
    if (attempt > 40) {
      Serial.println("\nFailed to connect! Restarting...");
      ESP.restart();
    }
  }

  Serial.println();
  Serial.println("✓ WiFi Connected!");
  Serial.print("  NodeMCU IP: ");
  Serial.println(WiFi.localIP());
  Serial.print("  Sending data to: http://");
  Serial.print(SERVER_IP);
  Serial.print(":");
  Serial.print(SERVER_PORT);
  Serial.println("/data");
  Serial.println("============================================");
}

void loop() {
  unsigned long currentTime = millis();

  // Send data every SEND_INTERVAL milliseconds
  if (currentTime - lastSendTime >= SEND_INTERVAL || lastSendTime == 0) {
    lastSendTime = currentTime;
    readAndSendData();
  }
}

void readAndSendData() {
  // Read temperature and humidity
  float temperature = dht.readTemperature();  // Celsius
  float humidity    = dht.readHumidity();

  // Check if reading is valid
  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("[ERROR] Failed to read from DHT sensor!");
    Serial.println("  Check: VCC → 3V3, DATA → D4, GND → GND");
    return;
  }

  Serial.println("──────────────────────────────");
  Serial.print("  Temperature : ");
  Serial.print(temperature, 1);
  Serial.println(" °C");
  Serial.print("  Humidity    : ");
  Serial.print(humidity, 1);
  Serial.println(" %");

  // Check WiFi connection
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("[WARN] WiFi disconnected. Reconnecting...");
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    delay(3000);
    return;
  }

  // Build the server URL
  String url = "http://" + String(SERVER_IP) + ":" + String(SERVER_PORT) + "/data";

  // Build JSON body
  String jsonBody = "{\"temperature\":" + String(temperature, 1) +
                    ",\"humidity\":"    + String(humidity, 1) + "}";

  // Send HTTP POST request
  HTTPClient http;
  http.begin(wifiClient, url);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(10000); // 10 second timeout

  Serial.print("  Sending to: ");
  Serial.println(url);

  int httpCode = http.POST(jsonBody);

  if (httpCode > 0) {
    Serial.print("  ✓ HTTP Response: ");
    Serial.println(httpCode);
    if (httpCode == 200) {
      String response = http.getString();
      Serial.print("  Server replied: ");
      Serial.println(response);
    }
  } else {
    Serial.print("  ✗ HTTP Error: ");
    Serial.println(http.errorToString(httpCode));
    Serial.println("  Make sure sensor_server.py is running on your PC!");
  }

  http.end();
  Serial.println("──────────────────────────────");
}
