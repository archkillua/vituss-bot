from telebot import TeleBot, types
import telebot
import json
import os
from datetime import datetime

bot = telebot.TeleBot('8581259411:AAHq4zPVDjdRsp82zGbGpDugFi-7nx5Pm_c')

TON_RATE = 170
STAR_RATE = 1.5

ORDERS_FILE = 'orders.json'
MANAGER_USERNAME = '@Artr1x'

BRAWL_STARS_PRICES = {
    'brawl_pass_plus': 1199,
    'brawl_pass': 999,
    'pro_pass': 2400,
    'crystals_30': 300,
    'crystals_80': 650,
    'crystals_170': 1149,
    'crystals_360': 2100,
    'crystals_950': 4700,
    'crystals_2000': 9100
}

CLASH_ROYALE_PRICES = {
    'pass_royale': 1300,
    'crystals_80': 249,
    'crystals_500': 649,
    'crystals_1200': 1149,
    'crystals_2500': 2200,
    'crystals_14000': 9500
}

PUBG_PRICES = {
    'uc_60': 210,
    'uc_325': 580,
    'uc_660': 1000,
    'uc_1800': 2149,
    'uc_3850': 4200,
    'uc_8100': 8400
}

def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_orders(orders):
    with open(ORDERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    chat_id = message.chat.id

    text = '''👋Добро пожаловать путник👋 

             Это шоп витуса 

📨 Тут ты можешь купить TON, звезды и другие виды валют и подарков в Telegram 📨 

⬇️ Если тебе это интересно, выбирай кнопку ниже и покупай удобно вместе с Vitus Shop ⬇️'''

    games = types.InlineKeyboardButton(text="🎮 Донат в игры 🎮", callback_data="games_data")
    tons = types.InlineKeyboardButton(text="💹 Купить TON 💹", callback_data="tons_data")
    stars = types.InlineKeyboardButton(text="⭐ Купить звезды ⭐", callback_data="stars_data")
    nfts = types.InlineKeyboardButton(text="🎁 Купить NFT подарки 🎁", callback_data="nfts_data")

    markup.add(tons)
    markup.add(stars)
    markup.add(nfts)
    markup.add(games)

    try:
        with open('logo.jpg', 'rb') as photo:
            bot.send_photo(chat_id, photo=photo, caption=text, reply_markup=markup)
    except FileNotFoundError:
        bot.send_message(chat_id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    try:
        if call.data == 'tons_data':
            show_ton_purchase_menu(call)
            
        elif call.data == 'stars_data':
            show_stars_purchase_menu(call)
            
        elif call.data == 'nfts_data':
            show_nfts_instruction(call)
            
        elif call.data == 'nfts_continue':
            ask_nft_link(call.message)
            
        elif call.data == 'games_data':
            show_games_menu(call)
            
        elif call.data == 'bs':
            show_brawl_stars_menu(call)
            
        elif call.data == 'clash':
            show_clash_royale_menu(call)
            
        elif call.data == 'pubg':
            show_pubg_menu(call)
            
        elif call.data.startswith('bs_'):
            product_id = call.data[3:]
            price = BRAWL_STARS_PRICES.get(product_id)
            product_name = get_brawl_stars_product_name(product_id)
            show_game_payment_menu(call, 'Brawl Stars', product_name, price)
            
        elif call.data.startswith('cr_'):
            product_id = call.data[3:]
            price = CLASH_ROYALE_PRICES.get(product_id)
            product_name = get_clash_royale_product_name(product_id)
            show_game_payment_menu(call, 'Clash Royale', product_name, price)
            
        elif call.data.startswith('pubg_'):
            product_id = call.data[5:]
            price = PUBG_PRICES.get(product_id)
            product_name = get_pubg_product_name(product_id)
            show_game_payment_menu(call, 'PUBG', product_name, price)
            
        elif call.data.startswith('buy_ton_'):
            amount = float(call.data.split('_')[2])
            show_ton_payment_menu(call, amount)
            
        elif call.data.startswith('buy_star_'):
            amount = int(call.data.split('_')[2])
            show_star_payment_menu(call, amount)
            
        elif call.data.startswith('custom_'):
            currency = call.data.split('_')[1]
            ask_custom_amount(call.message, currency)
            
        elif call.data.startswith('confirm_'):
            parts = call.data.split('_')
            if len(parts) == 3:
                currency = parts[1]
                amount = float(parts[2]) if currency == 'ton' else int(parts[2])
                process_payment(call, currency, amount)
            elif len(parts) == 4:
                game = parts[1]
                product_id = parts[2]
                process_game_payment(call, game, product_id)
            
        elif call.data.startswith('cancel_'):
            bot.answer_callback_query(call.id, "Покупка отменена")
            start_from_callback(call)
            
        elif call.data == 'back':
            start_from_callback(call)
            
        elif call.data == 'back_to_games':
            show_games_menu(call)
            
    except Exception as e:
        print(f"Error in callback_handler: {e}")
        bot.answer_callback_query(call.id, "Произошла ошибка. Попробуйте еще раз.")

def show_games_menu(call):
    markup = types.InlineKeyboardMarkup()
    
    bs_btn = types.InlineKeyboardButton(text="🎮 Brawl Stars", callback_data="bs")
    clash_btn = types.InlineKeyboardButton(text="🎮 Clash Royale", callback_data="clash")
    pubg_btn = types.InlineKeyboardButton(text="🎮 PUBG", callback_data="pubg")
    back_btn = types.InlineKeyboardButton(text="🔙 Назад", callback_data="back")
    
    markup.add(bs_btn, clash_btn)
    markup.add(pubg_btn)
    markup.add(back_btn)
    
    caption = "🎮 **Донат в игры**\n\nВыберите игру для покупки доната:"
    
    try:
        with open('donate.jpg', 'rb') as photo:
            bot.edit_message_media(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                media=types.InputMediaPhoto(photo, caption=caption, parse_mode='Markdown'),
                reply_markup=markup
            )
    except FileNotFoundError:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )

def show_brawl_stars_menu(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        types.InlineKeyboardButton("Brawl Pass + - 1199₽", callback_data="bs_brawl_pass_plus"),
        types.InlineKeyboardButton("Brawl Pass - 999₽", callback_data="bs_brawl_pass"),
        types.InlineKeyboardButton("Pro Pass - 2400₽", callback_data="bs_pro_pass"),
        types.InlineKeyboardButton("30 кристаллов - 300₽", callback_data="bs_crystals_30"),
        types.InlineKeyboardButton("80 кристаллов - 650₽", callback_data="bs_crystals_80"),
        types.InlineKeyboardButton("170 кристаллов - 1149₽", callback_data="bs_crystals_170"),
        types.InlineKeyboardButton("360 кристаллов - 2100₽", callback_data="bs_crystals_360"),
        types.InlineKeyboardButton("950 кристаллов - 4700₽", callback_data="bs_crystals_950"),
        types.InlineKeyboardButton("2000 кристаллов - 9100₽", callback_data="bs_crystals_2000"),
    ]
    
    for i in range(0, len(buttons), 2):
        if i+1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    back_btn = types.InlineKeyboardButton(text="🔙 Назад к играм", callback_data="back_to_games")
    markup.add(back_btn)
    
    caption = "🎮 **Brawl Stars**\n\nВыберите товар для покупки:"
    
    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )

