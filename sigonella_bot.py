import requests
import time
import os
import threading
from flask import Flask

# --- CONFIGURAZIONE FLASK (Anti-Timeout) ---
app = Flask(__name__)
@app.route('/')
def home():
    return "Radar Sigonella ONLINE"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# --- CONFIGURAZIONE RADAR ---
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")
LAT, LON = 37.39, 14.92
DISTANZA = 1.2 # Leggermente allargato per beccare più traffico
visti = set()

def invia_discord(messaggio):
    try:
        requests.post(WEBHOOK_URL, json={"content": messaggio}, timeout=10)
    except:
        print("Errore nell'invio a Discord")

def monitora():
    global visti
    url = "https://opensky-network.org/api/states/all"
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        r = requests.get(url, headers=headers, timeout=25)
        if r.status_code == 200:
            dati = r.json().get('states', []) or []
            trovati_ora = set()
            for v in dati:
                lat_a, lon_a = v[7], v[6]
                if lat_a and lon_a and (LAT-DISTANZA < lat_a < LAT+DISTANZA) and (LON-DISTANZA < lon_a < LON+DISTANZA):
                    callsign = (v[1] or "IGNOTO").strip()
                    trovati_ora.add(callsign)
                    if callsign not in visti:
                        invia_discord(f"✈️ **Avvistamento:** `{callsign}` rilevato in zona Sigonella!")
            visti = trovati_ora
    except Exception as e:
        print(f"Errore radar: {e}")

# --- AVVIO SISTEMA ---
if __name__ == "__main__":
    # 1. Facciamo partire il finto sito web
    threading.Thread(target=run_flask, daemon=True).start()
    
    # 2. MANDIAMO IL MESSAGGIO DI BENVENUTO SUBITO
    print("Inviando segnale di test a Discord...")
    invia_discord("🛰️ **Sistema Radar Sigonella ATTIVO**\nIl monitoraggio è partito con successo!")
    
    # 3. Ciclo infinito di monitoraggio
    while True:
        monitora()
        time.sleep(60)
