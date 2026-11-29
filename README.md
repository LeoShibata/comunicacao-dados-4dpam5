# Sistema de Comunicação de Dados — Codificação de Linha 4D-PAM5 com ESP32

Aplicação desktop em Python integrada a microcontroladores **ESP-WROOM-32 / ESP32-S** via protocolo **ESP-NOW** para demonstrar, de ponta a ponta, o processo de criptografia, conversão em binário (ASCII Estendido), codificação de linha **4D-PAM5**, transmissão sem fio e reconstrução da mensagem original em múltiplos receptores.

Desenvolvido para a disciplina de **Comunicação de Dados** (Curso de Engenharia de Computação — UTFPR).

## Arquitetura do Sistema

O sistema opera com **3 computadores** distribuídos pelo ambiente, cada um conectado via USB (Serial) a um ESP32:

* **Host A (Master):** cifra a mensagem, converte para binário (`ISO-8859-1`), aplica a codificação 4D-PAM5, plota as 4 formas de onda e envia os símbolos pela porta Serial ao ESP32 Master.
* **ESP32 Master:** recebe o pacote pela Serial, fragmenta em blocos de até 200 bytes (respeitando o limite de 250 bytes do ESP-NOW), adiciona a assinatura da equipe (`G3#`) e transmite via ESP-NOW em modo **broadcast** (`FF:FF:FF:FF:FF:FF`) no **canal Wi-Fi 6** simultaneamente para os dois ESP32 Slaves.
* **ESP32 Slaves (2 unidades):** operam fixados no **canal Wi-Fi 6**, filtram apenas os pacotes recebidos via ESP-NOW que iniciam com a assinatura `G3#` (descartando tráfego de outras equipes) e repassam o conteúdo limpo para a porta Serial dos computadores receptores.
* **Hosts B e C (Slaves):** leem os símbolos pela Serial em *thread* separada, plotam a forma de onda recebida e executam o caminho inverso (4D-PAM5 $\rightarrow$ Binário $\rightarrow$ ASCII Estendido $\rightarrow$ Decifragem).

## Estrutura do Projeto

```text
comunicacao-dados-4dpam5/
├── src_desktop/
│   ├── main.py                  # Interface em tela única (seletor Envio/Recepção e botão progressivo)
│   ├── cifra.py                 # Cifra de César sobre caracteres imprimíveis ISO-8859-1
│   ├── codificador_pam5.py      # Conversão binária (ISO-8859-1) e codificação/decodificação 4D-PAM5
│   ├── grafico_onda.py          # Plotagem das 4 formas de onda (degraus) com Matplotlib
│   └── comunicacao_serial.py    # Comunicação pyserial com leitura assíncrona em thread
├── src_esp32/
│   ├── master/master.ino        # Firmware do ESP32 transmissor (Serial -> ESP-NOW Broadcast / Canal 6 / G3#)
│   └── slave/slave.ino          # Firmware dos ESP32 receptores (ESP-NOW Canal 6 / Filtro G3# -> Serial)
├── requirements.txt             # Dependências Python
└── README.md
```

## Funcionamento Técnico

### 1. Criptografia (`cifra.py`)

Utiliza uma **Cifra de César** (deslocamento padrão = `3`) aplicada exclusivamente sobre os caracteres imprimíveis da tabela **ISO-8859-1** (ASCII `32..126` e acentos/símbolos `161..255`). Isso garante suporte a acentuação em português, mantém a proporção 1:1 no tamanho da mensagem e evita gerar caracteres de controle na porta Serial.

### 2. Codificação de Linha 4D-PAM5 (`codificador_pam5.py`)

Cada caractere cifrado é convertido em 1 byte (8 bits) via `ISO-8859-1`. Esse byte (0 a 255) é dividido em **4 dígitos na base 4** (2 bits por fio/dimensão) e mapeado para os níveis de tensão lógicos do padrão 4D-PAM5 (o nível `0 V` é reservado para detecção de erros):

