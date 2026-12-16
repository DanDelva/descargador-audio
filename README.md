# Descargador de audio

Descarga el audio (MP3, M4A, WAV o FLAC) de un video por link. Corre en tu laptop y lo usas desde el iPhone.

## Laptop (una vez)
1. Instala Python y [Tailscale](https://tailscale.com/download).
2. Code > Download ZIP y descomprímelo.
3. En esa carpeta: `pip install -U -r requirements.txt`

## iPhone (una vez)
Instala Tailscale desde la App Store e inicia sesión con la misma cuenta que en la laptop.

## Uso
1. En la laptop: `python descargar_audio_cel.py` (déjalo abierto).
2. En el iPhone, con Tailscale prendido, escanea el QR.
3. Pega el link y descarga. Queda en Archivos > Descargas.

Sin Tailscale funciona igual si el iPhone y la laptop están en el mismo WiFi.
La clave del link cambia cada vez que abres el programa.
No funciona con contenido con DRM ni videos privados.
