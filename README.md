🎬 Telegram Video & Image Downloader Bot
¡Descarga videos de YouTube, TikTok, Instagram Reels, Facebook Reels e imágenes de Instagram directamente en Telegram!
Interfaz 100% visual, rápida y a prueba de errores, con historial, modalidad premium y soporte para lote.

🚀 ¿Qué hace este bot?
Descarga y envía al instante videos de:

YouTube (max. 48MB, listo para compartir)

TikTok (sin marcas de agua)

Instagram Reels públicos

Facebook Reels públicos

Imágenes y posts públicos de Instagram

Interfaz intuitiva por botones: Elige qué descargar, ¡sin comandos difíciles!

Descargas en lote: Pega varias URLs y el bot hace la magia automáticamente.

Historial personal: Consulta tus últimas descargas.

Sistema premium: Elimina límites diarios de descargas con contraseña especial.

A prueba de fallos: El bot nunca se apaga por errores o caídas temporales.

🏗️ Instalación & Uso
1. Instala dependencias
bash
pip install pyTelegramBotAPI yt-dlp instaloader
2. Configura tu token
Agrega tu token en main.py:

python
BOT_TOKEN = 'TU_TOKEN_TELEGRAM_AQUI'
3. Ejecuta el bot
bash
python main.py
💻 Características técnicas
Código compacto y robusto, ideal para producción y enseñanza.

Tolerante a errores gracias a try/except y autoreconexión.

JSON para usuarios premium (ID, usuario y fecha).

Compatible con Mac, Linux y Windows.

Limites diarios configurables por usuario y tipo de contenido.

📦 Archivos importantes
main.py: Código fuente principal del bot.

premium_users.json: Base de datos para usuarios premium (se genera automática).

historial.txt: Historial de descargas personales.

requirements.txt: Dependencias Python (puedes generarlo así).

Ejemplo de requirements.txt
text
pyTelegramBotAPI
yt-dlp
instaloader
🛡️ Seguridad


👤 Autor
Bot creado por @alvarito_y
¡Contáctame si tienes dudas o mejoras!
