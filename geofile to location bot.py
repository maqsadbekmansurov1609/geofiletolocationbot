import json
import tempfile
import os
from shapely.geometry import shape
from shapely.ops import unary_union
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8479955164:AAFCC-OsVCOJ6Y3kRyUafZNyNXIehIKUlq0"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salom! Menga .geojson fayl yuboring — markaziy nuqtani topib beraman.")

def get_center_from_geojson(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "features" in data:
        geom_list = [shape(f["geometry"]) for f in data["features"]]
        geom = unary_union(geom_list)
    else:
        geom = shape(data["geometry"])
    centroid = geom.centroid
    return centroid.y, centroid.x

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    name = doc.file_name.lower()
    if not name.endswith(".geojson"):
        await update.message.reply_text("❌ Faqat .geojson fayl yuboring.")
        return
    file = await doc.get_file()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".geojson") as tmp:
        await file.download_to_drive(tmp.name)
        tmp_path = tmp.name
    try:
        lat, lon = get_center_from_geojson(tmp_path)
        await update.message.reply_location(latitude=lat, longitude=lon)
        await update.message.reply_text("✅ Markaz topildi!")
    except Exception as e:
        await update.message.reply_text(f"Xatolik: {e}")
    finally:
        os.remove(tmp_path)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
