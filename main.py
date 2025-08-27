import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp
import os
import time
import json

BOT_TOKEN = 'YOUR_TOKEN_HERE'
PREMIUM_PASSWORD = "YOUR_PASSWORD_HERE"
CREDITOS = "👨🏻‍💻 By: @YOUR_USERNAME"
HISTORIAL_PATH = "historial.txt"
LIMITES = {"videos": 3, "imagenes": 5}
PREMIUM_DB = 'premium_users.json'

bot = telebot.TeleBot(BOT_TOKEN)
user_usage = {}

# --- PREMIUM DB JSON ---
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
    premium_users[str(user_id)] = {
        "id": user_id,
        "username": username or "",
        "fecha": now
    }
    save_premium(premium_users)
def tiene_premium(user_id):
    return str(user_id) in premium_users

def check_and_update_usage(message, tipo):
    user_id = message.from_user.id
    if tiene_premium(user_id):
        return True
    today = time.strftime("%Y-%m-%d")
    key = f"{user_id}:{tipo}:{today}"
    user_usage.setdefault(key, 0)
    if user_usage[key] >= LIMITES[tipo]:
        return False
    user_usage[key] += 1
    return True

def guardar_historial(user_id, tipo, url):
    with open(HISTORIAL_PATH, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},{user_id},{tipo},{url}\n")

def historial_usuario(user_id):
    if not os.path.exists(HISTORIAL_PATH):
        return []
    with open(HISTORIAL_PATH, encoding="utf-8") as f:
        return [line.strip() for line in f if f",{user_id}," in line]

def enviar_historial(user_id, chat_id):
    try:
        historico = historial_usuario(user_id)
        if not historico:
            bot.send_message(chat_id, "🕓 Sin historial aún.", reply_markup=main_menu())
        else:
            msj = "\n".join([f"• {h.split(',')[2]}: {h.split(',')[3]}" for h in historico[-10:]])
            bot.send_message(chat_id, f"🕓 Últimas descargas:\n{msj}", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(chat_id, f"⚠️ Error en historial: {e}", reply_markup=main_menu())

def main_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🎬 YouTube", callback_data="youtube"),
        InlineKeyboardButton("🎵 TikTok", callback_data="tiktok"),
        InlineKeyboardButton("🎥 Instagram Reel", callback_data="insta"),
        InlineKeyboardButton("📺 Facebook Reel", callback_data="face"),
        InlineKeyboardButton("🖼️ Imagen Instagram", callback_data="imagen"),
        InlineKeyboardButton("📥 Lote", callback_data="lote"),
        InlineKeyboardButton("🕓 Historial", callback_data="historial"),
        InlineKeyboardButton("💎 Premium", callback_data="premium"),
        InlineKeyboardButton("ℹ️ Ayuda", callback_data="ayuda"),
    )
    return markup

def volver_menu():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Volver", callback_data="volver"))
    return markup

