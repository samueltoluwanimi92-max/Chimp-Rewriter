import os
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import google.generativeai as genai

# Load environment variables
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure AI Engine
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Setup Logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🐒 **Welcome to ChimpRewriter_bot!**\n\n"
        "Send me any article, paragraph, or text asset, and I will spin or rewrite it into an entirely unique variation while keeping its original meaning intact."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    # Save the input text in user_data context to retrieve it after a menu option is selected
    context.user_data['article_text'] = user_text

    # Content Spinning/Rewriting Menus
    keyboard = [
        [
            InlineKeyboardButton("🔄 Standard Spin", callback_data='spin_standard'),
            InlineKeyboardButton("🔥 Creative Rewrite", callback_data='spin_creative')
        ],
        [
            InlineKeyboardButton("🎯 SEO & Keyword Rich", callback_data='spin_seo')
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Select your spinning configuration mode:", reply_markup=reply_markup)

async def handle_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    mode = query.data
    original_text = context.user_data.get('article_text')

    if not original_text:
        await query.edit_message_text("❌ No text context found. Please submit your article again.")
        return

    await query.edit_message_text("⏳ Spinning and processing your content asset...")

    # Define strict prompts for content generation based on requirements
    if mode == 'spin_standard':
        prompt = f"Rewrite and spin the following article by replacing words with synonyms and restructuring sentences while rigidly preserving the core meaning and facts:\n\n{original_text}"
    elif mode == 'spin_creative':
        prompt = f"Take the core concepts of this text and perform a creative rewrite. Change the tone, style, and delivery completely while retaining the main message:\n\n{original_text}"
    elif mode == 'spin_seo':
        prompt = f"Optimize and rewrite this content for SEO purposes. Ensure it sounds exceptionally professional, eliminates repetitive phrases, and stays clear and engaging:\n\n{original_text}"

    try:
        response = model.generate_content(prompt)
        result_text = response.text
        
        await query.message.reply_text(f"📝 **Spun Variation Result:**\n\n{result_text}")
    except Exception as e:
        logging.error(f"Content Generation Error: {e}")
        await query.message.reply_text("⚠️ An error occurred while spinning your content. Please try again.")

if __name__ == '__main__':
    # Initialize Application instance
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(handle_choice))
    
    # Start the polling engine
    logging.info("ChimpRewriter_bot is online...")
    application.run_polling(drop_pending_updates=True)
