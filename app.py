from flask import Flask, request, jsonify, send_file, render_template_string
import yt_dlp
import os
import threading
import uuid
import time

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

progress_store = {}

HTML = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>YT İndirici</title>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: #0f0f0f;
    color: #fff;
    min-height: 100vh;
    display: flex;
    align-items: flex-start;
    justify-content: center;
    padding: 40px 16px;
  }
  .container { width: 100%; max-width: 680px; }
  .logo {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 32px;
  }
  .logo-icon {
    background: #ff0000;
    border-radius: 10px;
    width: 44px; height: 32px;
    display: flex; align-items: center; justify-content: center;
  }
  .logo-icon svg { width: 22px; height: 16px; }
  .logo h1 { font-size: 22px; font-weight: 600; }
  .logo h1 span { color: #ff0000; }

  .input-row {
    display: flex;
    gap: 8px;
    margin-bottom: 20px;
  }
  input[type=text] {
    flex: 1;
    background: #1a1a1a;
    border: 1px solid #333;
    border-radius: 8px;
    color: #fff;
    font-size: 14px;
    padding: 0 14px;
    height: 44px;
    outline: none;
    transition: border-color 0.15s;
  }
  input[type=text]:focus { border-color: #ff0000; }
  input[type=text]::placeholder { color: #555; }

  button {
    background: #ff0000;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    padding: 0 20px;
    height: 44px;
    transition: background 0.15s, transform 0.1s;
    white-space: nowrap;
  }
  button:hover { background: #cc0000; }
  button:active { transform: scale(0.97); }
  button:disabled { background: #333; color: #666; cursor: not-allowed; transform: none; }

  .card {
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 12px;
    overflow: hidden;
    display: none;
  }
  .thumb-wrap {
    width: 100%;
    aspect-ratio: 16/9;
    background: #111;
    position: relative;
    overflow: hidden;
  }
  .thumb-wrap img {
    width: 100%; height: 100%;
    object-fit: cover;
  }
  .duration-badge {
    position: absolute;
    bottom: 8px; right: 8px;
    background: rgba(0,0,0,0.85);
    color: #fff;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 7px;
    border-radius: 4px;
  }
  .video-info { padding: 16px 20px; }
  .video-title { font-size: 16px; font-weight: 500; margin-bottom: 6px; line-height: 1.4; }
  .video-meta { font-size: 13px; color: #888; margin-bottom: 20px; }

  .section-label {
    font-size: 11px;
    color: #666;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 10px;
  }
  .format-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
    gap: 8px;
    margin-bottom: 16px;
  }
  .fmt-btn {
    background: #111;
    border: 1px solid #333;
    border-radius: 8px;
    color: #fff;
    cursor: pointer;
    padding: 10px 8px;
    text-align: center;
    font-size: 13px;
    height: auto;
    transition: border-color 0.15s, background 0.15s;
  }
  .fmt-btn:hover { background: #1f1f1f; border-color: #555; }
  .fmt-btn.selected { border: 2px solid #ff0000; background: #1f1f1f; }
  .fmt-btn .q { font-weight: 600; font-size: 15px; display: block; margin-bottom: 3px; }
  .fmt-btn .s { font-size: 11px; color: #666; display: block; }

  .dl-row {
    border-top: 1px solid #2a2a2a;
    padding: 14px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .dl-info { font-size: 13px; color: #888; }
  .dl-info strong { color: #fff; }

  .progress-wrap { display: none; padding: 0 20px 16px; }
  .progress-bg {
    background: #111;
    border-radius: 3px;
    height: 5px;
    overflow: hidden;
    margin-bottom: 6px;
  }
  .progress-fill {
    background: #ff0000;
    height: 100%;
    width: 0%;
    transition: width 0.4s;
    border-radius: 3px;
  }
  .progress-text { font-size: 12px; color: #777; }

  .error {
    background: #2a0a0a;
    border: 1px solid #5a1a1a;
    border-radius: 8px;
    color: #ff6b6b;
    font-size: 13px;
    padding: 10px 14px;
    margin-bottom: 16px;
    display: none;
  }
  .spinner {
    display: inline-block;
    width: 14px; height: 14px;
    border: 2px solid #555;
    border-top-color: #ff0000;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    vertical-align: middle;
    margin-right: 6px;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>
<div class="container">
  <div class="logo">
    <div class="logo-icon">
      <svg viewBox="0 0 22 16" fill="none">
        <path d="M9 11.5L15 8L9 4.5V11.5Z" fill="white"/>
      </svg>
    </div>
    <h1><span>SS</span>YouTube İndirici</h1>
  </div>

  <div class="input-row">
    <input type="text" id="url" placeholder="YouTube video linkini yapıştır..." />
    <button id="analyze-btn" onclick="analyze()">Analiz Et</button>
  </div>

  <div class="error" id="error"></div>

  <div class="card" id="card">
    <div class="thumb-wrap">
      <img id="thumb" src="" alt=""/>
      <div class="duration-badge" id="duration"></div>
    </div>
    <div class="video-info">
      <div class="video-title" id="vtitle"></div>
      <div class="video-meta" id="vmeta"></div>

      <div class="section-label">Video Kalitesi</div>
      <div class="format-grid" id="vfmts"></div>

      <div class="section-label">Sadece Ses</div>
      <div class="format-grid" id="afmts"></div>
    </div>
    <div class="progress-wrap" id="prog-wrap">
      <div class="progress-bg"><div class="progress-fill" id="prog-fill"></div></div>
      <div class="progress-text" id="prog-text">Hazırlanıyor...</div>
    </div>
    <div class="dl-row">
      <div class="dl-info" id="dl-info">Bir format seçin</div>
      <button id="dl-btn" disabled onclick="download()">⬇ İndir</button>
    </div>
  </div>
</div>

<script>
let selected = null;
let videoData = null;

function showError(msg) {
  const el = document.getElementById('error');
  el.textContent = msg;
  el.style.display = 'block';
  document.getElementById('card').style.display = 'none';
}

function clearError() {
  document.getElementById('error').style.display = 'none';
}

function formatSeconds(s) {
  if (!s) return '';
  const m = Math.floor(s / 60), sec = s % 60;
  return m + ':' + String(sec).padStart(2, '0');
}

function formatViews(n) {
  if (!n) return '';
  if (n >= 1e6) return (n / 1e6).toFixed(1) + 'M görüntülenme';
  if (n >= 1e3) return (n / 1e3).toFixed(0) + 'K görüntülenme';
  return n + ' görüntülenme';
}

async function analyze() {
  clearError();
  const url = document.getElementById('url').value.trim();
  if (!url) { showError('Lütfen bir YouTube linki girin.'); return; }

  const btn = document.getElementById('analyze-btn');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Analiz ediliyor...';

  try {
    const res = await fetch('/info', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });
    const data = await res.json();
    if (!res.ok) { showError(data.error || 'Bir hata oluştu.'); return; }
    videoData = data;
    renderCard(data);
  } catch(e) {
    showError('Sunucuya bağlanılamadı.');
  } finally {
    btn.disabled = false;
    btn.innerHTML = 'Analiz Et';
  }
}

function renderCard(data) {
  document.getElementById('card').style.display = 'block';
  document.getElementById('thumb').src = data.thumbnail || '';
  document.getElementById('vtitle').textContent = data.title;
  document.getElementById('vmeta').textContent =
    [data.uploader, formatViews(data.view_count)].filter(Boolean).join(' · ');
  document.getElementById('duration').textContent = formatSeconds(data.duration);

  renderFormats('vfmts', data.video_formats, 'v');
  renderFormats('afmts', data.audio_formats, 'a');
  selected = null;
  document.getElementById('dl-btn').disabled = true;
  document.getElementById('dl-info').textContent = 'Bir format seçin';
  document.getElementById('prog-wrap').style.display = 'none';
}

function renderFormats(containerId, formats, prefix) {
  const c = document.getElementById(containerId);
  c.innerHTML = '';
  formats.forEach((f, i) => {
    const btn = document.createElement('button');
    btn.className = 'fmt-btn';
    btn.dataset.key = prefix + i;
    btn.innerHTML = `<span class="q">${f.label}</span><span class="s">${f.ext.toUpperCase()} · ${f.filesize}</span>`;
    btn.onclick = () => selectFmt(btn, f);
    c.appendChild(btn);
  });
}

function selectFmt(btn, fmt) {
  document.querySelectorAll('.fmt-btn').forEach(b => b.classList.remove('selected'));
  btn.classList.add('selected');
  selected = fmt;
  document.getElementById('dl-info').innerHTML = `<strong>${fmt.label} ${fmt.ext.toUpperCase()}</strong> seçildi`;
  document.getElementById('dl-btn').disabled = false;
  document.getElementById('prog-wrap').style.display = 'none';
}

async function download() {
  if (!selected || !videoData) return;

  const dlBtn = document.getElementById('dl-btn');
  dlBtn.disabled = true;
  dlBtn.textContent = 'Hazırlanıyor...';

  const progWrap = document.getElementById('prog-wrap');
  const progFill = document.getElementById('prog-fill');
  const progText = document.getElementById('prog-text');
  progWrap.style.display = 'block';
  progFill.style.width = '0%';
  progText.textContent = 'İndirme başlatılıyor...';

  try {
    const res = await fetch('/download', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: videoData.url, format_id: selected.format_id })
    });
    const data = await res.json();
    if (!res.ok) { progText.textContent = 'Hata: ' + (data.error || 'bilinmiyor'); dlBtn.disabled = false; dlBtn.textContent = '⬇ İndir'; return; }

    const jobId = data.job_id;
    pollProgress(jobId);
  } catch(e) {
    progText.textContent = 'Sunucu hatası.';
    dlBtn.disabled = false;
    dlBtn.textContent = '⬇ İndir';
  }
}

function pollProgress(jobId) {
  const progFill = document.getElementById('prog-fill');
  const progText = document.getElementById('prog-text');
  const dlBtn = document.getElementById('dl-btn');

  const interval = setInterval(async () => {
    try {
      const res = await fetch('/progress/' + jobId);
      const data = await res.json();

      if (data.status === 'downloading') {
        const pct = Math.round(data.percent || 0);
        progFill.style.width = pct + '%';
        const speed = data.speed ? ' · ' + data.speed : '';
        const eta = data.eta ? ' · ETA: ' + data.eta + 's' : '';
        progText.textContent = `İndiriliyor ${pct}%${speed}${eta}`;
      } else if (data.status === 'done') {
        clearInterval(interval);
        progFill.style.width = '100%';
        progText.textContent = 'Tamamlandı! Dosya indiriliyor...';
        window.location.href = '/file/' + jobId;
        dlBtn.disabled = false;
        dlBtn.textContent = '⬇ İndir';
      } else if (data.status === 'error') {
        clearInterval(interval);
        progText.textContent = 'Hata: ' + (data.error || 'bilinmiyor');
        dlBtn.disabled = false;
        dlBtn.textContent = '⬇ İndir';
      }
    } catch(e) {
      clearInterval(interval);
      progText.textContent = 'Bağlantı kesildi.';
    }
  }, 800);
}
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/info", methods=["POST"])
def get_info():
    data = request.json
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"error": "URL gerekli"}), 400

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    def fmt_size(bytes_val):
        if not bytes_val:
            return "~?"
        mb = bytes_val / 1024 / 1024
        return f"~{mb:.0f} MB"

    video_formats = []
    audio_formats = []
    seen_res = set()

    for f in (info.get("formats") or []):
        vcodec = f.get("vcodec", "none")
        acodec = f.get("acodec", "none")
        ext = f.get("ext", "")
        fid = f.get("format_id", "")

        if vcodec and vcodec != "none" and ext in ("mp4", "webm"):
            height = f.get("height")
            if not height:
                continue
            label = f"{height}p"
            if label in seen_res:
                continue
            seen_res.add(label)
            video_formats.append({
                "format_id": fid,
                "label": label,
                "ext": ext,
                "filesize": fmt_size(f.get("filesize") or f.get("filesize_approx")),
            })

        elif (not vcodec or vcodec == "none") and acodec and acodec != "none":
            if ext in ("m4a", "mp3", "webm", "opus"):
                abr = f.get("abr")
                label = f"{int(abr)}kbps" if abr else ext.upper()
                audio_formats.append({
                    "format_id": fid,
                    "label": label,
                    "ext": ext,
                    "filesize": fmt_size(f.get("filesize") or f.get("filesize_approx")),
                })

    def res_num(f):
        try: return int(f["label"].replace("p",""))
        except: return 0
    video_formats.sort(key=res_num, reverse=True)

    seen_a = set()
    dedup_audio = []
    for f in audio_formats:
        if f["label"] not in seen_a:
            seen_a.add(f["label"])
            dedup_audio.append(f)
    audio_formats = dedup_audio[:4]

    return jsonify({
        "url": url,
        "title": info.get("title", "Bilinmiyor"),
        "uploader": info.get("uploader", ""),
        "duration": info.get("duration"),
        "view_count": info.get("view_count"),
        "thumbnail": info.get("thumbnail", ""),
        "video_formats": video_formats[:6],
        "audio_formats": audio_formats,
    })


@app.route("/download", methods=["POST"])
def start_download():
    data = request.json
    url = data.get("url", "").strip()
    format_id = data.get("format_id", "best")
    if not url:
        return jsonify({"error": "URL gerekli"}), 400

    job_id = str(uuid.uuid4())[:8]
    progress_store[job_id] = {"status": "starting", "percent": 0}

    def run():
        output_path = os.path.join(DOWNLOAD_DIR, job_id + ".%(ext)s")

        def progress_hook(d):
            if d["status"] == "downloading":
                pct = d.get("_percent_str", "0%").strip().replace("%","")
                try: pct = float(pct)
                except: pct = 0
                speed = d.get("_speed_str", "").strip()
                eta = d.get("eta")
                progress_store[job_id].update({
                    "status": "downloading",
                    "percent": pct,
                    "speed": speed,
                    "eta": eta,
                })
            elif d["status"] == "finished":
                progress_store[job_id].update({
                    "status": "processing",
                    "percent": 99,
                    "filepath": d.get("filename", ""),
                })

        ydl_opts = {
            "format": format_id + "+bestaudio/best" if "p" not in format_id else format_id,
            "outtmpl": output_path,
            "progress_hooks": [progress_hook],
            "quiet": True,
            "no_warnings": True,
            "merge_output_format": "mp4",
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                base = os.path.join(DOWNLOAD_DIR, job_id)
                actual = None
                for ext in ["mp4","webm","m4a","mp3","opus"]:
                    candidate = base + "." + ext
                    if os.path.exists(candidate):
                        actual = candidate
                        break
                if not actual:
                    actual = filename
                progress_store[job_id].update({
                    "status": "done",
                    "percent": 100,
                    "filepath": actual,
                })
        except Exception as e:
            progress_store[job_id].update({"status": "error", "error": str(e)})

    threading.Thread(target=run, daemon=True).start()
    return jsonify({"job_id": job_id})


@app.route("/progress/<job_id>")
def get_progress(job_id):
    info = progress_store.get(job_id, {"status": "not_found"})
    return jsonify(info)


@app.route("/file/<job_id>")
def serve_file(job_id):
    info = progress_store.get(job_id)
    if not info or info.get("status") != "done":
        return "Dosya henüz hazır değil", 404
    filepath = info.get("filepath")
    if not filepath or not os.path.exists(filepath):
        return "Dosya bulunamadı", 404
    return send_file(filepath, as_attachment=True)


if __name__ == "__main__":
    print("=" * 50)
    print("  YT İndirici çalışıyor → http://localhost:5000")
    print("=" * 50)
    app.run(debug=False, port=5000)