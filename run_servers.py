import subprocess
import sys
import time

SERVERS = [
    "budget_server.py",
    "search_server.py",
    "weather_server.py",
    "currency_server.py",
    "calculator_server.py",
]

processes = []
try:
    for s in SERVERS:
        p = subprocess.Popen([sys.executable, f"servers/{s}"])
        processes.append(p)
        print(f"Lancé : {s}")
        time.sleep(0.5)
    print("\nTous les serveurs tournent. Ctrl+C pour tout arrêter.")
    for p in processes:
        p.wait()
except KeyboardInterrupt:
    print("\nArrêt des serveurs...")
    for p in processes:
        p.terminate()