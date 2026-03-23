from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ВСТАВЬ СЮДА НОВЫЙ ТОКЕН (после /revoke)
TOKEN = "8647860065:AAGwl-3VKnkTXTjtv0chpp764yiMS0R5Ox0"

menu = ReplyKeyboardMarkup(
    [
        ["📈 Вклад", "💳 Кредит (аннуитет)"],
        ["📊 Кредит (дифференцированный)"]
    ],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Выберите тип расчета:",
        reply_markup=menu
    )

def deposit(amount, rate, years):
    return amount * (1 + rate / 100 * years)

def annuity(amount, rate, months):
    monthly_rate = rate / 100 / 12
    payment = amount * (monthly_rate * (1 + monthly_rate) ** months) / ((1 + monthly_rate) ** months - 1)
    total = payment * months
    return payment, total

def differentiated(amount, rate, months):
    principal = amount / months
    monthly_rate = rate / 100 / 12

    payments = []
    total = 0

    for i in range(months):
        interest = (amount - principal * i) * monthly_rate
        payment = principal + interest
        payments.append(payment)
        total += payment

    return payments, total

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    try:
        if text == "📈 Вклад":
            context.user_data["mode"] = "deposit"
            await update.message.reply_text("Введите: сумма ставка срок(лет)")

        elif text == "💳 Кредит (аннуитет)":
            context.user_data["mode"] = "annuity"
            await update.message.reply_text("Введите: сумма ставка срок(месяцев)")

        elif text == "📊 Кредит (дифференцированный)":
            context.user_data["mode"] = "diff"
            await update.message.reply_text("Введите: сумма ставка срок(месяцев)")

        else:
            mode = context.user_data.get("mode")

            amount, rate, term = map(float, text.split())

            if mode == "deposit":
                result = deposit(amount, rate, term)
                await update.message.reply_text(
                    f"💰 Итог: {result:.2f}\n📈 Прибыль: {result - amount:.2f}"
                )

            elif mode == "annuity":
                payment, total = annuity(amount, rate, int(term))
                await update.message.reply_text(
                    f"💳 Платеж: {payment:.2f}\n📊 Всего: {total:.2f}\n💸 Переплата: {total - amount:.2f}"
                )

            elif mode == "diff":
                payments, total = differentiated(amount, rate, int(term))
                await update.message.reply_text(
                    f"📊 Первый платеж: {payments[0]:.2f}\n"
                    f"📊 Последний платеж: {payments[-1]:.2f}\n"
                    f"💸 Всего: {total:.2f}\n"
                    f"Переплата: {total - amount:.2f}"
                )

    except:
        await update.message.reply_text("Ошибка ввода. Формат: сумма ставка срок")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()