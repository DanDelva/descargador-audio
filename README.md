# Descargador de audio

Abres un ícono en tu iPhone, pegas el link de un video y baja el audio (MP3, M4A, WAV o FLAC).

## Instalación (una sola vez)
1. Laptop: instala [Python](https://www.python.org/downloads/) (marca Add to PATH) y [Tailscale](https://tailscale.com/download).
2. iPhone: instala Tailscale con la misma cuenta y déjalo prendido.
3. Laptop: baja este repo (Code > Download ZIP), descomprímelo en una carpeta que no vayas a mover y da doble clic a `INSTALAR.bat`. Si Windows pregunta por el firewall, permite redes privadas.
4. iPhone: escanea el QR con la cámara. En Safari: Compartir > Agregar a inicio.

Deja abierta la ventana del instalador esta primera vez. Desde el siguiente reinicio corre sola y oculta.

## Uso
Toca el ícono, pega el link, descarga.

## Notas
- La laptop debe estar prendida, sin suspenderse.
- El link lleva tu clave: no lo compartas. Para cambiarla borra `.descargador_audio_clave` de tu carpeta de usuario.
- Para quitar el arranque automático: Win+R, `shell:startup`, borra `descargador-audio.vbs`.
