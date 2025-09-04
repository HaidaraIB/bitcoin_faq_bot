import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Bot,
    BotCommand,
    Chat,
)
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    Defaults,
    PicklePersistence,
)
from Config import Config


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


WELCOME_TEXT = (
    "🚀 <b>أهلاً وسهلاً بك في عالم Mining Race لتعدين البيتكوين السحابي!</b>\n\n"
    "معنا تقدر تبدأ رحلتك في تعدين البيتكوين بسهولة وأمان:\n"
    "💰 <i>اختر محفظتك وعدد كروت التعدين</i>\n"
    "🔑 <i>سجل واحتفظ بكلمات الأمان الخاصة بك</i>\n"
    "📈 <i>تابع أرباحك اليومية واسحبها في أي وقت</i>\n\n"
    "✨ <u>استعد لتجربتك مع الذهب الرقمي مع عائد 18% خلال مدة 90 يوم!</u>"
)

FAQ_CONTENT = {
    "what_btc": (
        "❓ <b>ما هو البيتكوين؟</b>\n"
        "• أول عملة رقمية لامركزية (2009) أسسها <i>ساتوشي ناكاموتو</i>.\n"
        "• بديل رقمي للنظام المالي التقليدي، محدود بـ <b>21 مليون</b> عملة → يسمى <u>الذهب الرقمي</u>."
    ),
    "what_mining": (
        "❓ <b>ما هو التعدين السحابي؟</b>\n"
        "• استئجار قوة تعدين من الشركة بدون شراء أجهزة.\n"
        "• الأرباح توصل تلقائيًا حسب الخطة الاستثمارية."
    ),
    "what_mining_race": (
        "❓ <b>ما هي Mining Race؟</b>\n"
        "• منصة <i>إماراتية مرخصة</i> من Mining Grid – دبي.\n"
        "• نموذج مبتكر للتعدين الجماعي (<b>Racers</b>) لزيادة الأرباح.\n"
        "• معرض رسمي في دبي، أكثر من <b>40,000</b> مستخدم من 35 دولة، وتهدف لمليون مستخدم بحلول 2026.\n"
        "• تتعامل مع أكبر أحواض التعدين للبيتكوين <u>Antpool</u>."
    ),
    "is_safe": (
        "❓ <b>هل المنصة آمنة؟</b>\n"
        "• عند التسجيل تحصل على <b>12 كلمة سرية (Seed Phrase)</b>، وهي مفتاح حسابك.\n"
        "• جميع العمليات مشفرة وتتبع أفضل معايير الأمان."
    ),
    "profit_plan": (
        "❓ <b>خطة الأرباح</b>\n"
        "• المدة الأساسية: <b>90 يوم</b> (قد تقل أو تزيد حسب سعر البيتكوين).\n"
        "• مثال: <i>100,000$ → ربح 18,000$ بعد دورة واحدة (المجموع 118,000$)</i>."
    ),
    "wallets": (
        "❓ <b>المحافظ المتاحة</b>\n"
        "• <b>300$</b> → تتسع لـ 9 كروت تعدين، سنة كاملة.\n"
        "• <b>1,000$</b> → تتسع لـ 30 كرت تعدين، سنة كاملة.\n"
        "💡 كل كرت يعادل حوالي <b>400$</b> (100 تيراهاشي).\n\n"
        "📊 <u>مثال سريع:</u>\n"
        "• محفظة 300$: شراء 9 كروت → بعد 90 يوم = 4,248$، وبعد 4 دورات = 16,992$ سنويًا.\n"
        "• محفظة 1,000$: شراء 30 كرت → بعد 90 يوم = 14,160$، وبعد 4 دورات = 56,640$ سنويًا."
    ),
    "how_start": (
        "❓ <b>كيف أبدأ؟</b>\n"
        "1️⃣ حمّل تطبيق Mining Race.\n"
        "2️⃣ اختر المحفظة وعدد الكروت.\n"
        "3️⃣ ادفع بالفيزا داخل التطبيق.\n"
        "4️⃣ سجل عبر رابطك الخاص."
    ),
}

SUPPORT_TEXT = (
    "❓ <b>كيف أتواصل مع الدعم؟</b>\n\n"
    "اضغط الزر بالأسفل (<i>📩 تواصل مع المسؤول</i>) للتواصل المباشر."
)


CB_FAQ = "faq"
CB_MAIN_MENU = "main_menu"

CB_FAQ_PREFIX = "faq_"


def main_menu_kb(referral_link: str, admin_username: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                "سجّل الآن ✅",
                url=referral_link,
            )
        ],
        [
            InlineKeyboardButton(
                "الأسئلة الشائعة ❓",
                callback_data=CB_FAQ,
            )
        ],
        [
            InlineKeyboardButton(
                "تواصل مع الدعم 📩",
                url=f"https://t.me/{admin_username}",
            )
        ],
    ]
    return InlineKeyboardMarkup(rows)