def show_clash_royale_menu(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        types.InlineKeyboardButton("Pass Royale - 1300₽", callback_data="cr_pass_royale"),
        types.InlineKeyboardButton("80 кристаллов - 249₽", callback_data="cr_crystals_80"),
        types.InlineKeyboardButton("500 кристаллов - 649₽", callback_data="cr_crystals_500"),
        types.InlineKeyboardButton("1200 кристаллов - 1149₽", callback_data="cr_crystals_1200"),
        types.InlineKeyboardButton("2500 кристаллов - 2200₽", callback_data="cr_crystals_2500"),
        types.InlineKeyboardButton("14000 кристаллов - 9500₽", callback_data="cr_crystals_14000"),
    ]
    
    for i in range(0, len(buttons), 2):
        if i+1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    back_btn = types.InlineKeyboardButton(text="🔙 Назад к играм", callback_data="back_to_games")
    markup.add(back_btn)
    
    caption = "🎮 **Clash Royale**\n\nВыберите товар для покупки:"
    
    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )

def show_pubg_menu(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        types.InlineKeyboardButton("60 UC - 210₽", callback_data="pubg_uc_60"),
        types.InlineKeyboardButton("325 UC - 580₽", callback_data="pubg_uc_325"),
        types.InlineKeyboardButton("660 UC - 1000₽", callback_data="pubg_uc_660"),
        types.InlineKeyboardButton("1800 UC - 2149₽", callback_data="pubg_uc_1800"),
        types.InlineKeyboardButton("3850 UC - 4200₽", callback_data="pubg_uc_3850"),
        types.InlineKeyboardButton("8100 UC - 8400₽", callback_data="pubg_uc_8100"),
    ]
    
    for i in range(0, len(buttons), 2):
        if i+1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    back_btn = types.InlineKeyboardButton(text="🔙 Назад к играм", callback_data="back_to_games")
    markup.add(back_btn)
    
    caption = "🎮 **PUBG**\n\nВыберите товар для покупки:"
    
    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )

