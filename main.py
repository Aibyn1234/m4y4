#!/usr/bin/python

# This is a simple echo bot using the decorator mechanism.
# It echoes any incoming text messages.
import datetime
import telebot
import sqlite3 
import random
from confing import *

ID = 5538979680

bot = telebot.TeleBot(API_TOKEN)


# Handle '/start' and '/help'
@bot.message_handler(commands=['help', 'start'])
def send_welcome(message):
    bot.reply_to(message, """\
Привет, я echobot.
Я здесь, чтобы ответить вам тем же. Просто скажите что-нибудь приятное, и я отвечу вам тем же!\
""")
    
@bot.message_handler(commands=['history'])
def handle_history(message):
    if message.from_user.id != ID:
        bot.reply_to(message, "У вас нету доступа")
        return
    
    con = sqlite3.connect('history_db.db')
    cur = con.cursor()
    rows = cur.execute("SELECT text, date FROM history").fetchall()
    con.close()

    bot.send_message(message.chat.id, "\n".join(map(lambda row: "\n".join(row), rows)))

@bot.message_handler(commands=['game'])
def handle_game(message):
    d = random.choice(["Орел", "Решка"])
    bot.send_message(message.chat.id, d)

@bot.message_handler(commands=['clear'])
def handle_clear(message):
    if message.from_user.id != ID:
        bot.reply_to(message, "У вас нет доступа")
        return

    con = sqlite3.connect('history_db.db')
    cur = con.cursor()
    cur.execute("DELETE FROM history")
    con.commit()
    con.close()

    bot.send_message(message.chat.id, "История очищена.")



# Handle all other messages with content_type 'text' (content_types defaults to ['text'])
@bot.message_handler(func=lambda message: True)
def echo_message(message):
    text =  message.text
    date = datetime.datetime.fromtimestamp(message.date)
    chat_id = message.chat.id
    user_id = message.from_user.id

    con = sqlite3.connect('history_db.db')
    with con:
        con.execute("INSERT INTO history (text, date, chat_id, user_id) VALUES (?, ?, ?, ?)", (text, date, chat_id, user_id))
        con.commit()
    bot.reply_to(message, message.text)


bot.infinity_polling()
