import threading
import time
import uvicorn
from src.reconciler import reconcile_once
from src.dashboard import app

def reconciliation_loop(interval_seconds: int = 5):
    while True:
        reconcile_once()
        time.sleep(interval_seconds)

if __name__ == "__main__":
    reconcile_once()
    worker = threading.Thread(target=reconciliation_loop, args=(5,), daemon=True)
    worker.start()
    uvicorn.run(app, host="127.0.0.1", port=8080)