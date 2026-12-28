# Weekly Sprint Reports

Derleyen: Hevin Nisan Ateş (Project & Sprint Coordinator). Her workstream kendi bölümünü buraya ekler; Hevin haftalık olarak derleyip Final Team Report'a (Section B) işler.

Her girdi şu soruları yanıtlar: ne yapıldı, ne denendi/nerede takılındı, hangi kararlar alındı, yeni öğrenme ihtiyacı ne.

## Hafta 1 — Setup & Core Skeleton (27-28 Aralık 2026)

### Workstream B · UI & Integration — İrem Nur Yavuz (Software Architecture & Integration Lead)

- **Ne yapıldı:** Proje iskeleti kuruldu (`analytics/` paketi + `analytics/ui/` alt paketi), `app.py` tüm modülleri (loader, db, anomaly, export, UI) birbirine bağlıyor. `requirements.txt` / `requirements-dev.txt`, `.gitignore`, `.streamlit/config.toml` hazırlandı. Git reposu başlatılıp GitHub'a push edildi, `main` dalı branch protection ile korumaya alındı (PR + 1 onay zorunlu, direkt push ve force-push kapalı). Ekip üyeleri repoya collaborator olarak davet edildi.
- **Ne denendi / nerede takıldık:** `gh auth login` sırasında yerel `~/.config` klasörünün root kullanıcısına ait olması nedeniyle GitHub CLI giriş yapamadı; `chown` ile klasör sahipliği düzeltilerek çözüldü.
- **Alınan kararlar:** Herkes kendi branch'inde çalışıp Pull Request ile `main`'e katkı verecek; fonksiyon isimleri ve parametreleri sabit tutulacak çünkü `app.py` ve testler onları doğrudan çağırıyor.
- **Yeni öğrenme ihtiyacı:** Ekibin PR/review akışına (branch aç → push → PR → onay → merge) ilk kez geçmesi; herkesin bu akışa alışması gerekiyor.

### Workstream A · Data & Analytics

_(Ahmet Talha, Muhammed Fatih — eklenecek)_

### Workstream C · QA, KVKK & Delivery

_(Fatmanur, Muhammed Cavit, Hevin, Kerem — eklenecek)_
