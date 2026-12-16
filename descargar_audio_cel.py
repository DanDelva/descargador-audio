"""Descargador de audio por link, versión para el teléfono (mismo WiFi o Tailscale).
Requisitos: pip install -U "yt-dlp[default]" imageio-ffmpeg flask qrcode
Uso: python descargar_audio_cel.py  -> escanea el QR con tu cel
"""
import secrets
import shutil
import socket
import os
import subprocess
import sys
import tempfile
import threading
import uuid
import webbrowser
from pathlib import Path

import imageio_ffmpeg
import qrcode
import yt_dlp
from flask import Flask, abort, jsonify, request, send_file


def ip_local():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as c:
        try:
            c.connect(("10.255.255.255", 1))  # no envía nada, solo elige la interfaz
            return c.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def ip_tailscale():
    rutas = ["tailscale", r"C:\Program Files\Tailscale\tailscale.exe",
             "/Applications/Tailscale.app/Contents/MacOS/Tailscale"]
    for exe in rutas:
        try:
            out = subprocess.run([exe, "ip", "-4"], capture_output=True, text=True, timeout=5)
        except (OSError, subprocess.SubprocessError):
            continue
        ip = out.stdout.strip().split("\n")[0]
        if out.returncode == 0 and ip.startswith("100."):
            return ip
    return None


IP = ip_tailscale() or ip_local()


def leer_clave():
    ruta = Path.home() / ".descargador_audio_clave"
    if ruta.exists() and ruta.read_text().strip():
        return ruta.read_text().strip()
    clave = secrets.token_urlsafe(16)
    ruta.write_text(clave)
    return clave


CLAVE = leer_clave()

app = Flask(__name__)


@app.before_request
def verificar():
    k = request.args.get("k", "")
    if request.path == "/" and secrets.compare_digest(k.encode(), CLAVE.encode()):
        r = app.make_response(PAGINA)  # sin redirigir: el ícono del iPhone guarda la clave
        r.set_cookie("clave", CLAVE, httponly=True, samesite="Strict")
        return r
    if not secrets.compare_digest(request.cookies.get("clave", "").encode(), CLAVE.encode()):
        return "Entra con el QR o el link que sale en la terminal.", 403

trabajos = {}
FORMATOS = {"mp3", "m4a", "wav", "flac"}


def trabajar(t, url, formato):
    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            pct = min(d.get("downloaded_bytes", 0) * 100 / total, 100) if total else 0
            t.update(pct=pct, msg=f"Descargando... {pct:.0f}%")
        elif d["status"] == "finished":
            t.update(pct=100, msg=f"Convirtiendo a {formato.upper()}...")

    opciones = {
        "format": "bestaudio/best",
        "outtmpl": str(Path(t["dir"]) / "%(title).150B.%(ext)s"),
        "noplaylist": True,
        "windowsfilenames": True,
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        "progress_hooks": [hook],
        "postprocessors": [{"key": "FFmpegExtractAudio",
                            "preferredcodec": formato, "preferredquality": "192"}],
    }
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            ydl.download([url])
        archivo = next(Path(t["dir"]).glob(f"*.{formato}"))
        t.update(archivo=str(archivo), estado="listo", msg=f"Listo: {archivo.name}")
    except StopIteration:
        t.update(estado="error", msg="No se generó ningún audio con ese link")
    except Exception as e:
        t.update(estado="error", msg=f"Error: {e}")


@app.post("/api/descargar")
def iniciar():
    datos = request.get_json()  # exige JSON: otras páginas no pueden llamarlo
    url, formato = str(datos.get("url", "")).strip(), datos.get("formato")
    if not url.startswith(("http://", "https://")) or formato not in FORMATOS:
        return jsonify(error="Pega un link válido (http:// o https://)"), 400
    i = uuid.uuid4().hex
    t = trabajos[i] = {"estado": "activo", "pct": 0, "msg": "Buscando el video...",
                       "dir": tempfile.mkdtemp(prefix="audio_")}
    threading.Thread(target=trabajar, args=(t, url, formato), daemon=True).start()
    return jsonify(id=i)


