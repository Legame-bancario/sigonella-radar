import requests
import time
import os
import threading
from flask import Flask

# Configurazione Flask (per evitare il timeout di Render)
app = Flask(__name__)
@app.route('/')
def home():
    return "Il Radar Sigonella è operativo! (missione artemis)"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# Parte del Bot
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")
LAT, LON = 37.39, 14.92
DISTANZA = 1.0 
visti = set()

def monitora():
    global visti
    url = "https://opensky-network.org/api/states/all"
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        r = requests.get(url, headers=headers, timeout=20)
        if r.status_code == 200:
            dati = r.json().get('states', []) or []
            trovati_ora = set()
            for v in dati:
                lat_a, lon_a = v[7], v[6]
                if lat_a and lon_a and (LAT-DISTANZA < lat_a < LAT+DISTANZA) and (LON-DISTANZA < lon_a < LON+DISTANZA):
                    callsign = (v[1] or "IGNOTO").strip()
                    trovati_ora.add(callsign)
                    if callsign not in visti:
                        requests.post(WEBHOOK_URL, json={"content": f"✈️ **Radar:** `{callsign}` rilevato!"})
            visti = trovati_ora
    except Exception as e:
        print(f"Errore: {e}")

# Avvio in parallelo
if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    print("Radar avviato in parallelo al server web...")
    while True:
        monitora()
        time.sleep(60)
