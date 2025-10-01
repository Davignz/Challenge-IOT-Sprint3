# Dashboard Mottu - Estacionamento Inteligente

![Dashboard](image.png)

## 📌 Descrição do Projeto
Este projeto consiste em um sistema de monitoramento inteligente para estacionamento de motos, inspirado na visão computacional da empresa **Mottu**.  
O sistema utiliza **FastAPI**, **MQTT** e **SQLite** para coletar e exibir dados em tempo real sobre motos entrando, estacionadas e saindo.

---

## ⚙ Tecnologias Utilizadas
- **Python 3.11+**
- **FastAPI**
- **Paho-MQTT**
- **SQLite**
- **HTML, CSS, JavaScript**
- **Chart.js**

---

## 🚀 Como Rodar o Projeto

### Pré-requisitos
- Python instalado
- MQTT Broker ativo (ex: Mosquitto)
- Git (opcional)

### Passos
1. Clonar o repositório:
   ```bash
   git clone <LINK_DO_REPOSITORIO>
   cd <PASTA_DO_PROJETO>
2. Instalar dependências:
   ```bash
   pip install fastapi uvicorn paho-mqtt
3. Rodar o servidor FastAPI:
   ```bash
   uvicorn main:app --reload
4. Abrir navegador no endereço:
   ```bash
   http://localhost:8000
## 📊 Funcionalidades
* Monitoramento em tempo real de motos no estacionamento.

* Registro de eventos (entrada, saída, desconexão de sensores).

* Dashboard com gráficos:

  * Status das motos.
  * Confiança do reconhecimento.

* Log de leituras em tempo real.

## 🎯 Resultados Parciais
* Simulação de dados usando visão computacional fictícia.

* Dashboard atualizado a cada 3 segundos.

* Eventos registrados em banco SQLite.

* Demonstração da integração MQTT + FastAPI.

## 📂 Estrutura do Projeto
```cpp
.
├── main.py
├── iot.db
├── index.html
├── README.md
```
## 🔗 Links Importantes

* Vídeo de Apresentação: [LINK_DO_YOUTUBE]

* Repositório GitHub: [[Challenge-IOT-Sprint3]](https://github.com/Davignz/Challenge-IOT-Sprint3)