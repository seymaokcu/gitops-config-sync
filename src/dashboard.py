from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pathlib import Path
from src.reconciler import state, reconcile_once, TARGET_PATH
from src.logger import get_recent_logs

app = FastAPI(title="GitOps Config Sync Engine")

@app.get("/api/status")
def api_status():
    target_content = TARGET_PATH.read_text(encoding="utf-8") if TARGET_PATH.exists() else "Henüz oluşturulmadı."
    return {
        "status": state.status,
        "commit": state.last_commit,
        "commit_msg": state.last_commit_msg,
        "last_sync": state.last_sync_time,
        "last_diff": state.last_diff,
        "error": state.error_message,
        "target_config": target_content,
        "logs": get_recent_logs(10)
    }

@app.post("/api/sync-now")
def trigger_sync():
    return reconcile_once()

@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>GitOps Config Sync Dashboard</title>
        <style>
            body { font-family: 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 24px; }
            .container { max-width: 1000px; margin: auto; }
            .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 16px; }
            .badge { padding: 8px 16px; border-radius: 8px; font-weight: bold; font-size: 14px; }
            .SYNCED { background: #065f46; color: #34d399; border: 1px solid #10b981; }
            .SYNC_ERROR, .ERROR { background: #7f1d1d; color: #fca5a5; border: 1px solid #ef4444; }
            .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; }
            .card { background: #1e293b; padding: 18px; border-radius: 10px; border: 1px solid #334155; }
            h2 { margin-top: 0; font-size: 16px; color: #38bdf8; }
            pre { background: #0f172a; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 13px; color: #f8fafc; }
            button { background: #2563eb; color: white; border: none; padding: 10px 16px; border-radius: 6px; cursor: pointer; font-weight: 600; }
            button:hover { background: #1d4ed8; }
            .log-item { border-bottom: 1px solid #334155; padding: 8px 0; font-size: 13px; }
            .meta { color: #94a3b8; font-size: 12px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div>
                    <h1 style="margin:0; font-size:22px;">GitOps Konfigürasyon Yönetim Paneli</h1>
                    <div class="meta" id="commitInfo">Commit yükleniyor...</div>
                </div>
                <div style="display:flex; gap:12px; align-items:center;">
                    <span id="statusBadge" class="badge">BEKLENİYOR</span>
                    <button onclick="manualSync()">Şimdi Eşitle</button>
                </div>
            </div>

            <div id="errorBox" style="display:none; margin-top:16px; padding:12px; background:#7f1d1d; border-radius:8px; color:#fecaca;"></div>

            <div class="grid">
                <div class="card">
                    <h2>Hedef Ortam Aktif Konfigürasyonu (target_env/config.yaml)</h2>
                    <pre id="targetConfig">Yükleniyor...</pre>
                </div>
                <div class="card">
                    <h2>Son Tespit Edilen Fark (Last Drift Diff)</h2>
                    <pre id="lastDiff">{}</pre>
                </div>
            </div>

            <div class="card" style="margin-top:20px;">
                <h2>Denetim Kayıtları (Audit Logs)</h2>
                <div id="logList"></div>
            </div>
        </div>

        <script>
            async function fetchStatus() {
                const res = await fetch('/api/status');
                const data = await res.json();
                const badge = document.getElementById('statusBadge');
                badge.textContent = data.status;
                badge.className = 'badge ' + data.status;

                document.getElementById('commitInfo').textContent = `Aktif Commit: ${data.commit} (${data.commit_msg}) | Son Eşitleme: ${data.last_sync}`;
                document.getElementById('targetConfig').textContent = data.target_config;
                document.getElementById('lastDiff').textContent = JSON.stringify(data.last_diff, null, 2);

                const errBox = document.getElementById('errorBox');
                if (data.error) {
                    errBox.style.display = 'block';
                    errBox.textContent = 'Hata: ' + data.error;
                } else {
                    errBox.style.display = 'none';
                }

                const logHtml = data.logs.map(l => `
                    <div class="log-item">
                        <strong>[${l.timestamp}]</strong> <span style="color:#38bdf8">${l.status}</span> (${l.commit}) - ${l.message}
                    </div>
                `).join('');
                document.getElementById('logList').innerHTML = logHtml || '<div class="meta">Henüz kayıt yok.</div>';
            }

            async function manualSync() {
                await fetch('/api/sync-now', { method: 'POST' });
                fetchStatus();
            }

            fetchStatus();
            setInterval(fetchStatus, 3000);
        </script>
    </body>
    </html>
    """