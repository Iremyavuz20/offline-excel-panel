# Weekly Sprint Reports

Derleyen: Hevin Nisan Ateş (Project & Sprint Coordinator). Her workstream kendi bölümünü buraya ekler (PR ile); Hevin haftalık olarak derleyip Final Team Report'a (Section B) işler.

Her girdide şu 4 başlık **zorunlu** (hocanın istediği format budur):
1. **What was learned** — ne öğrenildi
2. **What was attempted and what failed** — ne denendi, ne başarısız oldu
3. **Decisions made and the reasoning** — hangi kararlar, neden
4. **Newly identified learning needs** — yeni fark edilen öğrenme ihtiyaçları

## Hafta 1 — Setup & Core Skeleton (27-28 Aralık 2026)

### Workstream B · UI & Integration — İrem Nur Yavuz (Software Architecture & Integration Lead)

1. **What was learned:** GitHub CLI'nin oturum durumu login komutunun kendisinden değil, yerel `~/.config` klasörünün dosya izinlerinden etkileniyor. Branch protection kuralları admin için bypass edilebilir şekilde ayarlanabiliyor (`enforce_admins=false`), bu da entegrasyon lideri için acil düzeltmelerde esneklik sağlıyor.
2. **What was attempted and what failed:** İlk `gh auth login` denemesi, `~/.config` klasörünün root kullanıcısına ait olması yüzünden `permission denied` hatasıyla başarısız oldu.
3. **Decisions made and the reasoning:** (a) `chown` ile klasör sahipliği düzeltilip giriş tekrarlandı — kullanıcıya ait olmayan bir sistem klasörü engel olduğu için. (b) `main` dalına doğrudan push kapatıldı, PR + 1 onay zorunlu kılındı — GIT_REHBERI.md'de tarif edilen "branch → PR → review → merge" akışını teknik olarak da zorunlu kılmak için. (c) Fonksiyon isimleri/parametreleri sabit tutulacak — `app.py` ve testler onları doğrudan çağırdığı için.
4. **Newly identified learning needs:** Ekibin PR/review akışına (branch aç → push → PR → onay → merge) ilk kez geçmesi; herkesin bu akışa alışması gerekiyor.

### Workstream A · Data & Analytics — Ahmet Talha Akyol, Muhammed Fatih Erayman

_(eklenecek — not: DuckDB'nin `read_xlsx()` fonksiyonunun offline ortamda internet extension indirmeye çalışıp başarısız olması ve bunun yerine pandas+openpyxl'e geçilmesi kararı, hem "what was attempted and what failed" hem "decisions made" başlıklarına birebir örnek. Bkz. `README.md` → "Offline and privacy rules" madde 1.)_

### Workstream C · QA, KVKK & Delivery — Fatmanur Durak, Muhammed Cavit Demirtaş, Hevin Nisan Ateş, Kerem Kopar

_(eklenecek)_
