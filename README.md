🎬 MultiDownloader Bot (Telegram)

Un bot de Telegram para descargar contenido de diferentes plataformas (YouTube, TikTok, Instagram Reels, Facebook Reels) y gestionarlo con historial, límites diarios y usuarios Premium.

Soporta:
✅ Descargas de videos en MP4
✅ Historial por usuario
✅ Modo Premium ilimitado (con clave)
✅ Descarga en lote (varias URLs a la vez)
✅ Mensajes de estado en tiempo real (descargando, enviando, reintentando...)
✅ Base de datos JSON para usuarios Premium
✅ Límites diarios configurables
✅ Se puede detener con CTRL + C

⚡ Instalación

Clona este repositorio o descarga el código:

git clone [https://github.com/Alvaro-Manzo/multidownloader-bot.git](https://github.com/Alvaro-Manzo/DOWNLOADER-TG-BOT.git)
cd multidownloader-bot


Crea un entorno virtual (opcional, recomendado):

python -m venv venv
source venv/bin/activate   # Linux / Mac
venv\Scripts\activate      # Windows


Instala dependencias:

pip install -r requirements.txt


Crea un bot en Telegram con @BotFather, copia tu token y pégalo en el archivo:

BOT_TOKEN = "TU_TOKEN_AQUI"

📂 Archivos importantes

bot.py → Código principal del bot.

premium_users.json → Base de datos de usuarios premium.

historial.txt → Historial de descargas de todos los usuarios.

requirements.txt → Dependencias necesarias.

▶️ Uso

Ejecuta el bot:

python bot.py


El bot mostrará:

🤖 Bot iniciado. Presiona CTRL + C para detenerlo.


Para detenerlo de forma segura:

CTRL + C

🔑 Funcionalidades

/start → Muestra el menú principal.

Menú principal:

🎬 YouTube

🎵 TikTok

🎥 Instagram Reel

📺 Facebook Reel

📥 Lote (descarga varias URLs a la vez)

🖼️ Imagen Instagram (pendiente de implementar)

🕓 Historial (últimas descargas del usuario)

💎 Premium (activar con clave)

💲 Precios (información de planes)

👨🏻‍💻 Contacto del desarrollador

ℹ️ Ayuda

⚡ Límite de descargas

Usuarios gratuitos → 3 videos y 5 imágenes por día.

Usuarios Premium → Sin límites.

🛠 Premium

Se activa con la contraseña configurada en el código:

PREMIUM_PASSWORD = "falcon40$$"


Los usuarios se guardan en premium_users.json con fecha de activación.

📥 Descargas en lote

Permite enviar varias URLs (una por línea) y el bot las procesará automáticamente.

📦 Requisitos

requirements.txt:

pyTelegramBotAPI
yt-dlp


Instálalos con:

pip install -r requirements.txt

⚖️ Licencia

Uso personal y educativo.

👨🏻‍💻 Desarrollado por Alvaro Manzo
