import os
from bot_class import ChatBot


TOKEN = os.environ.get("VK_TOKEN", "vk1.a.SgGWN5picl_1C89TzE0TfxRm06N4J_QTDVEPujxQg16kmP2bEPoE6N8l-UFDMlZ8VKjuwEEoCG6wAbbJsHYtR7ev3HoxeV6p5hC8a8igsntUO6iZFjZe9wd4-qQr6BXkcq1B82VIu32vhEZXYv1QeZagiQeJ0BZOmRjllCnBkdcO7PUU1om8ZWoMLAKXWIGx_x004r5or3WC82muw8gMGQ")

if __name__ == "__main__":
    bot = ChatBot(token=TOKEN)
    bot.run()