def get_brawl_stars_product_name(product_id):
    names = {
        'brawl_pass_plus': 'Brawl Pass +',
        'brawl_pass': 'Brawl Pass',
        'pro_pass': 'Pro Pass',
        'crystals_30': '30 кристаллов',
        'crystals_80': '80 кристаллов',
        'crystals_170': '170 кристаллов',
        'crystals_360': '360 кристаллов',
        'crystals_950': '950 кристаллов',
        'crystals_2000': '2000 кристаллов'
    }
    return names.get(product_id, product_id)

def get_clash_royale_product_name(product_id):
    names = {
        'pass_royale': 'Pass Royale',
        'crystals_80': '80 кристаллов',
        'crystals_500': '500 кристаллов',
        'crystals_1200': '1200 кристаллов',
        'crystals_2500': '2500 кристаллов',
        'crystals_14000': '14000 кристаллов'
    }
    return names.get(product_id, product_id)

def get_pubg_product_name(product_id):
    names = {
        'uc_60': '60 UC',
        'uc_325': '325 UC',
        'uc_660': '660 UC',
        'uc_1800': '1800 UC',
        'uc_3850': '3850 UC',
        'uc_8100': '8100 UC'
    }
    return names.get(product_id, product_id)

def show_game_payment_menu(call, game, product_name, price):
    markup = types.InlineKeyboardMarkup()
    
    game_key = {
        'Brawl Stars': 'bs',
        'Clash Royale': 'cr',
        'PUBG': 'pubg'
    }.get(game)
    
    product_id = None
    if game == 'Brawl Stars':
        for key, name in {
            'brawl_pass_plus': 'Brawl Pass +',
            'brawl_pass': 'Brawl Pass',
            'pro_pass': 'Pro Pass',
            'crystals_30': '30 кристаллов',
            'crystals_80': '80 кристаллов',
            'crystals_170': '170 кристаллов',
            'crystals_360': '360 кристаллов',
            'crystals_950': '950 кристаллов',
            'crystals_2000': '2000 кристаллов'
        }.items():
            if name == product_name:
                product_id = key
                break
    elif game == 'Clash Royale':
        for key, name in {
            'pass_royale': 'Pass Royale',
            'crystals_80': '80 кристаллов',
            'crystals_500': '500 кристаллов',
            'crystals_1200': '1200 кристаллов',
            'crystals_2500': '2500 кристаллов',
            'crystals_14000': '14000 кристаллов'
        }.items():
            if name == product_name:
                product_id = key
                break
    elif game == 'PUBG':
        for key, name in {
            'uc_60': '60 UC',
            'uc_325': '325 UC',
            'uc_660': '660 UC',
            'uc_1800': '1800 UC',
            'uc_3850': '3850 UC',
            'uc_8100': '8100 UC'
        }.items():
            if name == product_name:
                product_id = key
                break
    
    if not product_id:
        bot.answer_callback_query(call.id, "Ошибка: товар не найден")
        return
    
    confirm_btn = types.InlineKeyboardButton(
        f"✅ Подтвердить покупку - {price}₽", 
        callback_data=f"confirm_{game_key}_{product_id}"
    )
    cancel_btn = types.InlineKeyboardButton("❌ Отмена", callback_data=f"cancel_{game_key}")
    
    markup.add(confirm_btn)
    markup.add(cancel_btn)
    
    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=f"📋 **Подтверждение заказа**\n\n"
                   f"🎮 **Игра:** {game}\n"
                   f"🛒 **Товар:** {product_name}\n"
                   f"💰 **Стоимость:** **{price}₽**\n\n"
                   f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"📋 **Подтверждение заказа**\n\n"
                 f"🎮 **Игра:** {game}\n"
                 f"🛒 **Товар:** {product_name}\n"
                 f"💰 **Стоимость:** **{price}₽**\n\n"
                 f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )

