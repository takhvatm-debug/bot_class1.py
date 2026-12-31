import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor

from faq_data import FAQ
from functions import save_history


class ChatBot:


    def __init__(self, token):
        self.token = token
        self.vk_session = vk_api.VkApi(token=token)
        self.vk = self.vk_session.get_api()
        self.longpoll = VkLongPoll(self.vk_session)

        self.user_states = {}



    def main_menu_keyboard(self):

        kb = VkKeyboard(one_time=False)
        kb.add_button(" Выбрать категорию", color=VkKeyboardColor.PRIMARY,
                      payload={"cmd": "categories"})
        kb.add_line()
        kb.add_button("❓ Помощь", color=VkKeyboardColor.SECONDARY,
                      payload={"cmd": "help"})
        kb.add_button(" Моя статистика", color=VkKeyboardColor.SECONDARY,
                      payload={"cmd": "stats"})
        return kb

    def categories_keyboard(self):

        kb = VkKeyboard(one_time=False)
        for category in FAQ.keys():
            kb.add_button(category, color=VkKeyboardColor.PRIMARY,
                          payload={"cmd": "category", "value": category})
            kb.add_line()
        kb.add_button("⬅ В меню", color=VkKeyboardColor.NEGATIVE,
                      payload={"cmd": "menu"})
        return kb

    def questions_keyboard(self, category):

        kb = VkKeyboard(one_time=False)
        for question in FAQ[category].keys():
            # payload ограничен 255 символами — используем индекс вопроса
            idx = list(FAQ[category].keys()).index(question)
            kb.add_button(question, color=VkKeyboardColor.PRIMARY,
                          payload={"cmd": "question", "value": idx})
            kb.add_line()
        kb.add_button("⬅ К категориям", color=VkKeyboardColor.NEGATIVE,
                      payload={"cmd": "categories"})
        return kb

    def back_keyboard(self):

        kb = VkKeyboard(one_time=False)
        kb.add_button("⬅ К категориям", color=VkKeyboardColor.NEGATIVE,
                      payload={"cmd": "categories"})
        kb.add_button(" В меню", color=VkKeyboardColor.SECONDARY,
                      payload={"cmd": "menu"})
        return kb



    def send_message(self, user_id, text, keyboard=None):

        params = {
            "user_id": user_id,
            "message": text,
            "random_id": 0,
        }
        if keyboard is not None:
            params["keyboard"] = keyboard.get_keyboard()
        self.vk.messages.send(**params)



    def handle_menu(self, user_id):
        text = (
            " Здравствуйте! Я бот-помощник.\n"
            "Выберите действие на клавиатуре ниже или нажмите кнопку."
        )
        self.send_message(user_id, text, self.main_menu_keyboard())

    def handle_categories(self, user_id):
        text = " Выберите категорию вопросов:"
        self.send_message(user_id, text, self.categories_keyboard())

    def handle_category(self, user_id, category):
        if category not in FAQ:
            self.send_message(user_id, "Категория не найдена.", self.main_menu_keyboard())
            return
        self.user_states[user_id] = {"category": category}
        text = f"Категория «{category}». Выберите вопрос:"
        self.send_message(user_id, text, self.questions_keyboard(category))

    def handle_question(self, user_id, idx):
        state = self.user_states.get(user_id)
        if not state or "category" not in state:
            self.send_message(user_id, "Сначала выберите категорию.",
                              self.main_menu_keyboard())
            return
        category = state["category"]
        questions = list(FAQ[category].keys())
        try:
            idx = int(idx)
            question = questions[idx]
        except (ValueError, IndexError):
            self.send_message(user_id, "Вопрос не найден.", self.main_menu_keyboard())
            return

        answer = FAQ[category][question]
        text = f" {question}\n\n {answer}"
        self.send_message(user_id, text, self.back_keyboard())
        # сохраняем как "вопрос -> ответ"
        save_history(user_id, f"[{category}] {question}", answer)

    def handle_help(self, user_id):
        text = (
            " Помощь по боту:\n"
            "1. Нажмите «Выбрать категорию».\n"
            "2. Выберите тему.\n"
            "3. Выберите вопрос — получите ответ.\n"
            "4. Для возврата используйте кнопки «К категориям» и «В меню».\n\n"
            "Бот сохраняет историю общения для каждого пользователя отдельно."
        )
        self.send_message(user_id, text, self.main_menu_keyboard())

    def handle_stats(self, user_id):
        from functions import get_user_stats
        count = get_user_stats(user_id)
        text = f" Ваша статистика:\nВсего записей в истории: {count}"
        self.send_message(user_id, text, self.main_menu_keyboard())



    def dispatch(self, user_id, text, payload):

        cmd = payload.get("cmd") if payload else None
        value = payload.get("value") if payload else None

        if cmd == "menu" or (text and text.lower() in ("меню", "начать", "start", "привет")):
            self.handle_menu(user_id)
            return "menu"
        if cmd == "categories":
            self.handle_categories(user_id)
            return "categories"
        if cmd == "category" and value:
            self.handle_category(user_id, value)
            return f"category:{value}"
        if cmd == "question" and value is not None:
            self.handle_question(user_id, value)
            return f"question:{value}"
        if cmd == "help" or (text and text.lower() == "помощь"):
            self.handle_help(user_id)
            return "help"
        if cmd == "stats":
            self.handle_stats(user_id)
            return "stats"


        self.send_message(
            user_id,
            " Не понял команду. Воспользуйтесь кнопками меню.",
            self.main_menu_keyboard(),
        )
        return "unknown"



    def run(self):
        print("Бот запущен. Ожидание сообщений...")
        for event in self.longpoll.listen():
            if event.type == VkEventType.MESSAGE_NEW and event.to_me:
                user_id = event.user_id
                text = event.text
                payload = event.payload
                try:
                    action = self.dispatch(user_id, text, payload)

                    if not payload and text:
                        save_history(user_id, text,
                                     f"[действие: {action}]")
                except Exception as e:
                    print(f"Ошибка: {e}")
                    self.send_message(
                        user_id,
                        "⚠ Произошла ошибка. Попробуйте ещё раз.",
                        self.main_menu_keyboard(),
                    )