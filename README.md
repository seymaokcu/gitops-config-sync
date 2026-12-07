# GitOps Tabanlı Konfigürasyon Yönetim Sistemi

Git deposunu **Tek Doğru Kaynak (Single Source of Truth)** olarak kullanarak hedef çalışma ortamının konfigürasyonunu sürekli izleyen, sapmaları (drift) tespit eden ve otonom olarak eşitleyen (self-healing) Python tabanlı GitOps motoru.

## Özellikler (MVP)
- **Repo İzleme (Watcher):** Uzak Git deposundaki değişiklikleri periyodik olarak çeker (`git pull`).
- **Şema Doğrulama (Validator):** Hatalı veya eksik YAML dosyalarının canlı ortama yazılmasını engeller.
- **Derin Fark Tespiti (Differ):** İstenen durum (`desired_state`) ile mevcut durum (`target_env`) arasındaki eklenen, silinen ve değişen anahtarları raporlar.
- **Atomik Senkronizasyon & Self-Healing (Reconciler):** Hedef ortamdaki manuel müdahaleleri yakalar ve ortamı Git'teki duruma geri döndürür.
- **Canlı İzleme Paneli (Dashboard):** FastAPI tabanlı web arayüzü üzerinden anlık senkronizasyon durumunu ve denetim kayıtlarını (`audit.log`) sunar.

## Kurulum ve Çalıştırma
1. Sanal ortamı oluştur ve aktif et:
   `python -m venv venv`
   `.\venv\Scripts\Activate.ps1`
2. Bağımlılıkları yükle:
   `pip install -r requirements.txt`
3. Uygulamayı başlat:
   `python main.py`
4. Tarayıcıdan `http://127.0.0.1:8080` adresine giderek yönetim paneline eriş.

## Testleri Çalıştırma
`pytest -v`