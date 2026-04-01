import requests
import time
import os

# Configurazione
WEBHOOK_URL = os.environ.get("https://discord.com/api/webhooks/1489003651874951349/iZZOY0pK00mXW71Esodj3WO1DvnoDDmGR1q2TO9BEGa3lWrXRsvQaLxlNmQtbGpJiEdd")
LAT_SIG, LON_SIG = 37.39, 14.92
RAGGIO = 1.5 

visti_precedentemente = set()

def monitora():
    global visti_precedentemente
    url = f"https://opensky-network.org/api/states/all?lamin={LAT_SIG-RAGGIO}&lomin={LON_SIG-RAGGIO}&lamax={LAT_SIG+RAGGIO}&lomax={LON_SIG+RAGGIO}"
    try:
        r = requests.get(url, timeout=20)
        if r.status_code == 200:
            stati = r.json().get('states', []) or []
            callsigns_ora = set()
            for v in stati:
                callsign = (v[1] or "SCONOSCIUTO").strip()
                callsigns_ora.add(callsign)
                if callsign and callsign not in visti_precedentemente:
                    alt = int(v[7]) if v[7] else "n/a"
                    requests.post(WEBHOOK_URL, json={"content": f"🚀 **Radar Sigonella:** `{callsign}` a {alt}m"})
            visti_precedentemente = callsigns_ora
    except: pass

# Messaggio di avvio
requests.post(WEBHOOK_URL, json={"content": "🛰️ **Radar Sigonella Online!** (Post-Artemis Edition)"})

while True:
    monitora()
    time.sleep(30)