| Par de Bits | Dígito (Base 4) | Tensão Lógica |
| :--- | :---: | :---: |
| `00` | `0` | `-2 V` |
| `01` | `1` | `-1 V` |
| `10` | `2` | `+1 V` |
| `11` | `3` | `+2 V` |

### 3. Protocolo Serial e Isolamento ESP-NOW

Os símbolos são transmitidos pela porta Serial como texto ASCII no formato:

```text
PAM5:-1,-1,-1,2;-1,1,1,-2;...\n
```

O prefixo `PAM5:` permite que o Python ignore automaticamente mensagens de boot do ESP32, e o caractere `\n` delimita o fim do pacote.

Na camada sem fio (ESP-NOW), para evitar interferência e colisão lógica com outras equipes na mesma sala sem precisar cadastrar endereços MAC manualmente, o firmware aplica duas camadas de isolamento:
* **Canal dedicado:** Master e Slaves operam fixados no **Canal 6** (`esp_wifi_set_channel(6, WIFI_SECOND_CHAN_NONE)`), fugindo do congestionamento do canal padrão (Canal 1).
* **Assinatura de pacote (`G3#`):** cada bloco enviado em *broadcast* recebe o prefixo de 3 bytes `G3#`; os Slaves validam esse cabeçalho e descartam qualquer pacote externo antes de repassar à Serial.

## Instalação e Configuração

### Requisitos de Software (Desktop)

* Python 3.10 ou superior
* Bibliotecas listadas em `requirements.txt`:
  * `customtkinter`
  * `matplotlib`
  * `pyserial`

Para instalar as dependências em um ambiente virtual nos 3 notebooks:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### Requisitos de Hardware e Firmware (ESP32)

* 3 placas **ESP-WROOM-32** ou **ESP32-S**
* **Arduino IDE** com o pacote de placas *ESP32 by Espressif Systems* instalado
* Driver USB-Serial correspondente à placa (**CP2102** ou **CH340**) instalado nos computadores

#### Passo a passo para gravar os ESP32 (feito uma única vez)

1. Na Arduino IDE, selecione a placa **ESP32 Dev Module** e a porta COM correspondente.
2. Grave `src_esp32/master/master.ino` no ESP32 **Master** (configurado em *broadcast* no Canal 6 com assinatura `G3#`, dispensando cadastro manual de endereços MAC).
3. Grave `src_esp32/slave/slave.ino` nos dois ESP32 **Slaves**.

> **Importante:** Feche o Monitor Serial da Arduino IDE antes de conectar pelo aplicativo Python, pois o sistema operacional não permite o uso simultâneo da mesma porta COM.

## Como Executar

Todos os 3 notebooks executam o mesmo aplicativo:

```bash
python src_desktop/main.py
```

1. Na barra superior, selecione a porta `COM` do ESP32 conectado (use o botão **↻** se necessário) e clique em **Conectar**.
2. **No Host A (seletor em `Envio (Master)`):**
   * Digite a mensagem no campo **1. Mensagem Original**.
   * Clique no botão progressivo principal para avançar etapa por etapa: **1. Cifrar (César)** $\rightarrow$ **2. Gerar Binário** $\rightarrow$ **3. Aplicar 4D-PAM5 + Gráfico** $\rightarrow$ **4. Enviar via ESP32**.
   * *(Opcional)* O botão **Loopback** permite testar todo o fluxo localmente no mesmo computador sem os ESP32 conectados, e **Limpar** reinicia a tela.
3. **Nos Hosts B e C (seletor em `Recepção (Slave)`):**
   * Assim que o pacote chegar via ESP-NOW, os símbolos e o gráfico de 4 fios aparecem automaticamente.
   * Clique no botão progressivo principal para executar o caminho inverso: **1. Decodificar 4D-PAM5** $\rightarrow$ **2. Binário $\rightarrow$ ASCII** $\rightarrow$ **3. Decifrar (César)** e exibir a mensagem original.