#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>

#define PINO_LED 2
#define TAMANHO_BLOCO 200

uint8_t macBroadcast[] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
const char ASSINATURA[3] = {'G', '3', '#'};

String bufferSerial = "";

void cadastrarPeer(const uint8_t *mac) {
  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, mac, 6);
  peer.channel = 0;
  peer.encrypt = false;
  esp_now_add_peer(&peer);
}

void enviarParaSlaves(const String &mensagem) {
  const uint8_t *dados = (const uint8_t *)mensagem.c_str();
  size_t total = mensagem.length();
  uint8_t pacote[TAMANHO_BLOCO + 3];

  digitalWrite(PINO_LED, HIGH);
  for (size_t inicio = 0; inicio < total; inicio += TAMANHO_BLOCO) {
    size_t tamanho = min((size_t)TAMANHO_BLOCO, total - inicio);
    memcpy(pacote, ASSINATURA, 3);
    memcpy(pacote + 3, dados + inicio, tamanho);
    esp_now_send(macBroadcast, pacote, tamanho + 3);
    delay(30);
  }
  digitalWrite(PINO_LED, LOW);
}

void setup() {
  Serial.begin(115200);
  pinMode(PINO_LED, OUTPUT);

  WiFi.mode(WIFI_STA);
  WiFi.disconnect(); // Mantém no canal padrão sem tentar buscar roteador

  esp_wifi_set_channel(6, WIFI_SECOND_CHAN_NONE);
  
  if (esp_now_init() != ESP_OK) {
    Serial.println("ERRO: falha ao iniciar ESP-NOW");
    return;
  }

  cadastrarPeer(macBroadcast);
  Serial.println("MASTER PRONTO");
}

void loop() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;

    bufferSerial += c;
    if (c == '\n') {
      if (bufferSerial.startsWith("PAM5:")) {
        enviarParaSlaves(bufferSerial);
        Serial.println("OK:ENVIADO");
      }
      bufferSerial = "";
    }
  }
}

void enviarParaSlaves(const String &mensagem) {
  const uint8_t *dados = (const uint8_t *)mensagem.c_str();
  size_t total = mensagem.length();

  digitalWrite(PINO_LED, HIGH);
  for (size_t inicio = 0; inicio < total; inicio += TAMANHO_BLOCO) {
    size_t tamanho = min((size_t)TAMANHO_BLOCO, total - inicio);
    esp_now_send(macBroadcast, dados + inicio, tamanho);
    delay(25);
  }
  digitalWrite(PINO_LED, LOW);
}