def process_game_payment(call, game_key, product_id):
    user_id = call.from_user.id
    username = call.from_user.username
    first_name = call.from_user.first_name
    last_name = call.from_user.last_name
    
    game_names = {'bs': 'Brawl Stars', 'cr': 'Clash Royale', 'pubg': 'PUBG'}
    game = game_names.get(game_key, game_key)
    
    price = 0
    product_name = ""
    
    if game == 'Brawl Stars':
        price = BRAWL_STARS_PRICES.get(product_id, 0)
        product_name = get_brawl_stars_product_name(product_id)
    elif game == 'Clash Royale':
        price = CLASH_ROYALE_PRICES.get(product_id, 0)
        product_name = get_clash_royale_product_name(product_id)
    elif game == 'PUBG':
        price = PUBG_PRICES.get(product_id, 0)
        product_name = get_pubg_product_name(product_id)
    
    if price == 0:
        bot.answer_callback_query(call.id, "Ошибка: товар не найден")
        return
    
    order_id = f"game_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    order = {
        'order_id': order_id,
        'user_id': user_id,
        'username': username if username else "нет username",
        'first_name': first_name if first_name else "",
        'last_name': last_name if last_name else "",
        'product': f"{product_name} ({game})",
        'game': game,
        'product_id': product_id,
        'price': price,
        'status': 'ожидает оплаты',
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'contact': f"@{username}" if username else f"ID: {user_id}",
        'type': 'game'
    }
    
    orders = load_orders()
    orders[order_id] = order
    save_orders(orders)
    
    bot.answer_callback_query(call.id, "✅ Заказ создан! Свяжитесь с менеджером")
    
    bot.send_message(
        call.message.chat.id,
        f"🎉 **Заказ создан успешно!**\n\n"
        f"📋 **Номер заказа:** #{order_id[:8]}\n"
        f"🎮 **Игра:** {game}\n"
        f"🛒 **Товар:** {product_name}\n"
        f"💰 **Сумма к оплате:** {price}₽\n\n"
        f"👨‍💼 **Для оплаты свяжитесь с менеджером:** {MANAGER_USERNAME}\n\n"
        f"📝 **При обращении укажите номер заказа:** #{order_id[:8]}\n"
        f"🎮 **Название игры:** {game}\n"
        f"💬 **Ваш username для связи:** @{username if username else 'не указан'}",
        parse_mode='Markdown'
    )
    
    send_order_notification(order)

def show_nfts_instruction(call):
    markup = types.InlineKeyboardMarkup()
    
    continue_btn = types.InlineKeyboardButton(text="✅ Продолжить", callback_data="nfts_continue")
    back_btn = types.InlineKeyboardButton(text="🔙 Назад", callback_data="back")
    
    markup.add(continue_btn)
    markup.add(back_btn)
    
    instruction = '''🎁 **Покупка NFT подарков**

Для покупки NFT подарков в Telegram:

1. 📲 **Перейдите в бота:** @portals или @mrkt
2. 🎁 **Выберите понравившийся подарок**
3. 🔗 **Скопируйте ссылку** на этот подарок
4. 📨 **Отправьте ссылку** в этот бот

Наш менеджер свяжется с вами для оформления покупки.

Нажмите "Продолжить", чтобы отправить ссылку на подарок.'''
    
    try:
        with open('nfts.jpg', 'rb') as photo:
            bot.edit_message_media(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                media=types.InputMediaPhoto(photo, caption=instruction, parse_mode='Markdown'),
                reply_markup=markup
            )
    except FileNotFoundError:
        try:
            bot.edit_message_caption(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                caption=instruction,
                parse_mode='Markdown',
                reply_markup=markup
            )
        except:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=instruction,
                parse_mode='Markdown',
                reply_markup=markup
            )

def ask_nft_link(message):
    chat_id = message.chat.id if hasattr(message, 'chat') else message.message.chat.id
    
    text = "🔗 **Отправьте ссылку на NFT подарок из бота @portals или @mrkt**\n\nПримеры ссылок:\n• https://t.me/portals/123456\n• https://t.me/mrkt/789012"
    
    sent_msg = bot.send_message(chat_id, text, parse_mode='Markdown')
    bot.register_next_step_handler(sent_msg, process_nft_link)

