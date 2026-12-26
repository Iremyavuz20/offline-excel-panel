# Git Kullanım Rehberi (Takım İçin)

Bu rehber Git'i ilk kez kullananlar için. Sorun olursa Teams kanalına yazın, İrem yardım eder.

## Bir kez yapılacaklar

1. [git-scm.com](https://git-scm.com) adresinden Git'i kurun.
2. GitHub hesabı açın ve kullanıcı adınızı Teams'te İrem'e yazın. İrem sizi repoya ekleyecek, gelen daveti kabul edin.
3. Adınızı ve e-postanızı tanıtın:
   ```bash
   git config --global user.name "Adınız Soyadınız"
   git config --global user.email "github-epostaniz@ornek.com"
   ```
4. Repoyu bilgisayarınıza indirin ve kurulumu yapın (README'deki "Quick start").

## Her çalışmaya başlarken

```bash
git checkout main
git pull
git checkout -b ad/kisa-aciklama      # örnek: fatih/outlier-detection
```

`main` dalında doğrudan çalışmayın. Herkes kendi dalında çalışır.

## Çalışırken ve bitirince

```bash
pytest                                # testler geçiyor mu?
git add analytics/anomaly.py          # sadece değiştirdiğiniz dosyalar
git commit -m "Add IQR outlier detection"
git push -u origin ad/kisa-aciklama
```

Sonra GitHub'da **Pull Request** açın ve Teams'te linkini paylaşın. İrem inceleyip `main` dalına ekleyecek (merge).

## Kurallar

- Gerçek kişisel veri içeren dosyaları **asla** commit etmeyin. Sadece `data/samples/` içindeki sentetik veriler.
- Başkasının dosyasını değiştirmeniz gerekirse önce Teams'te o kişiye haber verin.
- Fonksiyon isimlerini ve parametrelerini değiştirmeyin, `app.py` onları kullanıyor. Değişiklik gerekiyorsa İrem'e yazın.
- Yeni bir kütüphane gerekiyorsa `requirements.txt` dosyasına sürümüyle ekleyin ve Teams'te duyurun.
- Rol değişikliği kuralı 4'e göre: bir görevi devretmeden önce son kodunuzu push edin ve Teams'e kısa bir devir notu yazın.

## Sık karşılaşılan sorunlar

| Sorun | Çözüm |
| --- | --- |
| `git push` yetki hatası veriyor | Repo davetini kabul ettiniz mi? GitHub'a giriş yapın. |
| `git pull` sonrası "conflict" uyarısı | Hiçbir şeyi silmeden Teams'ten İrem'e yazın. |
| `ModuleNotFoundError` | Sanal ortamı (`.venv`) aktif ettiniz mi? `pip install -r requirements-dev.txt` |
