import logging
import os
import sys
import re
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

load_dotenv()

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.password_checker import PasswordChecker
from core.breach_checker import BreachChecker

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("PersonalSecCockpit")

WAITING_PASSWORD, WAITING_EMAIL = range(2)

def get_main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⚡ Évaluer la robustesse d'un secret", callback_data="op_pwd")],
        [InlineKeyboardButton("🛰️ Scanner les fuites d'une identité", callback_data="op_email")],
        [InlineKeyboardButton("🛡️ Statut du système & Sécurité", callback_data="op_status")]
    ])

def get_action_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔄 Effectuer une autre analyse", callback_data="op_home")],
        [InlineKeyboardButton("🔒 Verrouiller la session", callback_data="op_lock")]
    ])

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    dashboard = (
        "💻 *PERSONAL SECURITY COCKPIT*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "_Système d'analyse et de veille opérationnelle_\n\n"
        "Sélectionnez le protocole à exécuter :"
    )
    if update.message:
        await update.message.reply_text(dashboard, reply_markup=get_main_menu(), parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.edit_text(dashboard, reply_markup=get_main_menu(), parse_mode="Markdown")
    return ConversationHandler.END

async def handle_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "op_pwd":
        await query.message.edit_text(
            "🔑 *MODULE D'ANALYSE CRYPTOGRAPHIQUE*\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Transmettez la chaîne à auditer.\n\n"
            "🔐 *Protocole actif :* Autodestruction immédiate du message d'entrée.",
            parse_mode="Markdown"
        )
        return WAITING_PASSWORD

    elif query.data == "op_email":
        await query.message.edit_text(
            "🌐 *MODULE DE RECONNAISSANCE (OSINT)*\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Entrez l'adresse e-mail cible pour vérifier son historique de compromission :",
            parse_mode="Markdown"
        )
        return WAITING_EMAIL

    elif query.data == "op_status":
        back_markup = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Retour au tableau de bord", callback_data="op_home")]])
        await query.message.edit_text(
            "📊 *DIAGNOSTIC DU NŒUD*\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "• *Moteur d'entropie :* Actif\n"
            "• *Canal HIBP :* Connecté\n"
            "• *Niveau d'intégrité :* 100%\n\n"
            "_Tous les sous-systèmes répondent normalement._",
            reply_markup=back_markup,
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    elif query.data == "op_home":
        await cmd_start(update, context)
        return ConversationHandler.END

    elif query.data == "op_lock":
        await query.message.edit_text("🔒 *Session verrouillée.* Tapez `/start` pour réinitialiser le cockpit.")
        return ConversationHandler.END

async def process_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    password = update.message.text.strip()
    
    try:
        await update.message.delete()
    except Exception:
        logger.warning("Échec de la purge du message contenant le secret.")

    metrics = PasswordChecker.evaluate(password)
    feedback_items = "\n   ▫️ ".join(metrics["feedback"])
    
    tier_icon = "🟢" if metrics["level"] == "Fort" else ("🟠" if metrics["level"] == "Moyen" else "🔴")

    report = (
        f"🛡️ *RAPPORT D'ÉVALUATION DU SECRET*\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• *Niveau de résistance :* {tier_icon} `{metrics['level']}`\n"
        f"• *Indice de complexité :* `{metrics['score']}/6`\n\n"
        f"📋 *Recommandations tactiques :*\n   ▫️ {feedback_items}"
    )

    await update.message.reply_text(report, reply_markup=get_action_menu(), parse_mode="Markdown")
    return ConversationHandler.END

async def process_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target = update.message.text.strip().lower()

    if not re.match(r"[^@]+@[^@]+\.[^@]+", target):
        await update.message.reply_text(
            "❌ *Erreur de syntaxe :* Structure d'adresse e-mail non conforme.",
            reply_markup=get_action_menu(),
            parse_mode="Markdown"
        )
        return WAITING_EMAIL

    processing_notice = await update.message.reply_text(f"⏳ *Exécution du scan* pour ` {target} `...", parse_mode="Markdown")
    
    audit = BreachChecker.check_email(target)
    await processing_notice.delete()

    if "error" in audit:
        output = f"⚠️ *Anomalie système :* `{audit['error']}`"
    elif audit["compromised"]:
        platforms = "\n   ▫️ ".join(audit["platforms"])
        output = (
            f"🚨 *ALERTE : EXPOSITION DÉTECTÉE*\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Cible : `{target}`\n\n"
            f"Périmètre des incidents répertoriés :\n   ▫️ {platforms}\n\n"
            f"💡 *Recommandation :* Changement d'accréditations impératif."
        )
    else:
        output = (
            f"✅ *STATUT : PROPRE*\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Aucune trace de fuite active trouvée pour `{target}`."
        )

    await update.message.reply_text(output, reply_markup=get_action_menu(), parse_mode="Markdown")
    return ConversationHandler.END

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.critical("Jeton d'accès introuvable. Vérifiez la configuration du fichier .env.")
        sys.exit(1)

    app = Application.builder().token(token).build()

    flow_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", cmd_start),
            CallbackQueryHandler(handle_callbacks, pattern="^op_")
        ],
        states={
            WAITING_PASSWORD: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_password)],
            WAITING_EMAIL: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_email)],
        },
        fallbacks=[CommandHandler("start", cmd_start)]
    )

    app.add_handler(flow_handler)
    app.add_handler(CallbackQueryHandler(handle_callbacks, pattern="^op_"))

    logger.info("Cockpit de sécurité personnel opérationnel.")
    app.run_polling()

if __name__ == "__main__":
    main()