def process_nft_link(message):
    nft_link = message.text.strip()
    
    if not nft_link:
        bot.send_message(message.chat.id, "❌ Вы не отправили ссылку. Попробуйте еще раз.")
        return
    
    if not any(domain in nft_link for domain in ['t.me', 'telegram.me', 'portals', 'mrkt']):
        bot.send_message(message.chat.id, "❌ Кажется, это не ссылка на подарок из @portals или @mrkt. Отправьте правильную ссылку.")
        return
    
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name
    
    order_id = f"nft_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    order = {
        'order_id': order_id,
        'user_id': user_id,
        'username': username if username else "нет username",
        'first_name': first_name if first_name else "",
        'last_name': last_name if last_name else "",
        'product': 'NFT подарок',
        'nft_link': nft_link,
        'status': 'ожидает оценки',
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'contact': f"@{username}" if username else f"ID: {user_id}",
        'type': 'nft'
    }
    
    orders = load_orders()
    orders[order_id] = order
    save_orders(orders)
    
    bot.send_message(
        message.chat.id,
        f"✅ **Ссылка на NFT получена!**\n\n"
        f"📋 **Номер заказа:** #{order_id[:8]}\n"
        f"🔗 **Ваша ссылка:** {nft_link[:50]}...\n\n"
        f"👨‍💼 **Менеджер свяжется с вами** для уточнения деталей и расчета стоимости.\n"
        f"💬 **Менеджер:** {MANAGER_USERNAME}\n\n"
        f"📝 **При обращении укажите номер заказа:** #{order_id[:8]}",
        parse_mode='Markdown'
    )
    
    send_order_notification(order)

def show_ton_purchase_menu(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        types.InlineKeyboardButton("1 TON - 170₽", callback_data="buy_ton_1"),
        types.InlineKeyboardButton("5 TON - 850₽", callback_data="buy_ton_5"),
        types.InlineKeyboardButton("10 TON - 1,700₽", callback_data="buy_ton_10"),
        types.InlineKeyboardButton("50 TON - 8,500₽", callback_data="buy_ton_50"),
        types.InlineKeyboardButton("100 TON - 17,000₽", callback_data="buy_ton_100"),
        types.InlineKeyboardButton("Другое количество", callback_data="custom_ton")
    ]
    
    for i in range(0, len(buttons), 2):
        if i+1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back"))
    
    caption = f'''💹 **Покупка TON**

📊 **Курс:** 1 TON = {TON_RATE}₽

💰 **Выберите количество TON для покупки:**

• 1 TON = 170₽
• 5 TON = 850₽  
• 10 TON = 1,700₽
• 50 TON = 8,500₽
• 100 TON = 17,000₽

📝 Или укажите своё количество TON'''

    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=caption,
                parse_mode='Markdown',
                reply_markup=markup
            )
        except Exception as e:
            print(f"Error editing message: {e}")
            bot.send_message(
                call.message.chat.id,
                caption,
                parse_mode='Markdown',
                reply_markup=markup
            )

def show_stars_purchase_menu(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        types.InlineKeyboardButton("100 ⭐ - 150₽", callback_data="buy_star_100"),
        types.InlineKeyboardButton("500 ⭐ - 750₽", callback_data="buy_star_500"),
        types.InlineKeyboardButton("1,000 ⭐ - 1,500₽", callback_data="buy_star_1000"),
        types.InlineKeyboardButton("5,000 ⭐ - 7,500₽", callback_data="buy_star_5000"),
        types.InlineKeyboardButton("10,000 ⭐ - 15,000₽", callback_data="buy_star_10000"),
        types.InlineKeyboardButton("Другое количество", callback_data="custom_star")
    ]
    
    for i in range(0, len(buttons), 2):
        if i+1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back"))
    
    caption = f'''⭐ **Покупка Telegram Stars**

📊 **Курс:** 1 ⭐ = {STAR_RATE}₽

💰 **Выберите количество звезд для покупки:**

• 100 ⭐ = 150₽
• 500 ⭐ = 750₽  
• 1,000 ⭐ = 1,500₽
• 5,000 ⭐ = 7,500₽
• 10,000 ⭐ = 15,000₽

📝 Или укажите своё количество звезд'''

    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=caption,
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=caption,
                parse_mode='Markdown',
                reply_markup=markup
            )
        except Exception as e:
            print(f"Error editing message: {e}")
            bot.send_message(
                call.message.chat.id,
                caption,
                parse_mode='Markdown',
                reply_markup=markup
            )

