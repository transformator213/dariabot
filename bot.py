import requests
import time
import json

TOKEN = "8249867060:AAE5eqL3W3lWNEOsJ9I7ArzDUzuorg59rUI"  # <<< встав токен
SITE_URL = "https://example.com/quest"  # <<< встав свій сайт
URL = f"https://api.telegram.org/bot{TOKEN}/"

# Пам'ятаємо крок для кожного чату
state = {}  # chat_id -> step

def api(method, **params):
    return requests.post(URL + method, data=params).json()

def send_msg(chat_id, text, reply_markup=None):
    data = {"chat_id": chat_id, "text": text}
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup, ensure_ascii=False)
    return api("sendMessage", **data)

def inline_keyboard(rows):
    # rows = [[("Text","data"), ...], [...]]
    return {
        "inline_keyboard": [
            [{"text": t, "callback_data": d} for (t, d) in row] for row in rows
        ]
    }

def start_screen(chat_id):
    kb = inline_keyboard([[("▶️ Старт", "start")]])
    send_msg(chat_id, "Привіт! Я твій святковий бот  🎉\nНатискай «Старт»!", kb)

def ask_name(chat_id):
    kb = inline_keyboard([
        [("Даша", "name_Даша"), ("Оля", "name_Оля")],
        [("Аня", "name_Аня"), ("Катюша", "name_Катюша")]
    ])
    send_msg(chat_id,
             "Вітаю! Я святковий бот Жужа, я спеціально створений для твого дня народження 🎂\n"
             "Давай знайомитись — як тебе звати?", kb)

def after_name(chat_id, name):
    if name == "Даша":
        send_msg(chat_id, "Канєшно ти Даша! 💙 Цей бот тільки для тебе створений — більше у Вадіма немає ніяких дівчат 😉")
    else:
        send_msg(chat_id, f"Ого, {name}? Але сьогодні головна — Дашенька! Не обманюй більше! 😉")
    ask_age(chat_id)

def ask_age(chat_id):
    kb = inline_keyboard([
        [("18", "age_18"), ("19", "age_19"), ("20", "age_20")]
    ])
    send_msg(chat_id, "Добре, Даша, скільки тобі виповнилося сьогодні років?", kb)

def after_age(chat_id, age):
    if age == "18":
        send_msg(chat_id, "18 — ого, ти вже можеш пити алкоголь 🥂")
    elif age == "19":
        send_msg(chat_id, "19 — ще малесенька дівчинка 😇")
    else:
        send_msg(chat_id, "20 — саме то, ти вже доросла 💫")
    send_msg(chat_id, "Добре, Дашенька, приємно познайомитись! Тепер ще пару питань — і ти дістанешся до свого призу 🎁")
    ask_hard(chat_id)

def ask_hard(chat_id):
    # Всі варіанти будуть зараховані як правильні
    kb = inline_keyboard([
        [("42342342", "hard_ok"), ("234234", "hard_ok")],
        [("я малесенька дівчинка🌸", "hard_ok"), ("Я не знаю😭", "hard_ok")]
    ])
    send_msg(chat_id,
             "Дуже важке питання 🤓\n"
             "Скільки атомів розпаду у... азоті натрію 5-го покоління за 123 століття? \n"
             "Обери відповідь:", kb)

def ask_rice(chat_id):
    kb = inline_keyboard([
        [("Розрізати пакет і висипати рис у воду", "rice_right")],
        [("Пакет одразу у воду", "rice_wrong")]
    ])
    send_msg(chat_id,
             "Кухонна мудрість 🍚\n"
             "Як правильно варити рис?", kb)

def final_step(chat_id):
    send_msg(chat_id,
             "Супер, Дашенька! Ти відповіла на все правильно — я завжди знав, що ти у мене розумничка 💖\n\n"
             f"Але ще не розслабляйся — квест продовжується тут: {SITE_URL}\n"
             "Переходь за лінком і рухайся далі!")

def handle_message(update):
    # Текстові/сервісні — просто показуємо старт
    msg = update.get("message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    text = (msg.get("text") or "").strip().lower()

    # 1-й контакт
    if chat_id not in state:
        state[chat_id] = "start"
        start_screen(chat_id)
        return

    if text == "/start":
        state[chat_id] = "start"
        start_screen(chat_id)

def handle_callback(update):
    cb = update.get("callback_query")
    if not cb:
        return
    chat_id = cb["message"]["chat"]["id"]
    data = cb["data"]

    # start -> ask_name
    if data == "start":
        state[chat_id] = "ask_name"
        ask_name(chat_id)
        api("answerCallbackQuery", callback_query_id=cb["id"])
        return

    # name selected
    if data.startswith("name_"):
        name = data.split("_", 1)[1]
        state[chat_id] = "ask_age"
        after_name(chat_id, name)
        api("answerCallbackQuery", callback_query_id=cb["id"])
        return

    # age selected
    if data.startswith("age_"):
        age = data.split("_", 1)[1]
        state[chat_id] = "hard"
        after_age(chat_id, age)
        api("answerCallbackQuery", callback_query_id=cb["id"])
        return

    # hard question (усі правильні)
    if data == "hard_ok":
        state[chat_id] = "rice"
        send_msg(chat_id, "✅ Правильно! (ну звісно ж 😎)")
        ask_rice(chat_id)
        api("answerCallbackQuery", callback_query_id=cb["id"])
        return

    # rice question
    if data == "rice_right":
        state[chat_id] = "final"
        send_msg(chat_id, "✅ Абсолютно вірно!")
        final_step(chat_id)
        api("answerCallbackQuery", callback_query_id=cb["id"])
        return

    if data == "rice_wrong":
        send_msg(chat_id, "Ні, так не робимо 😅 Правильний варіант — розрізати пакет і висипати рис у воду.")
        # Перекидаємо клавіатуру ще раз
        ask_rice(chat_id)
        api("answerCallbackQuery", callback_query_id=cb["id"])
        return

def main():
    last_update_id = 0
    while True:
        try:
            resp = requests.get(URL + "getUpdates", params={"offset": last_update_id + 1, "timeout": 25}, timeout=30)
            data = resp.json()
        except Exception:
            time.sleep(1)
            continue

        for upd in data.get("result", []):
            last_update_id = upd["update_id"]

            if "callback_query" in upd:
                handle_callback(upd)
            elif "message" in upd:
                handle_message(upd)

        time.sleep(0.5)

if __name__ == "__main__":
    main()