@bot.message_handler(commands=['start', 'help'])
def start(message):
    try:
        bot.send_message(
            message.chat.id,
            f"👋 Elige qué descargar usando los botones de abajo.\n{CREDITOS}",
            reply_markup=main_menu())
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "volver")
def volver_cb(call):
    try:
        start(call.message)
    except Exception as e:
        bot.send_message(call.message.chat.id, f"Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "ayuda")
def ayuda_cb(call):
    try:
        bot.send_message(
            call.message.chat.id,
            "✅ Usa solo los botones para seleccionar plataforma.\n"
            "El bot te pedirá la URL y descargará automáticamente.\n"
            "Soporta: YouTube, TikTok, Instagram/Facebook Reels, imágenes IG.\n\n"
            "Si tienes alguna duda contacta al owner: @alvarito_y",
            reply_markup=main_menu())
    except Exception as e:
        bot.send_message(call.message.chat.id, f"⚠️ Error en ayuda: {e}", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data == "premium")
def premium_cb(call):
    try:
        msg = bot.send_message(
            call.message.chat.id,
            "🔑 Escribe la contraseña Premium que te dio el OWNER:",
            reply_markup=volver_menu())
        bot.register_next_step_handler(msg, verificar_premium)
    except Exception as e:
        bot.send_message(call.message.chat.id, f"Error: {e}")

def verificar_premium(message):
    try:
        if message.text.strip() == PREMIUM_PASSWORD:
            add_premium(message.from_user.id, message.from_user.username)
            datos = premium_users[str(message.from_user.id)]
            bot.send_message(
                message.chat.id,
                f"✅ Ahora tienes descargas ilimitadas!\n"
                f"(ID: {datos['id']}  @{datos['username']}  Desde: {datos['fecha']})",
                reply_markup=main_menu())
        else:
            bot.send_message(message.chat.id, "❌ Contraseña incorrecta. Consulta al creador.", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "historial")
def historial_cb(call):
    try:
        enviar_historial(call.from_user.id, call.message.chat.id)
    except Exception as e:
        bot.send_message(call.message.chat.id, f"Error: {e}")

@bot.callback_query_handler(func=lambda c: c.data in ["youtube", "tiktok", "insta", "face", "imagen"])
def ask_url(call):
    try:
        platform = call.data
        msg_txt = {
            "youtube": "🎬 Pega la URL pública del video de YouTube:",
            "tiktok": "🎵 Pega la URL pública del video de TikTok:",
            "insta": "📎 Pega la URL pública del reel de Instagram:",
            "face": "📎 Pega la URL pública del reel de Facebook:",
            "imagen": "🖼️ Pega la URL pública de la imagen o post de Instagram:"
        }
        msg = bot.send_message(call.message.chat.id, msg_txt[platform], reply_markup=volver_menu())
        platform_handlers = {
            "youtube": youtube_url_step,
            "tiktok": tiktok_url_step,
            "insta": insta_url_step,
            "face": face_url_step,
            "imagen": imagen_url_step
        }
        bot.register_next_step_handler(msg, platform_handlers[platform])
    except Exception as e:
        bot.send_message(call.message.chat.id, f"Error: {e}", reply_markup=main_menu())

def youtube_url_step(message):
    try:
        url = message.text.strip()
        if not url.startswith("http"):
            bot.send_message(message.chat.id, "❗ URL inválida.", reply_markup=main_menu())
            return
        if not check_and_update_usage(message, "videos"):
            bot.send_message(message.chat.id, "🚫 Límite diario de videos alcanzado.", reply_markup=main_menu())
            return
        working = bot.send_message(message.chat.id, "⏳ Trabajando video de YouTube...")
        ydl_opts = {
            "outtmpl": "yt_video.%(ext)s",
            "format": "mp4[filesize<48M]/best[filesize<48M]/best",
            "merge_output_format": "mp4"
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        filename = next((f for f in os.listdir(".") if f.startswith("yt_video") and f.endswith(".mp4")), None)
        if filename and os.path.getsize(filename) < 48*1024*1024:
            with open(filename, 'rb') as v:
                guardar_historial(message.from_user.id, "YouTube", url)
                bot.edit_message_text("✅ Enviando video...", message.chat.id, working.message_id)
                bot.send_video(message.chat.id, v, caption=f"🎬 YouTube\n{CREDITOS}", reply_markup=main_menu())
            os.remove(filename)
            bot.delete_message(message.chat.id, working.message_id)
        else:
            bot.edit_message_text("❗ Video demasiado grande o error. Prueba con otro más corto.", message.chat.id, working.message_id)
            if filename:
                os.remove(filename)
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Error en YouTube: {e}", reply_markup=main_menu())

def tiktok_url_step(message):
    try:
        url = message.text.strip()
        if not url.startswith("http"):
            bot.send_message(message.chat.id, "❗ URL inválida.", reply_markup=main_menu())
            return
        if not check_and_update_usage(message, "videos"):
            bot.send_message(message.chat.id, "🚫 Límite diario alcanzado.", reply_markup=main_menu())
            return
        working = bot.send_message(message.chat.id, "⏳ Trabajando video de TikTok...")
        ydl_opts = {"outtmpl": "tiktok_video.mp4", "format": "mp4"}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if os.path.exists("tiktok_video.mp4"):
            with open("tiktok_video.mp4", "rb") as v:
                guardar_historial(message.from_user.id, "TikTok", url)
                bot.edit_message_text("✅ Enviando video...", message.chat.id, working.message_id)
                bot.send_video(message.chat.id, v, caption=f"🎵 TikTok listo\n{CREDITOS}", reply_markup=main_menu())
            os.remove("tiktok_video.mp4")
            bot.delete_message(message.chat.id, working.message_id)
        else:
            bot.edit_message_text("❗ No se pudo descargar TikTok.", message.chat.id, working.message_id)
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Error en TikTok: {e}", reply_markup=main_menu())

def insta_url_step(message):
    try:
        url = message.text.strip()
        if not url.startswith("http"):
            bot.send_message(message.chat.id, "❗ URL inválida.", reply_markup=main_menu())
            return
        if not check_and_update_usage(message, "videos"):
            bot.send_message(message.chat.id, "🚫 Límite diario alcanzado.", reply_markup=main_menu())
            return
        working = bot.send_message(message.chat.id, "⏳ Trabajando Instagram Reel...")
        ydl_opts = {"outtmpl": "insta_reel.mp4", "format": "mp4"}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if os.path.exists("insta_reel.mp4"):
            with open("insta_reel.mp4", "rb") as v:
                guardar_historial(message.from_user.id, "Instagram", url)
                bot.edit_message_text("✅ Enviando video...", message.chat.id, working.message_id)
                bot.send_video(message.chat.id, v, caption=f"🎥 Reel IG listo\n{CREDITOS}", reply_markup=main_menu())
            os.remove("insta_reel.mp4")
            bot.delete_message(message.chat.id, working.message_id)
        else:
            bot.edit_message_text("❗ No se pudo descargar el Reel.", message.chat.id, working.message_id)
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Error en Instagram: {e}", reply_markup=main_menu())

def face_url_step(message):
    try:
        url = message.text.strip()
        if not url.startswith("http"):
            bot.send_message(message.chat.id, "❗ URL inválida.", reply_markup=main_menu())
            return
        if not check_and_update_usage(message, "videos"):
            bot.send_message(message.chat.id, "🚫 Límite diario alcanzado.", reply_markup=main_menu())
            return
        working = bot.send_message(message.chat.id, "⏳ Trabajando Facebook Reel...")
        ydl_opts = {"outtmpl": "fb_reel.mp4", "format": "mp4"}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if os.path.exists("fb_reel.mp4"):
            with open("fb_reel.mp4", "rb") as v:
                guardar_historial(message.from_user.id, "Facebook", url)
                bot.edit_message_text("✅ Enviando video...", message.chat.id, working.message_id)
                bot.send_video(message.chat.id, v, caption=f"📺 FB Reel listo\n{CREDITOS}", reply_markup=main_menu())
            os.remove("fb_reel.mp4")
            bot.delete_message(message.chat.id, working.message_id)
        else:
            bot.edit_message_text("❗ No se pudo descargar el Reel.", message.chat.id, working.message_id)
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Error en Facebook: {e}", reply_markup=main_menu())

def imagen_url_step(message):
    try:
        url = message.text.strip()
        if not url.startswith("http"):
            bot.send_message(message.chat.id, "❗ URL inválida.", reply_markup=main_menu())
            return
        if not check_and_update_usage(message, "imagenes"):
            bot.send_message(message.chat.id, "🚫 Límite diario de imágenes alcanzado.", reply_markup=main_menu())
            return
        working = bot.send_message(message.chat.id, "⏳ Trabajando Imagen IG...")
        import instaloader
        L = instaloader.Instaloader(dirname_pattern="insta_img", download_videos=False, save_metadata=False)
        shortcode = url.rstrip("/").split("/")[-1] or url.rstrip("/").split("/")[-2]
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        L.download_post(post, target="insta_img")
        found = False
        for f in os.listdir("insta_img"):
            if f.endswith((".jpg", ".jpeg", ".png")):
                with open(os.path.join("insta_img", f), "rb") as img:
                    guardar_historial(message.from_user.id, "ImagenIG", url)
                    bot.edit_message_text("✅ Enviando imagen...", message.chat.id, working.message_id)
                    bot.send_photo(message.chat.id, img, caption=f"🖼️ Imagen lista\n{CREDITOS}", reply_markup=main_menu())
                os.remove(os.path.join("insta_img", f))
                found = True
        os.rmdir("insta_img")
        bot.delete_message(message.chat.id, working.message_id)
        if not found:
            bot.send_message(message.chat.id, "❗ No se encontró imagen.", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Error en imagen IG: {e}", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data == "lote")
def ask_lote(call):
    try:
        msg = bot.send_message(call.message.chat.id, "📥 Pega muchas URLs (una por línea):", reply_markup=volver_menu())
        bot.register_next_step_handler(msg, lote_urls_step)
    except Exception as e:
        bot.send_message(call.message.chat.id, f"❗ Error: {e}")

def lote_urls_step(message):
    try:
        urls = [x.strip() for x in message.text.splitlines() if x.strip()]
        for url in urls:
            if "youtube.com" in url or "youtu.be" in url:
                youtube_url_step(message.__class__(chat=message.chat, from_user=message.from_user, text=url))
            elif "instagram.com" in url and "/reel" in url:
                insta_url_step(message.__class__(chat=message.chat, from_user=message.from_user, text=url))
            elif "facebook.com" in url and "/reel" in url:
                face_url_step(message.__class__(chat=message.chat, from_user=message.from_user, text=url))
            elif "tiktok.com" in url:
                tiktok_url_step(message.__class__(chat=message.chat, from_user=message.from_user, text=url))
            elif "instagram.com" in url and "/p/" in url:
                imagen_url_step(message.__class__(chat=message.chat, from_user=message.from_user, text=url))
            else:
                bot.send_message(message.chat.id, f"❓ URL no reconocida en lote: {url}", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {e}")

@bot.message_handler(func=lambda m: True)
def fallback(message):
    try:
        bot.send_message(message.chat.id, "Elige qué quieres descargar usando los botones.", reply_markup=main_menu())
    except Exception:
        pass

if __name__ == '__main__':
    while True:
        try:
            bot.polling(non_stop=True, timeout=90, long_polling_timeout=60)
        except Exception as e:
            print(f"⚠️ Polling error: {e}\nReiniciando en 5s...")
            time.sleep(5)
