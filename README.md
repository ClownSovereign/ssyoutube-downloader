# SSYouTube İndirici

Flask ve [yt-dlp](https://github.com/yt-dlp/yt-dlp) tabanlı, tek dosyalık basit bir YouTube video/ses indirme arayüzü. Video linkini yapıştırıp mevcut çözünürlük/ses formatlarını görüp seçtiğiniz formatı ilerleme çubuğuyla indirebilirsiniz.

## Özellikler

- Video URL'sinden başlık, kanal, süre, izlenme sayısı ve kapak görselini çekme
- Mevcut video (mp4/webm) ve ses (m4a/mp3/webm/opus) formatlarını listeleme
- Arka planda thread ile indirme, canlı ilerleme yüzdesi/hız/ETA takibi
- İndirme tamamlanınca dosyayı tarayıcıya otomatik gönderme

## Kurulum

```bash
git clone https://github.com/<kullanici-adiniz>/ssyoutube-indirici.git
cd ssyoutube-indirici
python -m venv venv
source venv/bin/activate   
pip install -r requirements.txt
```

> **Not:** Birleştirilmiş (video+ses) indirmeler için sisteminizde [ffmpeg](https://ffmpeg.org/download.html) kurulu olmalı. yt-dlp, seçtiğiniz video formatını en iyi ses parçasıyla birleştirirken ffmpeg kullanır.

## Çalıştırma

```bash
python app.py
```

Tarayıcıdan `http://localhost:5000` adresine gidin.

## Proje Yapısı

```
ssyoutube-indirici/
├── app.py            # Flask uygulaması (arayüz + API uç noktaları)
├── requirements.txt  # Python bağımlılıkları
├── downloads/        # İndirilen dosyaların geçici olarak tutulduğu klasör (git'e dahil değil)
├── .gitignore
├── LICENSE
└── README.md
```

## Önemli Uyarı

Bu proje eğitim/kişisel kullanım amaçlıdır. YouTube içeriklerini indirmek, YouTube'un [Hizmet Şartları](https://www.youtube.com/t/terms) ile çelişebilir ve telif hakkı kısıtlamalarına tabi olabilir. Bu aracı yalnızca haklarına sahip olduğunuz veya indirmeye izinli olduğunuz içerikler için kullanın; sorumluluk kullanıcıya aittir.

## Lisans

[MIT](LICENSE)
