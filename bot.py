import os
import asyncio
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatAction

# ያንተ ቦት Token
TOKEN = '8666943028:AAG3Zne-EwEwmRP4UJlxEwXg7iwQtk4Ywrg'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ሰላም ቅዱስ! የቪዲዮ ሊንክ ላክልኝ። ቪዲዮውን ልኬልህ ወዲያውኑ ከማህደረ ትውስታ አጠፋዋለሁ።")

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    chat_id = update.message.chat_id
    if not url.startswith("http"): return

    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.UPLOAD_VIDEO)
    msg = await update.message.reply_text("እየፈለኩ ነው... 🚀")

    ydl_opts = {
        'format': 'best[height<=480][ext=mp4]/best[ext=mp4]/best',
        'outtmpl': 'vid_%(id)s.%(ext)s', # ፋይሉን ለጊዜው እዚህ ስም ያስቀምጠዋል
        'quiet': True,
        'no_warnings': True,
    }

    filename = None
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            loop = asyncio.get_event_loop()
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(url, download=True))
            filename = ydl.prepare_filename(info)
        
        # ቪዲዮውን መላክ
        with open(filename, 'rb') as video:
            await context.bot.send_video(chat_id=chat_id, video=video, caption="ቪዲዮው ተዘጋጅቷል! ✅")
        
        await msg.delete()

    except Exception as e:
        await msg.edit_text(f"ስህተት፦ {str(e)}")
    
    finally:
        # ቪዲዮው ተላከም አልተላከም ፋይሉ ከተፈጠረ እንዲጠፋ የሚያደርግ ክፍል
        if filename and os.path.exists(filename):
            try:
                os.remove(filename)
                print(f"ፋይሉ ተሰርዟል: {filename}")
            except Exception as delete_error:
                print(f"ፋይሉን ማጥፋት አልተቻለም: {delete_error}")

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), download_video))
    print("ቦቱ ስራ ጀምሯል... (Auto-delete በርቷል)")
    app.run_polling()

