import os
import json
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, CallbackQueryHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("UPLOAD_TOKEN", "8633169674:AAEdfmcY2Q_jSc1akkdputI0gc5OGwY3tNQ")

# Mahsulotlar ro'yxati — rasm yuklanishi kerak
tovarlar = [
    {"id": 1,  "nomi": "Ikat atlas"},
    {"id": 2,  "nomi": "Qizil gul ipek"},
    {"id": 3,  "nomi": "Anar naqish baxmal"},
    {"id": 4,  "nomi": "Limon print"},
    {"id": 5,  "nomi": "Qara kostyum (klassik)"},
    {"id": 6,  "nomi": "Qara kostyum Classic"},
    {"id": 7,  "nomi": "Qara kostyum jaltiraq"},
    {"id": 8,  "nomi": "Kok kostyum"},
    {"id": 9,  "nomi": "Qara kurtka (morali)"},
    {"id": 10, "nomi": "Qara kurtka (jengil)"},
    {"id": 11, "nomi": "Demix kurtka"},
    {"id": 12, "nomi": "Kurtka (qosimsha)"},
    {"id": 13, "nomi": "Aq gul oramal"},
    {"id": 14, "nomi": "Gullu oramal (mix)"},
    {"id": 15, "nomi": "Qizil gul oramal"},
    {"id": 16, "nomi": "Naqishli oramal"},
    {"id": 17, "nomi": "Qara jemper (baxmal)"},
    {"id": 18, "nomi": "Aq jemper (Turkzar)"},
    {"id": 19, "nomi": "Qara shapan (zardozi)"},
    {"id": 20, "nomi": "Kok shapan (zardozi)"},
    {"id": 21, "nomi": "Kok shapan (naqishli)"},
    {"id": 22, "nomi": "Qara jaket (naqishli)"},
    {"id": 23, "nomi": "Qara jaket (jengsiz)"},
    {"id": 24, "nomi": "Qiz jaketi (qizil)"},
]

# Saqlangan file_id lar
file_ids = {}
DATA_FILE = "file_ids.json"

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(file_ids, f, ensure_ascii=False, indent=2)

def load_data():
    global file_ids
    try:
        with open(DATA_FILE) as f:
            file_ids = json.load(f)
    except:
        file_ids = {}

def get_keyboard():
    """Mahsulotlar ro'yxati — yuklanganlar ✅, yuklanmaganlar ❌"""
    keyboard = []
    for t in tovarlar:
        status = "✅" if str(t["id"]) in file_ids else "❌"
        keyboard.append([InlineKeyboardButton(
            f"{status} {t['id']}. {t['nomi']}",
            callback_data=f"sel:{t['id']}"
        )])
    done = sum(1 for t in tovarlar if str(t["id"]) in file_ids)
    keyboard.append([InlineKeyboardButton(f"📊 Holat: {done}/{len(tovarlar)}", callback_data="status")])
    keyboard.append([InlineKeyboardButton("📋 Barcha file_id larni ko'rish", callback_data="show_all")])
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    load_data()
    done = sum(1 for t in tovarlar if str(t["id"]) in file_ids)
    await update.message.reply_text(
        f"📸 *Rasm yuklovchi bot*\n\n"
        f"✅ Yuklangan: {done}/{len(tovarlar)}\n\n"
        f"Qaysi mahsulotga rasm yuklaysiz?",
        parse_mode="Markdown",
        reply_markup=get_keyboard()
    )

async def mahsulot_tanlandi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "status":
        done = sum(1 for t in tovarlar if str(t["id"]) in file_ids)
        remaining = [t["nomi"] for t in tovarlar if str(t["id"]) not in file_ids]
        text = f"📊 *Holat: {done}/{len(tovarlar)}*\n\n"
        if remaining:
            text += "❌ Yuklanmaganlar:\n" + "\n".join(f"• {n}" for n in remaining)
        else:
            text += "🎉 Barchasi yuklandi!"
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=get_keyboard())
        return

    if query.data == "show_all":
        if not file_ids:
            await query.answer("Hali hech narsa yuklanmagan!", show_alert=True)
            return
        text = "📋 *Barcha file_id lar:*\n\n"
        for tid, fid in file_ids.items():
            t = next((x for x in tovarlar if str(x["id"]) == tid), None)
            if t:
                text += f"*{tid}. {t['nomi']}:*\n`{fid}`\n\n"
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=get_keyboard())
        return

    tid = query.data.split(":")[1]
    t = next((x for x in tovarlar if str(x["id"]) == tid), None)
    if not t:
        return

    context.user_data["current_id"] = tid
    context.user_data["current_name"] = t["nomi"]

    status = "✅ Yuklangan" if tid in file_ids else "❌ Yuklanmagan"
    await query.edit_message_text(
        f"📸 *{t['nomi']}*\n\n"
        f"Holat: {status}\n\n"
        f"Hozir shu mahsulot rasmini yuboring:",
        parse_mode="Markdown"
    )

async def rasm_qabul(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo:
        await update.message.reply_text("❗ Iltimos, rasm yuboring!")
        return

    tid = context.user_data.get("current_id")
    tname = context.user_data.get("current_name", "Noma'lum")

    if not tid:
        await update.message.reply_text(
            "❗ Avval mahsulotni tanlang!\n/start — boshqatdan boshlash"
        )
        return

    # Eng yaxshi sifatli rasmni olish
    photo = update.message.photo[-1]
    file_id = photo.file_id

    file_ids[tid] = file_id
    save_data()

    done = sum(1 for t in tovarlar if str(t["id"]) in file_ids)
    remaining = len(tovarlar) - done

    await update.message.reply_text(
        f"✅ *{tname}* — rasm saqlandi!\n\n"
        f"📊 Yuklangan: {done}/{len(tovarlar)}\n"
        f"⏳ Qolgan: {remaining} ta\n\n"
        f"`{file_id}`",
        parse_mode="Markdown"
    )

    context.user_data["current_id"] = None

    if remaining == 0:
        await update.message.reply_text(
            "🎉 *Barchasi yuklandi!*\n\n"
            "Endi /export buyrug'ini yuboring — barcha file_id larni ko'rasiz!",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            "Keyingi mahsulotni tanlang:",
            reply_markup=get_keyboard()
        )

async def export(update: Update, context: ContextTypes.DEFAULT_TYPE):
    load_data()
    if not file_ids:
        await update.message.reply_text("Hali hech narsa yuklanmagan!")
        return

    # Python dict formatida chiqarish — asosiy botga ko'chirish uchun
    text = "```python\n# file_ids dict — main.py ga ko'chiring\nfile_ids = {\n"
    for tid, fid in sorted(file_ids.items(), key=lambda x: int(x[0])):
        t = next((x for x in tovarlar if str(x["id"]) == tid), None)
        name = t["nomi"] if t else "?"
        text += f'    "{tid}": "{fid}",  # {name}\n'
    text += "}\n```"

    await update.message.reply_text(text, parse_mode="Markdown")

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tid = context.user_data.get("current_id")
    if tid and tid in file_ids:
        del file_ids[tid]
        save_data()
        await update.message.reply_text(f"🗑️ O'chirildi. Qayta rasm yuboring.")
    else:
        await update.message.reply_text("Tanlangan mahsulot yo'q.")

def main():
    load_data()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("export", export))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CallbackQueryHandler(mahsulot_tanlandi))
    app.add_handler(MessageHandler(filters.PHOTO, rasm_qabul))
    print("Rasm yuklovchi bot ishga tushdi! ✅")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
