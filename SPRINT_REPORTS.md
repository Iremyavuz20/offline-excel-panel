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

### Workstream A · Data & Analytics — Ahmet Talha Akyol (DuckDB Core & SQL Engine Lead)

1. **What was learned:** DuckDB'nin yerleşik `read_xlsx()` fonksiyonu ilk kullanımda internetten `excel` eklentisini indirmeye çalışıyor ve tamamen offline (air-gap) ortamda başarısız oluyor. Ayrıca `pandas 3.x` sürümünde saf metin sütunları `object` yerine `StringDtype` ile temsil edilebiliyor; şema doğrulamada her iki tipi birlikte kontrol etmek gerekiyor. Türkçe Excel dışa aktarımları çoğunlukla `;` ayracı ve `utf-8-sig` veya `cp1254` kodlamasıyla geliyor.
2. **What was attempted and what failed:** İlk tasarımda Excel dosyalarını doğrudan DuckDB `read_xlsx()` ile okuma yaklaşımı internetsiz ortamda eklenti indirme hatası verdiği için elendi. Ayrıca `basic_kpis(con)` dönüş sözlüğüne doğrudan yeni anahtarlar eklemek, mevcut `tests/test_smoke.py` içindeki birebir sözlük eşitliği testini kıracağı için bu yaklaşım terk edildi.
3. **Decisions made and the reasoning:** (a) `.xlsx` dosyaları tamamen bellek içinde `pandas + openpyxl` ile okunup DuckDB'ye DataFrame olarak kaydedildi — pip ile kurulu paketler internetsiz ortamda güvenilir çalıştığı için. (b) DuckDB bağlantısında `:memory:`, `memory_limit='2GB'`, `threads=2`, `autoinstall_known_extensions=false`, `autoload_known_extensions=false`, `enable_external_access=false` ve `lock_configuration=true` ayarları zorunlu kılındı — KVKK gereği yerel disk/ağ erişimini ve sonradan ayar değişimini teknik olarak engellemek için. (c) `basic_kpis(con)` imzası ve çıktısı korunurken vektörize sayısal KPI'lar (`sum`, `mean`, `median`, `min`, `max`, `null_count`) için ayrı `numeric_kpis(con)` ve `summary_kpis(con)` fonksiyonları ile Scenario C şema doğrulama kontrolleri (`validate_schema`) eklendi — `app.py` ve mevcut test sözleşmelerini bozmadan Workstream B entegrasyonunu kolaylaştırmak için.
4. **Newly identified learning needs:** 100.000+ satırlı sentetik Türkçe Excel dosyalarında `openpyxl` okuma süresi ile DuckDB vektörize KPI sorgu süresinin birlikte benchmark edilmesi (Kerem ve Fatmanur ile koordineli) ve UI tarafında `summary_kpis()` / `schema_preview()` çıktılarının Pelin ile entegre edilmesi.

### Workstream A · Data & Analytics — Muhammed Fatih Erayman (Anomaly Detection & Export Developer)

_(eklenecek)_

### Workstream C · QA, KVKK & Delivery — Fatmanur Durak, Muhammed Cavit Demirtaş, Hevin Nisan Ateş, Kerem Kopar

_(eklenecek)_
