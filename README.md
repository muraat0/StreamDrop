# 🎬 StreamDrop: Web Video & Ses İndirici

![Python](https://img.shields.io/badge/Python-3-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey?logo=flask)
![yt-dlp](https://img.shields.io/badge/yt--dlp-motor-red)
![FFmpeg](https://img.shields.io/badge/FFmpeg-birleştirme-green?logo=ffmpeg)

Bir video bağlantısını yapıştırıp çözünürlük seçerek video ya da yalnızca ses (MP3) indirmeyi sağlayan, kendi bilgisayarınızda çalışan bir web aracı. Arka planda **yt-dlp** ile indirir, **FFmpeg** ile ayrı gelen görüntü ve ses akışlarını tek MP4 dosyasında birleştirir ve indirme ilerlemesini **Server-Sent Events (SSE)** ile arayüze canlı aktarır.

## 🖥️ Ekran Görüntüleri

<!-- TODO: Ekran görüntülerini docs/ klasörüne ekleyip aşağıdaki satırların yorumunu kaldır.
![Bağlantı ve kalite seçimi](docs/kalite-secimi.png)
![Canlı indirme ilerlemesi](docs/ilerleme.png)
-->

## ✨ Özellikler

- **Çok sayıda site:** yt-dlp'nin desteklediği sitelerden indirme yapar (X, TikTok, Instagram, Vimeo gibi). Bir sitenin çalışıp çalışmadığı yt-dlp'nin güncel sürümüne bağlıdır; `baslat.bat` her açılışta yt-dlp'yi günceller.
- **Çözünürlük seçimi:** Bağlantıdaki mevcut çözünürlükleri (1080p, 720p, 480p vb.) listeler ve seçilen çözünürlükte indirir.
- **Sadece ses:** Sesi 192 kbps MP3 olarak çıkarır (FFmpeg gerekir).
- **Görüntü + ses birleştirme:** Ayrı gelen yüksek çözünürlüklü görüntü ve ses akışlarını FFmpeg ile tek MP4 dosyasında birleştirir.
- **Canlı ilerleme:** İndirme yüzdesi, hız ve kalan süre SSE üzerinden arayüze anlık gelir.
- **Geçici dosya temizliği:** Dosya tarayıcıya gönderildikten sonra sunucudaki kopyası silinir.

## ⚙️ Nasıl Çalışıyor?

| Uç | Görevi |
|---|---|
| `POST /api/fetch` | Bağlantının başlığını, küçük resmini ve mevcut çözünürlükleri döndürür (indirme yapmaz) |
| `POST /api/start-download` | İndirmeyi arka plandaki bir iş parçacığında başlatır ve bir görev kimliği döndürür |
| `GET /api/progress/<id>` | O görevin ilerlemesini SSE akışı olarak gönderir |
| `GET /api/get-file?task=<id>` | O göreve ait biten dosyayı tarayıcıya gönderir ve ardından siler; yalnızca geçici indirme klasöründeki dosyaları verir |

İndirme iş parçacığı yt-dlp'nin ilerleme bildirimlerini bir `queue.Queue`'ya yazar; SSE ucu bu kuyruğu okuyup arayüze aktarır.

## 🛠️ Kullanılan Teknolojiler

| Katman | Teknoloji |
|---|---|
| Sunucu | Python 3, Flask |
| İndirme motoru | yt-dlp |
| Medya işleme | FFmpeg |
| Eşzamanlılık | `threading`, `queue`, Server-Sent Events |
| Arayüz | HTML, CSS, JavaScript (`templates/index.html`) |

## 🚀 Kurulum ve Çalıştırma

> Gereksinim: Python 3 ve (önerilir) FFmpeg

### Windows (tek tıkla)

1. `kurulum.bat` ile bağımlılıkları kurun.
2. FFmpeg'i ekleyin (aşağıya bakın).
3. `baslat.bat` ile başlatın. Tarayıcıda `http://localhost:8080` açılır.

### Manuel (tüm platformlar)

```bash
git clone https://github.com/muraat0/StreamDrop.git
cd StreamDrop

python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r requirements.txt
python server.py
```

Ardından tarayıcıda **http://localhost:8080** adresini açın.

### 🎞️ FFmpeg

Görüntü ve sesi birleştirmek ve MP3'e dönüştürmek için FFmpeg gerekir. Dosya boyutu nedeniyle depoda yer almaz. Sunucu açılırken konsolda `FFmpeg Durumu: AKTİF` ya da `BULUNAMADI` yazar.

- **Windows:** [ffmpeg.org/download.html](https://ffmpeg.org/download.html) sayfasındaki Windows derlemelerinden birini indirin, arşivin `bin` klasöründeki `ffmpeg.exe` ve `ffprobe.exe` dosyalarını `server.py` ile aynı klasöre kopyalayın.
- **Linux / macOS:** Paket yöneticinizle kurun (ör. `sudo apt install ffmpeg` veya `brew install ffmpeg`). PATH'te bulunan `ffmpeg` otomatik kullanılır.

## 📂 Proje Yapısı

```text
├── server.py            # Flask API, indirme iş parçacıkları ve SSE
├── templates/
│   └── index.html       # Web arayüzü
├── requirements.txt     # Python bağımlılıkları
├── kurulum.bat          # Windows kurulum betiği
├── baslat.bat           # Windows başlatma betiği (yt-dlp'yi de günceller)
├── ffmpeg.exe           # (depoda yok) Windows'ta elle eklenir
└── ffprobe.exe          # (depoda yok) Windows'ta elle eklenir
```

## 🧪 Testler

```bash
pip install pytest
python -m pytest
```

Testler ağa çıkmaz. İndirilen dosyaların bir kez verilmesini, süresi dolanların silinmesini ve indirme klasörü dışına erişilememesini denetler.

## 📝 Notlar

- Sunucu varsayılan olarak yalnızca bu bilgisayardan (`127.0.0.1:8080`) erişilebilir ve hata ayıklama modu kapalıdır. Ortam değişkenleriyle değiştirilebilir:

  | Değişken | Varsayılan | Açıklama |
  |---|---|---|
  | `STREAMDROP_HOST` | `127.0.0.1` | Aynı ağdaki cihazlara açmak için `0.0.0.0` (yalnızca güvendiğiniz ağda) |
  | `STREAMDROP_PORT` | `8080` | Sunucu portu |
  | `STREAMDROP_DEBUG` | kapalı | Flask hata ayıklama modu için `1` (ağa açıkken kullanmayın) |
  | `STREAMDROP_FILE_TTL` | `1800` | İndirilip tarayıcıya alınmayan dosyaların kaç saniye sonra silineceği |
- Yalnızca indirme hakkınız olan içerikleri indirin; platformların kullanım koşullarına uymak kullanıcının sorumluluğundadır.
