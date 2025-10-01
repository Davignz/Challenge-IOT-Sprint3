from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import paho.mqtt.client as mqtt
import sqlite3, json, time, threading, random

app = FastAPI()

# Banco SQLite
conn = sqlite3.connect("iot.db", check_same_thread=False)
c = conn.cursor()

# Criar tabela para leituras
c.execute("""CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL,
    sensor_type TEXT,
    value TEXT
)""")

# Criar tabela para eventos
c.execute("""CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL,
    sensor TEXT,
    event_type TEXT,
    details TEXT
)""")
conn.commit()

BROKER = "localhost"
PORT = 1883
last_seen = {}

def register_event(sensor, event_type, details=""):
    ts = time.time()
    c.execute("INSERT INTO events (ts, sensor, event_type, details) VALUES (?,?,?,?)",
              (ts, sensor, event_type, details))
    conn.commit()
    print("Evento registrado:", sensor, event_type, details)

def on_message(client, userdata, msg):
    ts = time.time()
    sensor_type = msg.topic.split("/")[1]

    # NOVO SENSOR: parking_tracker
    if sensor_type == "parking_tracker":
        try:
            payload = json.loads(msg.payload.decode())
            plate_number = payload.get("plate_number", "")
            location = payload.get("location", "")
            status = payload.get("status", "")
            confidence = payload.get("confidence", 0.0)

            value = json.dumps(payload)  # Armazenar JSON como texto

            c.execute("INSERT INTO readings (ts, sensor_type, value) VALUES (?,?,?)",
                      (ts, sensor_type, value))
            conn.commit()
            print(f"Persistido: {sensor_type} — {payload}")

            # Evento: Moto saindo ou entrando
            if status == "saindo":
                register_event(sensor_type, "ALERTA", f"Moto saindo: {plate_number}")
            elif status == "entrando":
                register_event(sensor_type, "INFO", f"Moto entrando: {plate_number}")

        except Exception as e:
            print("Erro ao processar parking_tracker:", e)

    # Sensores genéricos
    else:
        try:
            value = float(msg.payload.decode())
            last_seen[sensor_type] = ts

            c.execute("INSERT INTO readings (ts, sensor_type, value) VALUES (?,?,?)",
                      (ts, sensor_type, value))
            conn.commit()
            print("Persistido:", sensor_type, value)

            if sensor_type == "temperature" and value > 30:
                register_event(sensor_type, "ALERTA", f"Temperatura alta: {value}°C")

        except Exception as e:
            print("Erro ao processar sensor:", sensor_type, e)

# MQTT
mqttc = mqtt.Client()
mqttc.on_message = on_message
mqttc.connect(BROKER, PORT, 60)
mqttc.subscribe("sensors/#")

def mqtt_loop():
    mqttc.loop_forever()

threading.Thread(target=mqtt_loop, daemon=True).start()

# Monitorar desconexões
def monitor_disconnection():
    while True:
        now = time.time()
        for sensor, last in list(last_seen.items()):
            if now - last > 10:
                register_event(sensor, "DESCONECTADO", "Sem dados há mais de 10s")
                last_seen.pop(sensor)
        time.sleep(5)

threading.Thread(target=monitor_disconnection, daemon=True).start()

# MOCK de visão computacional Mottu
def simulate_parking_tracker():
    placas = ["ABC1234", "XYZ9876", "MOT4567", "CAR7890"]
    vagas = [f"Vaga {i}" for i in range(1, 21)]
    status_options = ["entrando", "estacionado", "saindo"]

    while True:
        placa = random.choice(placas)
        vaga = random.choice(vagas)
        status = random.choices(status_options, weights=[0.2, 0.6, 0.2])[0]  # mais chances de estar estacionado

        payload = {
            "plate_number": placa,
            "location": vaga,
            "status": status,
            "confidence": round(random.uniform(0.85, 0.99), 2)  # confiança do reconhecimento
        }

        mqttc.publish("sensors/parking_tracker", json.dumps(payload))
        print("📸 Visão Computacional Simulada:", payload)
        time.sleep(3)  # atualização a cada 3s

threading.Thread(target=simulate_parking_tracker, daemon=True).start()

# Rotas API
@app.get("/readings")
def list_readings():
    rows = c.execute("SELECT * FROM readings ORDER BY ts DESC LIMIT 20").fetchall()
    return [{"id": r[0], "timestamp": r[1], "sensor_type": r[2], "value": json.loads(r[3]) if r[2]=="parking_tracker" else r[3]} for r in rows]

@app.get("/events")
def list_events():
    rows = c.execute("SELECT * FROM events ORDER BY ts DESC LIMIT 20").fetchall()
    return [{"id": r[0], "timestamp": r[1], "sensor": r[2], "event_type": r[3], "details": r[4]} for r in rows]

# Arquivos estáticos em /static
app.mount("/static", StaticFiles(directory=".", html=True), name="static")
app.mount("/", StaticFiles(directory=".", html=True), name="static")