def ask_custom_amount(message, currency):
    chat_id = message.chat.id if hasattr(message, 'chat') else message.message.chat.id
    
    if currency == 'ton':
        text = "💹 **Введите количество TON для покупки:**\n\nМинимальная покупка: 0.1 TON"
    else:
        text = "⭐ **Введите количество звезд для покупки:**\n\nМинимальная покупка: 10 звезд"
    
    sent_msg = bot.send_message(chat_id, text, parse_mode='Markdown')
    
    if currency == 'ton':
        bot.register_next_step_handler(sent_msg, process_custom_ton)
    else:
        bot.register_next_step_handler(sent_msg, process_custom_star)

def process_custom_ton(message):
    try:
        amount = float(message.text.replace(',', '.'))
        if amount < 0.1:
            bot.send_message(message.chat.id, "❌ Минимальная покупка: 0.1 TON")
            return
            
        cost = amount * TON_RATE
        markup = types.InlineKeyboardMarkup()
        
        confirm_btn = types.InlineKeyboardButton(
            f"✅ Подтвердить покупку {amount} TON за {cost:.2f}₽", 
            callback_data=f"confirm_ton_{amount}"
        )
        cancel_btn = types.InlineKeyboardButton("❌ Отмена", callback_data="cancel_ton")
        
        markup.add(confirm_btn)
        markup.add(cancel_btn)
        
        bot.send_message(
            message.chat.id,
            f"📋 **Подтверждение заказа**\n\n"
            f"• Товар: {amount} TON\n"
            f"• Курс: 1 TON = {TON_RATE}₽\n"
            f"• Стоимость: **{cost:.2f}₽**\n\n"
            f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )
        
    except ValueError:
        bot.send_message(message.chat.id, "❌ Пожалуйста, введите корректное число")

def process_custom_star(message):
    try:
        amount = int(message.text)
        if amount < 10:
            bot.send_message(message.chat.id, "❌ Минимальная покупка: 10 звезд")
            return
            
        cost = amount * STAR_RATE
        markup = types.InlineKeyboardMarkup()
        
        confirm_btn = types.InlineKeyboardButton(
            f"✅ Подтвердить покупку {amount} ⭐ за {cost:.2f}₽", 
            callback_data=f"confirm_star_{amount}"
        )
        cancel_btn = types.InlineKeyboardButton("❌ Отмена", callback_data="cancel_star")
        
        markup.add(confirm_btn)
        markup.add(cancel_btn)
        
        bot.send_message(
            message.chat.id,
            f"📋 **Подтверждение заказа**\n\n"
            f"• Товар: {amount} Telegram Stars ⭐\n"
            f"• Курс: 1 ⭐ = {STAR_RATE}₽\n"
            f"• Стоимость: **{cost:.2f}₽**\n\n"
            f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )
        
    except ValueError:
        bot.send_message(message.chat.id, "❌ Пожалуйста, введите целое число")

def show_ton_payment_menu(call, amount):
    cost = amount * TON_RATE
    
    markup = types.InlineKeyboardMarkup()
    confirm_btn = types.InlineKeyboardButton(
        f"✅ Подтвердить покупку {amount} TON за {cost:.2f}₽", 
        callback_data=f"confirm_ton_{amount}"
    )
    cancel_btn = types.InlineKeyboardButton("❌ Отмена", callback_data="cancel_ton")
    
    markup.add(confirm_btn)
    markup.add(cancel_btn)
    
    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=f"📋 **Подтверждение заказа**\n\n"
                   f"• Товар: {amount} TON\n"
                   f"• Курс: 1 TON = {TON_RATE}₽\n"
                   f"• Стоимость: **{cost:.2f}₽**\n\n"
                   f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"📋 **Подтверждение заказа**\n\n"
                 f"• Товар: {amount} TON\n"
                 f"• Курс: 1 TON = {TON_RATE}₽\n"
                 f"• Стоимость: **{cost:.2f}₽**\n\n"
                 f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )

def show_star_payment_menu(call, amount):
    cost = amount * STAR_RATE
    
    markup = types.InlineKeyboardMarkup()
    confirm_btn = types.InlineKeyboardButton(
        f"✅ Подтвердить покупку {amount} ⭐ за {cost:.2f}₽", 
        callback_data=f"confirm_star_{amount}"
    )
    cancel_btn = types.InlineKeyboardButton("❌ Отмена", callback_data="cancel_star")
    
    markup.add(confirm_btn)
    markup.add(cancel_btn)
    
    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=f"📋 **Подтверждение заказа**\n\n"
                   f"• Товар: {amount} Telegram Stars ⭐\n"
                   f"• Курс: 1 ⭐ = {STAR_RATE}₽\n"
                   f"• Стоимость: **{cost:.2f}₽**\n\n"
                   f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"📋 **Подтверждение заказа**\n\n"
                 f"• Товар: {amount} Telegram Stars ⭐\n"
                 f"• Курс: 1 ⭐ = {STAR_RATE}₽\n"
                 f"• Стоимость: **{cost:.2f}₽**\n\n"
                 f"Для завершения покупки свяжитесь с менеджером {MANAGER_USERNAME}",
            parse_mode='Markdown',
            reply_markup=markup
        )

