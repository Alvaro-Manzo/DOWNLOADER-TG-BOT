import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
import yt_dlp
import os
import time
import json
import traceback
import signal
import sys

# ---------------- CONFIG ----------------
BOT_TOKEN = "TU_TOKEN_AQUI"   # ⚠️ pon tu token aquí
PREMIUM_PASSWORD = "YOUR_PASSWORD"
CREDITOS = "👨🏻‍💻 By: @YOUR_USERNAME"
HISTORIAL_PATH = "historial.json"
LIMITES = {"videos": 3, "imagenes": 5}
PREMIUM_DB = "premium_users.json"
USAGE_DB = "usage.json"

bot = telebot.TeleBot(BOT_TOKEN)
user_last_action = {}

# ---------------- MENÚ ----------------
def main_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🎬 YouTube", callback_data="youtube"),
        InlineKeyboardButton("🎵 TikTok", callback_data="tiktok"),
        InlineKeyboardButton("🎥 Instagram Reel", callback_data="insta"),
        InlineKeyboardButton("📺 Facebook Reel", callback_data="face"),
        InlineKeyboardButton("📥 Lote", callback_data="lote"),
        InlineKeyboardButton("🖼️ Imagen Instagram", callback_data="imagen"),
        InlineKeyboardButton("🕓 Historial", callback_data="historial"),
        InlineKeyboardButton("💎 Premium", callback_data="premium"),
        InlineKeyboardButton("💲 Precios", callback_data="precios"),
        InlineKeyboardButton("👨🏻‍💻 Desarrollador", url="https://t.me/alvarito_y"),
        InlineKeyboardButton("ℹ️ Ayuda", callback_data="ayuda"),
    )
    return markup

def volver_menu():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Volver", callback_data="volver"))
    return markup

def send_action(chat_id, text, reply_markup=None, parse_mode=None):
    if chat_id in user_last_action:
        try:
            bot.delete_message(chat_id, user_last_action[chat_id])
        except:
            pass
    msg = bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)
    user_last_action[chat_id] = msg.message_id
    return msg

def clean_action_message(chat_id):
    if chat_id in user_last_action:
        try:
            bot.delete_message(chat_id, user_last_action[chat_id])
        except:
            pass
        user_last_action.pop(chat_id, None)

# ---------------- PREMIUM ----------------
def load_premium():
    if os.path.exists(PREMIUM_DB):
        with open(PREMIUM_DB, "r") as f:
            db = json.load(f)
            return {str(u["id"]): u for u in db}
    return {}

def save_premium(db):
    with open(PREMIUM_DB, "w") as f:
        json.dump(list(db.values()), f, indent=2)

premium_users = load_premium()

def add_premium(user_id, username):
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    premium_users[str(user_id)] = {"id": user_id, "username": username or "", "fecha": now}
    save_premium(premium_users)

def tiene_premium(user_id):
    return str(user_id) in premium_users