@app.get("/api/estado/<i>")
def estado(i):
    t = trabajos.get(i) or abort(404)
    return jsonify(estado=t["estado"], pct=t["pct"], msg=t["msg"])


@app.get("/api/archivo/<i>")
def archivo(i):
    t = trabajos.get(i)
    if not t or t["estado"] != "listo":
        abort(404)
    r = send_file(t["archivo"], as_attachment=True)

    def limpiar():
        trabajos.pop(i, None)
        shutil.rmtree(t["dir"], ignore_errors=True)

    threading.Timer(120, limpiar).start()
    return r


@app.get("/")
def inicio():
    return PAGINA


PAGINA = r"""<!DOCTYPE html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Descargar audio</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:16px;background:#0e0f13;color:#f2f2f2;font:16px system-ui}
main{width:100%;max-width:480px;background:#1a1c23;border:1px solid #2c2f3a;border-radius:18px;padding:28px}
h1{margin:0 0 4px;font-size:24px} p.s{margin:0 0 22px;color:#9aa0ad}
label{display:block;font-size:13px;color:#9aa0ad;margin:16px 0 6px}
input,select,button{width:100%;padding:12px;border-radius:10px;border:1px solid #2c2f3a;background:#111319;color:inherit;font:inherit}
button{margin-top:22px;background:#7c5cff;border:0;font-weight:600;cursor:pointer}
button:disabled{opacity:.5;cursor:wait}
.b{height:6px;background:#111319;border-radius:9px;margin-top:18px;overflow:hidden}
.b i{display:block;height:100%;width:0;background:#7c5cff;transition:width .3s}
#m{margin-top:10px;font-size:14px;color:#9aa0ad;overflow-wrap:anywhere}
</style>
<main>
<h1>Descargar audio</h1><p class="s">Pega el link de un video y bájalo en audio.</p>
<form id="f">
<label for="u">Link del video</label>
<input id="u" type="url" placeholder="https://..." required>
<label for="t">Formato</label>
<select id="t"><option value="mp3">MP3</option><option value="m4a">M4A</option><option value="wav">WAV</option><option value="flac">FLAC</option></select>
<button id="go">Descargar audio</button>
</form>
<div class="b"><i id="p"></i></div><div id="m" role="status"></div>
</main>
<script>
const $=id=>document.getElementById(id);
$("f").onsubmit=async e=>{
  e.preventDefault(); $("go").disabled=true; $("p").style.width=0; $("m").textContent="Buscando el video...";
  try{
    let r=await fetch("/api/descargar",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({url:$("u").value,formato:$("t").value})});
    let d=await r.json(); if(!r.ok) throw Error(d.error);
    const id=d.id;
    for(;;){
      await new Promise(s=>setTimeout(s,700));
      r=await fetch("/api/estado/"+id); if(!r.ok) throw Error("Se perdió la descarga");
      d=await r.json(); $("m").textContent=d.msg; $("p").style.width=d.pct+"%";
      if(d.estado=="error") break;
      if(d.estado=="listo"){const a=document.createElement("a");a.href="/api/archivo/"+id;a.download="";a.click();break}
    }
  }catch(x){$("m").textContent=x.message}
  $("go").disabled=false;
};
</script></html>"""

def instalar_inicio():
    inicio = Path(os.environ["APPDATA"]) / r"Microsoft\Windows\Start Menu\Programs\Startup"
    cmd = f'"{sys.executable}" "{Path(__file__).resolve()}"'.replace('"', '""')
    (inicio / "descargador-audio.vbs").write_text(
        f'CreateObject("WScript.Shell").Run "{cmd}", 0, False\n', encoding="utf-16")
    print("Listo: va a arrancar sola cada vez que prendas la laptop.")


if __name__ == "__main__":
    if "--instalar" in sys.argv:
        instalar_inicio()
    link = f"http://{IP}:5000/?k={CLAVE}"
    qr = qrcode.QRCode(border=2)
    qr.add_data(link)
    try:
        qr.print_ascii(invert=True)
    except UnicodeError:
        pass
    print(f"\nEn tu cel (mismo WiFi, o con Tailscale prendido) escanea el QR o abre:\n  {link}\n")
    app.run(host="0.0.0.0", port=5000)