def send_order_notification(order):
    try:
        if order.get('type') == 'nft':
            notification = f"🎁 *НОВЫЙ ЗАКАЗ НА NFT!*\n\n"
            notification += f"🆔 *ID заказа:* #{order['order_id'][:8]}\n"
            notification += f"👤 *Пользователь:* @{order.get('username', 'нет username')}\n"
            notification += f"📛 *Имя:* {order.get('first_name', '')} {order.get('last_name', '')}\n"
            notification += f"🆔 *User ID:* {order['user_id']}\n"
            notification += f"🔗 *Ссылка на NFT:* {order.get('nft_link', 'не указана')}\n"
            notification += f"📅 *Дата:* {order['date']}\n"
            notification += f"📊 *Статус:* {order['status']}\n\n"
            notification += f"💬 *Связаться с клиентом:* @{order.get('username', 'нет username')}"
        elif order.get('type') == 'game':
            notification = f"🎮 *НОВЫЙ ЗАКАЗ В ИГРУ!*\n\n"
            notification += f"🆔 *ID заказа:* #{order['order_id'][:8]}\n"
            notification += f"👤 *Пользователь:* @{order.get('username', 'нет username')}\n"
            notification += f"📛 *Имя:* {order.get('first_name', '')} {order.get('last_name', '')}\n"
            notification += f"🆔 *User ID:* {order['user_id']}\n"
            notification += f"🎮 *Игра:* {order.get('game', 'не указана')}\n"
            notification += f"🛒 *Товар:* {order['product']}\n"
            notification += f"💰 *Сумма:* {order.get('price', 0)}₽\n"
            notification += f"📅 *Дата:* {order['date']}\n"
            notification += f"📊 *Статус:* {order['status']}\n\n"
            notification += f"💬 *Связаться с клиентом:* @{order.get('username', 'нет username')}"
        else:
            notification = f"📥 *НОВЫЙ ЗАКАЗ!*\n\n"
            notification += f"🆔 *ID заказа:* #{order['order_id'][:8]}\n"
            notification += f"👤 *Пользователь:* @{order.get('username', 'нет username')}\n"
            notification += f"📛 *Имя:* {order.get('first_name', '')} {order.get('last_name', '')}\n"
            notification += f"🆔 *User ID:* {order['user_id']}\n"
            notification += f"🛒 *Товар:* {order['product']}\n"
            notification += f"💰 *Сумма:* {order['cost']:.2f}₽\n"
            notification += f"📅 *Дата:* {order['date']}\n"
            notification += f"📊 *Статус:* {order['status']}\n\n"
            notification += f"💬 *Связаться с клиентом:* @{order.get('username', 'нет username')}"
        
        print("\n" + "="*50)
        print("НОВЫЙ ЗАКАЗ ДЛЯ МЕНЕДЖЕРА:")
        print(notification)
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"Ошибка при отправке уведомления менеджеру: {e}")

def process_payment(call, currency, amount):
    user_id = call.from_user.id
    username = call.from_user.username
    first_name = call.from_user.first_name
    last_name = call.from_user.last_name
    
    if currency == 'ton':
        cost = amount * TON_RATE
        product_name = f"{amount} TON"
    else:
        cost = amount * STAR_RATE
        product_name = f"{amount} Telegram Stars"
    
    order_id = f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    order = {
        'order_id': order_id,
        'user_id': user_id,
        'username': username if username else "нет username",
        'first_name': first_name if first_name else "",
        'last_name': last_name if last_name else "",
        'product': product_name,
        'currency': currency,
        'amount': amount,
        'cost': cost,
        'status': 'ожидает оплаты',
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'contact': f"@{username}" if username else f"ID: {user_id}"
    }
    
    orders = load_orders()
    orders[order_id] = order
    save_orders(orders)
    
    bot.answer_callback_query(call.id, "✅ Заказ создан! Свяжитесь с менеджером")
    
    bot.send_message(
        call.message.chat.id,
        f"🎉 **Заказ создан успешно!**\n\n"
        f"📋 **Номер заказа:** #{order_id[:8]}\n"
        f"🛒 **Товар:** {product_name}\n"
        f"💰 **Сумма к оплате:** {cost:.2f}₽\n\n"
        f"👨‍💼 **Для оплаты свяжитесь с менеджером:** {MANAGER_USERNAME}\n\n"
        f"📝 **При обращении укажите номер заказа:** #{order_id[:8]}\n"
        f"💬 **Ваш username для связи:** @{username if username else 'не указан'}",
        parse_mode='Markdown'
    )
    
    send_order_notification(order)

