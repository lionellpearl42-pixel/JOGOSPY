import requests
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "SEU_TOKEN_AQUI"
HF_TOKEN = "SEU_TOKEN_HUGGINGFACE"

HF_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

# ===== IA =====
def ia_responder(texto):
    payload = {"inputs": texto, "parameters": {"max_new_tokens": 80}}
    r = requests.post(HF_URL, headers=HEADERS, json=payload, timeout=30)
    try:
        return r.json()[0]["generated_text"]
    except:
        return "🤖 pensei demais e travei 😵"

# ===== JOGO DA VELHA IA =====
velha = [" "] * 9

def teclado():
    kb = []
    for i in range(0, 9, 3):
        kb.append([
            InlineKeyboardButton(velha[i], callback_data=str(i)),
            InlineKeyboardButton(velha[i+1], callback_data=str(i+1)),
            InlineKeyboardButton(velha[i+2], callback_data=str(i+2))
        ])
    return InlineKeyboardMarkup(kb)

async def velha_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global velha
    velha = [" "] * 9
    await update.message.reply_text(
        "❌ JOGO DA VELHA\nVocê joga primeiro!",
        reply_markup=teclado()
    )

async def clique(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global velha
    q = update.callback_query
    pos = int(q.data)

    if velha[pos] == " ":
        velha[pos] = "❌"

        livres = [i for i,v in enumerate(velha) if v == " "]
        if livres:
            ia_pos = random.choice(livres)
            velha[ia_pos] = "⭕"

    comentario = ia_responder("Faça um comentário zoeiro curto sobre jogo da velha.")
    await q.edit_message_text(
        f"{comentario}",
        reply_markup=teclado()
    )

# ===== FORCA IA =====
palavras = ["python", "telegram", "inteligencia", "programacao"]
estado = {}

async def forca_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    palavra = random.choice(palavras)
    estado[update.effective_chat.id] = {"palavra": palavra, "letras": set()}
    dica = ia_responder(f"Dê uma dica misteriosa para a palavra {palavra}")
    await update.message.reply_text(
        f"🪓 FORCA IA\nDica da IA:\n{dica}\n\nPalavra: {'_ ' * len(palavra)}"
    )

async def letras(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat.id
    if chat not in estado:
        return

    l = update.message.text.lower()
    if len(l) != 1:
        return

    jogo = estado[chat]
    jogo["letras"].add(l)

    palavra = jogo["palavra"]
    exib = " ".join([c if c in jogo["letras"] else "_" for c in palavra])

    if "_" not in exib:
        msg = ia_responder(f"O jogador venceu a forca com a palavra {palavra}. Zoar ele.")
        await update.message.reply_text(f"🎉 {msg}")
        del estado[chat]
    else:
        await update.message.reply_text(exib)

# ===== BOT =====
app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("velha", velha_cmd))
app.add_handler(CommandHandler("forca", forca_cmd))
app.add_handler(CallbackQueryHandler(clique))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, letras))

print("🤖 Bot IA rodando...")
app.run_polling()