def faq_menu_kb() -> InlineKeyboardMarkup:
    rows = []
    for key, text in [
        ("what_btc", "ما هو البيتكوين؟"),
        ("what_mining", "ما هو التعدين السحابي؟"),
        ("what_mining_race", "ما هي Mining Race؟"),
        ("is_safe", "هل المنصة آمنة؟"),
        ("profit_plan", "خطة الأرباح"),
        ("wallets", "المحافظ المتاحة"),
        ("how_start", "كيف أبدأ؟"),
    ]:
        rows.append(
            [
                InlineKeyboardButton(
                    text,
                    callback_data=CB_FAQ_PREFIX + key,
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                "القائمة الرئيسية 🔝",
                callback_data=CB_MAIN_MENU,
            )
        ]
    )
    return InlineKeyboardMarkup(rows)


def back_to_faq_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "الأسئلة الشائعة ⬅️",
                    callback_data=CB_FAQ,
                )
            ],
            [
                InlineKeyboardButton(
                    "القائمة الرئيسية 🔝",
                    callback_data=CB_MAIN_MENU,
                )
            ],
        ]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        WELCOME_TEXT,
        reply_markup=main_menu_kb(
            referral_link=context.bot_data.get(
                "referral_link",
                Config.DEFAULT_REFERRAL_LINK,
            ),
            admin_username=context.bot_data.get(
                "admin_username",
                Config.DEFAULT_ADMIN_USERNAME,
            ),
        ),
        disable_web_page_preview=True,
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "اختر من القائمة:",
        reply_markup=main_menu_kb(
            referral_link=context.bot_data.get(
                "referral_link",
                Config.DEFAULT_REFERRAL_LINK,
            ),
            admin_username=context.bot_data.get(
                "admin_username",
                Config.DEFAULT_ADMIN_USERNAME,
            ),
        ),
    )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == CB_FAQ:
        await query.edit_message_text(
            "الأسئلة الشائعة",
            reply_markup=faq_menu_kb(),
        )

    elif data.startswith(CB_FAQ_PREFIX):
        key = data.replace(CB_FAQ_PREFIX, "")
        if key in FAQ_CONTENT:
            await query.edit_message_text(
                FAQ_CONTENT[key], reply_markup=back_to_faq_kb()
            )

    elif data == CB_MAIN_MENU:
        await query.edit_message_text(
            "القائمة الرئيسية 🔝",
            reply_markup=main_menu_kb(
                referral_link=context.bot_data.get(
                    "referral_link",
                    Config.DEFAULT_REFERRAL_LINK,
                ),
                admin_username=context.bot_data.get(
                    "admin_username",
                    Config.DEFAULT_ADMIN_USERNAME,
                ),
            ),
        )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        ("الأوامر المتاحة:\n" "/start — بدء واستخدام القائمة\n" "/menu — عرض القائمة"),
    )


async def change_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if (
        update.effective_chat.type == Chat.PRIVATE
        and update.effective_user.id == Config.ADMIN_ID
    ):
        try:
            context.bot_data["referral_link"] = context.args[0]
            await update.message.reply_text(text="تم تغيير رابط الإحالة بنجاح ✅")
        except Exception as e:
            await update.message.reply_text(
                text=(
                    "خطأ أثناء تغيير رابط الإحالة، تأكد من استخدام الأمر بالشكل الصحيح:\n"
                    "/change_link https://......."
                )
            )


async def change_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if (
        update.effective_chat.type == Chat.PRIVATE
        and update.effective_user.id == Config.ADMIN_ID
    ):
        try:
            context.bot_data["admin_username"] = context.args[0]
            await update.message.reply_text(text="تم تغيير معرف التواصل بنجاح ✅")
        except Exception as e:
            await update.message.reply_text(
                text=(
                    "خطأ أثناء تغيير معرف التواصل، تأكد من استخدام الأمر بالشكل الصحيح:\n"
                    "/change_contact abcdeffad\n\n"
                    "<b><i>ملاحظة: </i></b> لا تضغ قبل المعرف الرمز @"
                )
            )


async def inits(app: Application):
    bot: Bot = app.bot
    await bot.set_my_commands(
        commands=[
            BotCommand("start", "welcome message and options menu"),
            BotCommand("menu", "options menu"),
            BotCommand("help", "bot commands description"),
        ],
    )


def build_app() -> Application:
    defaults = Defaults(parse_mode=ParseMode.HTML)
    persistence = PicklePersistence("data")
    application = (
        Application.builder()
        .token(Config.BOT_TOKEN)
        .defaults(defaults)
        .persistence(persistence)
        .post_init(inits)
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("menu", menu))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(CallbackQueryHandler(on_callback))
    application.add_handler(CommandHandler("change_link", change_link))
    application.add_handler(CommandHandler("change_contact", change_contact))

    return application


def main() -> None:
    app = build_app()
    logger.info("Starting polling…")
    app.run_polling(close_loop=False)


if __name__ == "__main__":
    main()