def start_from_callback(call):
    markup = types.InlineKeyboardMarkup()

    games = types.InlineKeyboardButton(text="🎮 Донат в игры 🎮", callback_data="games_data")
    tons = types.InlineKeyboardButton(text="💹 Купить TON 💹", callback_data="tons_data")
    stars = types.InlineKeyboardButton(text="⭐ Купить звезды ⭐", callback_data="stars_data")
    nfts = types.InlineKeyboardButton(text="🎁 Купить NFT подарки 🎁", callback_data="nfts_data")

    markup.add(tons)
    markup.add(stars)
    markup.add(nfts)
    markup.add(games)

    try:
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption='''👋Добро пожаловать путник👋 

             Это шоп витуса 

📨 Тут ты можешь купить TON, звезды и другие виды валют и подарков в Telegram 📨 

⬇️ Если тебе это интересно, выбирай кнопку ниже и покупай удобно вместе с Vitus Shop ⬇️''',
            reply_markup=markup
        )
    except:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text='''👋Добро пожаловать путник👋 

             Это шоп витуса 

📨 Тут ты можешь купить TON, звезды и другие виды валют и подарков в Telegram 📨 

⬇️ Если тебе это интересно, выбирай кнопку ниже и покупай удобно вместе с Vitus Shop ⬇️''',
            reply_markup=markup
        )

@bot.message_handler(commands=['orders'])
def view_orders(message):
    orders = load_orders()
    if not orders:
        bot.send_message(message.chat.id, "📭 Заказов пока нет")
        return
    
    response = "📋 **Список заказов:**\n\n"
    for order_id, order in list(orders.items())[-10:]:
        response += f"🆔 #{order_id[:8]}\n"
        response += f"👤 @{order.get('username', 'N/A')}\n"
        if order.get('type') == 'nft':
            response += f"🎁 NFT подарок\n"
            response += f"🔗 {order.get('nft_link', 'нет ссылки')[:30]}...\n"
        elif order.get('type') == 'game':
            response += f"🎮 {order.get('game', 'Игра')}\n"
            response += f"🛒 {order.get('product', 'Товар')}\n"
            response += f"💰 {order.get('price', 0)}₽\n"
        else:
            response += f"🛒 {order['product']}\n"
            response += f"💰 {order['cost']}₽\n"
        response += f"📅 {order['date']}\n"
        response += f"📊 Статус: {order['status']}\n"
        response += "─" * 30 + "\n"
    
    bot.send_message(message.chat.id, response, parse_mode='Markdown')

@bot.message_handler(commands=['manager'])
def manager_panel(message):
    markup = types.InlineKeyboardMarkup()
    
    view_orders_btn = types.InlineKeyboardButton("📋 Просмотреть заказы", callback_data="view_all_orders")
    stats_btn = types.InlineKeyboardButton("📊 Статистика", callback_data="view_stats")
    
    markup.add(view_orders_btn)
    markup.add(stats_btn)
    
    bot.send_message(
        message.chat.id,
        "👨‍💼 **Панель управления менеджера**\n\n"
        "Выберите действие:",
        reply_markup=markup,
        parse_mode='Markdown'
    )

@bot.message_handler(commands=['clear_orders'])
def clear_orders(message):
    save_orders({})
    bot.send_message(message.chat.id, "🗑️ Все заказы очищены")

if __name__ == '__main__':
    print("Бот запущен...")
    print(f"Менеджер для уведомлений: {MANAGER_USERNAME}")
    print("Для остановки бота нажмите Ctrl+C")
    
    try:
        bot.polling(none_stop=True, interval=0, timeout=60)
    except Exception as e:
        print(f"Ошибка при запуске бота: {e}")
        print("Убедитесь, что другой экземпляр бота не запущен")