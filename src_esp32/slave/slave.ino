#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>

#define PINO_LED 2

uint8_t bufferRecebido[256];
volatile int tamanhoRecebido = 0;
volatile bool temDados = false;

#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
void aoReceber(const esp_now_recv_info_t *info, const uint8_t *dados, int tamanho) {
#else
void aoReceber(const uint8_t *mac, const uint8_t *dados, int tamanho) {
#endif
  if (tamanho > 3 && tamanho <= (int)sizeof(bufferRecebido) &&
      dados[0] == 'G' && dados[1] == '3' && dados[2] == '#') {
    memcpy(bufferRecebido, dados + 3, tamanho - 3);
    tamanhoRecebido = tamanho - 3;
    temDados = true;
  }
}

void setup() {
  Serial.begin(115200);
  delay(500);
  pinMode(PINO_LED, OUTPUT);

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();

  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(6, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);

  if (esp_now_init() != ESP_OK) {
    Serial.println("ERRO: falha ao iniciar ESP-NOW");
    return;
  }

  esp_now_register_recv_cb(aoReceber);
  Serial.println("SLAVE PRONTO");
}

void loop() {
  if (temDados) {
    digitalWrite(PINO_LED, HIGH);
    Serial.write(bufferRecebido, tamanhoRecebido);
    temDados = false;
    digitalWrite(PINO_LED, LOW);
  }
}