# ---------------- HISTORIAL ----------------
def guardar_historial(user_id, tipo, url):
    data = []
    if os.path.exists(HISTORIAL_PATH):
        with open(HISTORIAL_PATH, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except:
                data = []
    data.append({
        "fecha": time.strftime('%Y-%m-%d %H:%M:%S'),
        "user": user_id,
        "tipo": tipo,
        "url": url
    })
    with open(HISTORIAL_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def historial_usuario(user_id):
    if not os.path.exists(HISTORIAL_PATH):
        return []
    with open(HISTORIAL_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return [h for h in data if h["user"] == user_id]

# ---------------- USO (LIMITES) ----------------
def load_usage():
    if os.path.exists(USAGE_DB):
        with open(USAGE_DB, "r") as f:
            return json.load(f)
    return {}

def save_usage(db):
    with open(USAGE_DB, "w") as f:
        json.dump(db, f, indent=2)

usage_db = load_usage()

def check_and_update_usage(message, tipo):
    user_id = str(message.from_user.id)
    if tiene_premium(user_id):
        return True
    today = time.strftime("%Y-%m-%d")
    usage_db.setdefault(user_id, {})
    usage_db[user_id].setdefault(today, {"videos": 0, "imagenes": 0})

    if usage_db[user_id][today][tipo] >= LIMITES[tipo]:
        return False

    usage_db[user_id][today][tipo] += 1
    save_usage(usage_db)
    return True

def get_usage_status(user_id):
    today = time.strftime("%Y-%m-%d")
    usage_db.setdefault(str(user_id), {})
    usage_db[str(user_id)].setdefault(today, {"videos": 0, "imagenes": 0})
    usados = usage_db[str(user_id)][today]
    return {
        "videos_restantes": LIMITES["videos"] - usados["videos"],
        "imagenes_restantes": LIMITES["imagenes"] - usados["imagenes"]
    }

# ---------------- DESCARGA ----------------
def descargar_video(url, salida, chat_id=None, status_msg=None, tipo="Video"):
    for intento in range(1, 4):
        try:
            if status_msg:
                bot.edit_message_text(f"📥 Intento {intento}/3: Descargando {tipo}...", chat_id, status_msg.message_id)

            ydl_opts = {
                "outtmpl": f"{salida}.%(ext)s",
                "format": "bestvideo+bestaudio/best",
                "merge_output_format": "mp4",
                "socket_timeout": 30,
                "retries": 5,
                "quiet": True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            for f in os.listdir("."):
                if f.startswith(salida) and f.endswith(".mp4"):
                    return f
            raise Exception("Archivo no encontrado")

        except Exception as e:
            if intento == 3:
                raise e
            else:
                if status_msg:
                    bot.edit_message_text(f"⚠️ Falló intento {intento}, reintentando...", chat_id, status_msg.message_id)
                time.sleep(2)
    return None

# ---------------- HANDLERS ----------------
@bot.message_handler(commands=["start", "help"])
def start(message):
    clean_action_message(message.chat.id)
    bot.send_message(message.chat.id, f"Hola! elige qué quieres descargar.\n\n{CREDITOS}", reply_markup=main_menu())

@bot.message_handler(commands=["status"])
def status_cmd(message):
    if tiene_premium(message.from_user.id):
        bot.send_message(message.chat.id, "💎 Eres usuario Premium, descargas ilimitadas ✅")
    else:
        estado = get_usage_status(message.from_user.id)
        texto = (
            f"📊 Tu estado de hoy:\n"
            f"- Videos restantes: {estado['videos_restantes']} / {LIMITES['videos']}\n"
            f"- Imágenes restantes: {estado['imagenes_restantes']} / {LIMITES['imagenes']}\n"
        )
        bot.send_message(message.chat.id, texto)

@bot.callback_query_handler(func=lambda call: call.data == "volver")
def volver_cb(call):
    clean_action_message(call.message.chat.id)
    bot.send_message(call.message.chat.id, "Menú principal", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data == "ayuda")
def ayuda_cb(call):
    texto = "ℹ️ Usa los botones según la plataforma.\n\n" + CREDITOS
    send_action(call.message.chat.id, texto, reply_markup=volver_menu())

@bot.callback_query_handler(func=lambda call: call.data == "precios")
def precios_cb(call):
    texto = (
        "💎 <b>Opciones Premium:</b>\n"
        "- 1 día: $20 MXN\n"
        "- 1 semana: $100 MXN\n"
        "- Ilimitado: $400 MXN\n\n"
        "💬 Info: @alvarito_y"
    )
    send_action(call.message.chat.id, texto, reply_markup=volver_menu(), parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "historial")
def historial_cb(call):
    historico = historial_usuario(call.from_user.id)
    if not historico:
        send_action(call.message.chat.id, "🕓 Sin historial.", reply_markup=volver_menu())
    else:
        msj = "\n".join([f"• {h['tipo']}: {h['url']}" for h in historico[-10:]])
        send_action(call.message.chat.id, f"🕓 Últimas descargas:\n{msj}", reply_markup=volver_menu())

@bot.callback_query_handler(func=lambda call: call.data == "premium")
def premium_cb(call):
    msg = send_action(call.message.chat.id, "🔑 Escribe la contraseña Premium:", reply_markup=volver_menu())
    bot.register_next_step_handler(msg, verificar_premium)

def verificar_premium(message):
    if message.text.strip() == PREMIUM_PASSWORD:
        add_premium(message.from_user.id, message.from_user.username)
        datos = premium_users[str(message.from_user.id)]
        send_action(message.chat.id, f"✅ Premium activado!\n(ID: {datos['id']})", reply_markup=volver_menu())
    else:
        send_action(message.chat.id, "❌ Contraseña incorrecta.", reply_markup=volver_menu())

# ---------------- PLATAFORMAS ----------------
@bot.callback_query_handler(func=lambda c: c.data in ["youtube", "tiktok", "insta", "face"])
def ask_url(call):
    platform = call.data
    textos = {
        "youtube": "🎬 Pega la URL de YouTube:",
        "tiktok": "🎵 Pega la URL de TikTok:",
        "insta": "📎 Pega la URL del Reel de Instagram:",
        "face": "📎 Pega la URL del Reel de Facebook:",
    }
    msg = send_action(call.message.chat.id, textos[platform], reply_markup=volver_menu())
    handlers = {"youtube": youtube_url_step, "tiktok": tiktok_url_step, "insta": insta_url_step, "face": face_url_step}
    bot.register_next_step_handler(msg, handlers[platform])

def youtube_url_step(message): procesar_video(message, "YouTube", "yt_video")
def tiktok_url_step(message): procesar_video(message, "TikTok", "tiktok_video")
def insta_url_step(message): procesar_video(message, "Instagram", "insta_reel")
def face_url_step(message): procesar_video(message, "Facebook", "fb_reel")

def procesar_video(message, tipo, prefix):
    clean_action_message(message.chat.id)
    url = message.text.strip()
    if not url.startswith("http"):
        send_action(message.chat.id, "❗ URL inválida.", reply_markup=volver_menu())
        return
    if not check_and_update_usage(message, "videos"):
        send_action(message.chat.id, "🚫 Límite diario alcanzado.", reply_markup=volver_menu())
        return

    status_msg = send_action(message.chat.id, f"⏳ Preparando descarga de {tipo}...", reply_markup=volver_menu())
    try:
        filename = descargar_video(url, prefix, chat_id=message.chat.id, status_msg=status_msg, tipo=tipo)
        if filename and os.path.getsize(filename) < 48 * 1024 * 1024:
            bot.edit_message_text("📤 Enviando archivo al chat...", message.chat.id, status_msg.message_id)
            with open(filename, "rb") as v:
                guardar_historial(message.from_user.id, tipo, url)
                bot.delete_message(message.chat.id, status_msg.message_id)
                bot.send_video(message.chat.id, v, caption=f"{tipo} listo ✅\n{CREDITOS}")
            os.remove(filename)
        else:
            bot.edit_message_text("❗ Error o archivo muy grande.", message.chat.id, status_msg.message_id)
            if filename:
                os.remove(filename)
    except Exception as e:
        print(traceback.format_exc())
        send_action(message.chat.id, f"❌ Error en {tipo}: {e}", reply_markup=volver_menu())

# ---------------- LOTE ----------------
@bot.callback_query_handler(func=lambda call: call.data == "lote")
def ask_lote(call):
    msg = send_action(call.message.chat.id, "📥 Pega muchas URLs (una por línea):", reply_markup=volver_menu())
    bot.register_next_step_handler(msg, lote_urls_step)

def lote_urls_step(message):
    clean_action_message(message.chat.id)
    urls = [x.strip() for x in message.text.splitlines() if x.strip()]
    for url in urls:
        fake_msg = Message(
            message_id=message.message_id,
            from_user=message.from_user,
            chat=message.chat,
            date=message.date,
            content_type="text",
            options={},
            json_string={},
        )
        fake_msg.text = url
        if "youtube.com" in url or "youtu.be" in url:
            youtube_url_step(fake_msg)
        elif "tiktok.com" in url:
            tiktok_url_step(fake_msg)
        elif "instagram.com" in url and "/reel" in url:
            insta_url_step(fake_msg)
        elif "facebook.com" in url and "/reel" in url:
            face_url_step(fake_msg)
        else:
            send_action(message.chat.id, f"❓ URL no reconocida: {url}", reply_markup=volver_menu())

# ---------------- FALLBACK ----------------
@bot.message_handler(func=lambda m: True)
def fallback(message):
    send_action(message.chat.id, "Elige con los botones 👇", reply_markup=volver_menu())

# ---------------- STOP (CTRL+C) ----------------
def signal_handler(sig, frame):
    print("\n⏹️ Bot detenido manualmente con CTRL+C")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

# ---------------- RUN ----------------
if __name__ == "__main__":
    print("🤖 Bot iniciado. Presiona CTRL + C para detenerlo.")
    bot.polling(non_stop=True, timeout=90, long_polling_timeout=60)
