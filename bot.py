# P2P ማርኬት ቴሌግራም ቦት
# የቦቱ አላማ፡ በቴሌግራም ላይ አምስት አይነት የP2P ግብይቶችን ማስተናገድ።
# ቤተ-መጽሐፍት: python-telegram-bot
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler

# ====================================================================
# 1. መሠረታዊ ቅንጅቶች (Settings)
# ====================================================================

# ቶከንዎን እዚህ ይተኩ!
BOT_TOKEN = "8571837898:AAGfw-fxivkpy81HyX86cRhk97VF3Dtt46Y" 
# የአድሚን መታወቂያ (Admin's Telegram User ID) እዚህ ይተኩ!
# አስተዳዳሪ መታወቂያዎች: 7716902802 (ዋና), 6756768457
ADMIN_ID = 7716902802 

# የውይይት ሁኔታዎች (Conversation States)
CATEGORY, ACTION = range(2)

# --- የቴሌግራም ግሩፕ/ቻናል/USDT ቅጽ ሁኔታዎች (Existing) ---
AWAITING_YEAR, AWAITING_MESSAGE_LEVEL, AWAITING_MEMBERS, AWAITING_PRICE, AWAITING_ADDRESS = range(2, 7) # TG Group Seller
B_AWAITING_YEAR, B_AWAITING_QUANTITY, B_AWAITING_PRICE, B_AWAITING_ADDRESS = range(7, 11) # TG Group Buyer
C_AWAITING_MEMBERS, C_AWAITING_VIEWS, C_AWAITING_PRICE, C_AWAITING_ADDRESS = range(11, 15) # TG Channel Seller
BC_AWAITING_MIN_MEMBERS, BC_AWAITING_PRICE, BC_AWAITING_ADDRESS = range(15, 18) # TG Channel Buyer
U_AWAITING_QUANTITY, U_AWAITING_PRICE_PER, U_AWAITING_ADDRESS_S = range(18, 21) # USDT Seller
BU_AWAITING_QUANTITY, BU_AWAITING_PRICE_PER, BU_AWAITING_ADDRESS_B = range(21, 24) # USDT Buyer

# --- የቲክቶክ ቅጽ ሁኔታዎች (New) ---
T_AWAITING_FOLLOWERS, T_AWAITING_LIKES, T_AWAITING_VIEWS_PER_POST, T_AWAITING_PRICE, T_AWAITING_ADDRESS_S = range(24, 29) # TikTok Seller
BT_AWAITING_FOLLOWERS, BT_AWAITING_ADDRESS_B = range(29, 31) # TikTok Buyer

# --- የቴሌግራም ስታር ቅጽ ሁኔታዎች (New) ---
G_AWAITING_QUANTITY, G_AWAITING_PRICE_PER_10, G_AWAITING_ADDRESS_S = range(31, 34) # TG Star Seller (G for Gem)
BG_AWAITING_QUANTITY, BG_AWAITING_PRICE_PER_10, BG_AWAITING_ADDRESS_B = range(34, 37) # TG Star Buyer


# የP2P ዘርፎች (Categories)
CATEGORIES = {
    'tg_group': '👥 የቴሌግራም ግሩፕ P2P',
    'tg_channel': '📣 የቴሌግራም ቻናል P2P',
    'usdt': '💰 USDT P2P',
    'tiktok': '🎶 የቲክቶክ አካውንት P2P',
    'tg_star': '⭐ የቴሌግራም Star P2P',
}

# የማስታወቂያ ማከማቻ (በቦቱ ማህደረ ትውስታ ውስጥ የሚቀመጥ)
AD_STORAGE = {cat_key: [] for cat_key in list(CATEGORIES.keys())}

# ====================================================================
# 2. የቁልፍ ሰሌዳዎች (Keyboards)
# ====================================================================

def main_menu_reply_keyboard():
    """የዋናው ማውጫ ቁልፍ ሰሌዳን እንደ Reply Keyboard ይመልሳል።"""
    keys = list(CATEGORIES.values())
    keyboard = []
    
    for i in range(0, len(keys), 2):
        row = []
        row.append(KeyboardButton(keys[i]))
        if i + 1 < len(keys):
            row.append(KeyboardButton(keys[i+1]))
        keyboard.append(row)
        
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)


def category_menu_inline_keyboard(category_key):
    """የተመረጠውን ዘርፍ ውስጠኛ ማውጫ ቁልፍ ሰሌዳን ይመልሳል።"""
    keyboard = [
        [
            InlineKeyboardButton("➕ ሻጭ ማስታወቂያ አስገባ", callback_data=f"post_start:seller:{category_key}"),
            InlineKeyboardButton("➕ ገዢ ማስታወቂያ አስገባ", callback_data=f"post_start:buyer:{category_key}"),
        ],
        [
            InlineKeyboardButton("👁️ ማስታወቂያዎችን ተመልከት", callback_data=f"view_ads_menu:{category_key}"),
        ],
        [
            InlineKeyboardButton("⬅️ ወደ ዋና ማውጫ ተመለስ", callback_data="back_to_main"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def view_ads_inline_keyboard(category_key):
    """ማስታወቂያዎችን ለመመልከት የሚያስችል ንዑስ ማውጫ ቁልፍ ሰሌዳን ይመልሳል።"""
    keyboard = [
        [
            InlineKeyboardButton("ሻጮችን ይመልከቱ", callback_data=f"show_ads:seller:{category_key}"),
            InlineKeyboardButton("ገዢዎችን ይመልከቱ", callback_data=f"show_ads:buyer:{category_key}"),
        ],
        [
            InlineKeyboardButton("↩️ ወደ ምድብ ማውጫ ተመለስ", callback_data=f"select_category:{category_key}"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def message_level_keyboard():
    """የመልዕክት ደረጃ ምርጫን (High/Low) የሚሰጥ Reply Keyboard ይመልሳል።"""
    # /cancel ማሳሰቢያ ስለሚጨመር, ReplyKeyboardRemoveን እንጠቀማለን.
    keyboard = [
        [KeyboardButton("High"), KeyboardButton("Low")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    
def negotiable_keyboard():
    """የዋጋ ምርጫን (በስምምነት) የሚሰጥ Reply Keyboard ይመልሳል።"""
    keyboard = [
        [KeyboardButton("በስምምነት")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

# ====================================================================
# 3. የትዕዛዝ ተቆጣጣሪዎች (Command Handlers)
# ====================================================================

async def start_command(update: Update, context):
    """የ/start ትዕዛዝ ሲሰጥ ይሰራል።"""
    
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_reply_markup(reply_markup=None) 
        msg_sender = update.callback_query.message.reply_text
    else:
        msg_sender = update.message.reply_text
        
    await msg_sender(
        "👋 እንኳን ወደ P2P ማርኬት በደህና መጡ። የሚፈልጉትን የግብይት ዘርፍ ከታች ባሉት ቁልፎች ይምረጡ:",
        reply_markup=main_menu_reply_keyboard() 
    )
    
    return CATEGORY

async def select_category(update: Update, context):
    """የምድብ ምርጫን ያከናውናል ወይም ወደ ምድብ ማውጫ ይመልሳል።"""
    
    category_key = None
    category_name = None
    
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        category_key = query.data.split(':')[1]
        category_name = CATEGORIES[category_key]
        
        await query.edit_message_text(
            f"✅ የተመረጠው ዘርፍ: {category_name}\n\nእባክዎ ከታች ካሉት አማራጮች አንዱን ይምረጡ:",
            reply_markup=category_menu_inline_keyboard(category_key)
        )
        
    elif update.message:
        user_text = update.message.text
        
        for key, name in CATEGORIES.items():
            if name == user_text:
                category_key = key
                category_name = name
                break
        
        if category_key:
            # የ Reply Keyboardን ያስወግዳል
            await update.message.reply_text("...", reply_markup=ReplyKeyboardRemove()) 
            
            await update.message.reply_text(
                f"✅ የተመረጠው ዘርፍ: {category_name}\n\nእባክዎ ከታች ካሉት አማራጮች አንዱን ይምረጡ:",
                reply_markup=category_menu_inline_keyboard(category_key)
            )
        else:
            await update.message.reply_text("❌ እባክዎ በትክክል የተዘረዘረውን የምድብ ስም ከታች ካሉት ቁልፎች ይምረጡ።")
            return CATEGORY
    
    if category_key:
        context.user_data['category_key'] = category_key
        context.user_data['category_name'] = category_name
        return ACTION
    
    return CATEGORY

# ====================================================================
# 4. ማስታወቂያ ማስገቢያ (Posting ConversationHandler)
# ====================================================================

async def post_start(update: Update, context):
    """የማስታወቂያ ማስገቢያ ቅጹን ይጀምራል።"""
    query = update.callback_query
    await query.answer()
    
    _, ad_type, category_key = query.data.split(':')
    
    context.user_data['ad_type'] = ad_type
    context.user_data['ad_type_label'] = 'ሻጭ' if ad_type == 'seller' else 'ገዢ'
    
    await query.edit_message_reply_markup(reply_markup=None)
    
    # ሁሉም መልዕክቶች አሁን /cancel የማድረግ አማራጭ አላቸው
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    if category_key == 'tg_group':
        if ad_type == 'seller':
            await query.message.reply_text(
                f"➡️ **የቴሌግራም ግሩፕ ሻጭ ቅጽ** {cancel_hint}\n\n1. ግሩፑ የተከፈተበትን *ዓመተ ምህረት* ይላኩልኝ። (ለምሳሌ: 2021)"
            )
            return AWAITING_YEAR
        elif ad_type == 'buyer':
            await query.message.reply_text(
                f"➡️ **የቴሌግራም ግሩፕ ገዢ ቅጽ** {cancel_hint}\n\n1. መግዛት የሚፈልጉት ግሩፕ የተከፈተበትን *ዝቅተኛው ዓመተ ምህረት* ይላኩልኝ። (ለምሳሌ: 2020)"
            )
            return B_AWAITING_YEAR
            
    elif category_key == 'tg_channel':
        if ad_type == 'seller':
            await query.message.reply_text(
                f"➡️ **የቴሌግራም ቻናል ሻጭ ቅጽ** {cancel_hint}\n\n1. የቻናሉን *ጠቅላላ አባል ብዛት* ይላኩልኝ። (ለምሳሌ: 5000)"
            )
            return C_AWAITING_MEMBERS
        elif ad_type == 'buyer':
            await query.message.reply_text(
                f"➡️ **የቴሌግራም ቻናል ገዢ ቅጽ** {cancel_hint}\n\n1. መግዛት የሚፈልጉት ቻናል *ዝቅተኛው የአባል ብዛት* ስንት ይሁን? (ለምሳሌ: 3000)"
            )
            return BC_AWAITING_MIN_MEMBERS
            
    elif category_key == 'usdt':
        if ad_type == 'seller':
            await query.message.reply_text(
                f"➡️ **USDT ሻጭ ቅጽ** {cancel_hint}\n\n1. መሸጥ የሚፈልጉትን *ጠቅላላ የUSDT ብዛት* ይላኩልኝ። (ለምሳሌ: 500)"
            )
            return U_AWAITING_QUANTITY
        elif ad_type == 'buyer':
            await query.message.reply_text(
                f"➡️ **USDT ገዢ ቅጽ** {cancel_hint}\n\n1. መግዛት የሚፈልጉትን *ጠቅላላ የUSDT ብዛት* ይላኩልኝ። (ለምሳሌ: 100)"
            )
            return BU_AWAITING_QUANTITY
            
    elif category_key == 'tiktok': # New TikTok Logic
        if ad_type == 'seller':
            await query.message.reply_text(
                f"➡️ **ቲክቶክ አካውንት ሻጭ ቅጽ** {cancel_hint}\n\n1. የአካውንቱን *ጠቅላላ የፎሎወር ብዛት* ይላኩልኝ። (ለምሳሌ: 150K)"
            )
            return T_AWAITING_FOLLOWERS
        elif ad_type == 'buyer':
            await query.message.reply_text(
                f"➡️ **ቲክቶክ አካውንት ገዢ ቅጽ** {cancel_hint}\n\n1. መግዛት የሚፈልጉት አካውንት *ዝቅተኛው የፎሎወር ብዛት* ስንት ይሁን? (ለምሳሌ: 10K)"
            )
            return BT_AWAITING_FOLLOWERS

    elif category_key == 'tg_star': # New TG Star Logic
        if ad_type == 'seller':
            await query.message.reply_text(
                f"➡️ **ቴሌግራም Star ሻጭ ቅጽ** {cancel_hint}\n\n1. ለሽያጭ ያቀረቡትን *ጠቅላላ የ Star ብዛት* ይላኩልኝ። (ለምሳሌ: 5000)"
            )
            return G_AWAITING_QUANTITY
        elif ad_type == 'buyer':
            await query.message.reply_text(
                f"➡️ **ቴሌግራም Star ገዢ ቅጽ** {cancel_hint}\n\n1. መግዛት የሚፈልጉትን *ጠቅላላ የ Star ብዛት* ይላኩልኝ። (ለምሳሌ: 1000)"
            )
            return BG_AWAITING_QUANTITY
    
    return ConversationHandler.END


async def cancel_post(update: Update, context):
    """የማስታወቂያ ማስገቢያ ውይይትን ይሰርዛል።"""
    # የመልዕክት ቁልፍ ሰሌዳ ካለ ያስወግዳል
    await update.message.reply_text("⛔ የማስታወቂያ ማስገቢያ ተሰርዟል! ወደ ዋናው ማውጫ ይመለሱ።", reply_markup=ReplyKeyboardRemove())
    await start_command(update, context)
    return ConversationHandler.END

# --- Remaining Conversation Handler Functions (Kept for completeness) ---

# ====================================================================
# --- የቲክቶክ ሻጭ ቅጽ ፍሰት (New Logic) ---
# ====================================================================

async def t_get_followers(update: Update, context):
    """የፎሎወር ብዛት ከተቀበለ በኋላ ላይክ ብዛት ይጠይቃል።"""
    context.user_data['followers'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. የአካውንቱን *ጠቅላላ የላይክ ብዛት* ይላኩልኝ። (ለምሳሌ: 500K) {cancel_hint}"
    )
    return T_AWAITING_LIKES

async def t_get_likes(update: Update, context):
    """የላይክ ብዛት ከተቀበለ በኋላ አማካይ ቪው per Post ይጠይቃል።"""
    context.user_data['likes'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. በአማካይ *በአንድ ፖስት የሚያገኙት እይታ (Views per Post)* ስንት ነው? (ለምሳሌ: 1200) {cancel_hint}"
    )
    return T_AWAITING_VIEWS_PER_POST

async def t_get_views_per_post(update: Update, context):
    """እይታዎችን ከተቀበለ በኋላ ዋጋ ይጠይቃል።"""
    context.user_data['views_per_post'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"4. አካውንቱን የሚሸጡበትን *ዋጋ* ይላኩ። (ለምሳሌ: 10,000 ብር) {cancel_hint}"
    )
    return T_AWAITING_PRICE

async def t_get_price(update: Update, context):
    """ዋጋን ከተቀበለ በኋላ የአድራሻ (Contact) መረጃ ይጠይቃል።"""
    context.user_data['price'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"5. ገዢዎች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ። (ለምሳሌ: @username ወይም ስልክ ቁጥር) {cancel_hint}"
    )
    return T_AWAITING_ADDRESS_S

async def t_get_address_seller(update: Update, context):
    """አድራሻን ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል። (ለቲክቶክ ሻጭ)"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    # የቲክቶክ ሻጭ ቅጽ መረጃ (ኢሞጂዎች ተጨምረዋል)
    ad_item_summary = (
        f"✅ **ቲክቶክ ሻጭ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"🧑‍🤝‍🧑 **ፎሎወር ብዛት:** {data['followers']}\n"
        f"👍 **ላይክ ብዛት:** {data['likes']}\n"
        f"👁️ **ቪው per Post:** {data['views_per_post']}\n"
        f"💲 **ዋጋ:** {data['price']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    # የማስታወቂያውን መረጃ በሙሉ ያዘጋጃል
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"TikTok Account ({data['followers']} Followers, {data['views_per_post']} Avg View)",
        'followers': data['followers'],
        'likes': data['likes'],
        'views_per_post': data['views_per_post'],
        'price': data['price'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context) 
    return ConversationHandler.END

# ====================================================================
# --- የቲክቶክ ገዢ ቅጽ ፍሰት (New Logic) ---
# ====================================================================

async def bt_get_followers(update: Update, context):
    """ዝቅተኛውን የፎሎወር ብዛት ከተቀበለ በኋላ አድራሻ ይጠይቃል።"""
    context.user_data['min_followers'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ። (ለምሳሌ: @username ወይም ስልክ ቁጥር) {cancel_hint}"
    )
    return BT_AWAITING_ADDRESS_B

async def bt_get_address_buyer(update: Update, context):
    """አድራሻን ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል። (ለቲክቶክ ገዢ)"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    # የቲክቶክ ገዢ ቅጽ መረጃ (ኢሞጂዎች ተጨምረዋል)
    ad_item_summary = (
        f"✅ **ቲክቶክ ገዢ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"⬇️🧑‍🤝‍🧑 **ዝቅተኛ የፎሎወር ብዛት:** {data['min_followers']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    # የማስታወቂያውን መረጃ በሙሉ ያዘጋጃል
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"TikTok Buyer (Min {data['min_followers']} Followers)",
        'min_followers': data['min_followers'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context) 
    return ConversationHandler.END

# ====================================================================
# --- የቴሌግራም ስታር ሻጭ ቅጽ ፍሰት (New Logic) ---
# ====================================================================

async def g_get_quantity(update: Update, context):
    """የ Star ብዛት ከተቀበለ በኋላ ዋጋ per 10 Star ይጠይቃል።"""
    quantity = update.message.text.strip()
    if not quantity.isdigit():
        await update.message.reply_text("❌ እባክዎ የሚሸጡትን የ Star ብዛት በትክክል በቁጥር ይላኩ።")
        return G_AWAITING_QUANTITY
        
    context.user_data['quantity'] = quantity
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. ለ *10 Star* መሸጥ የሚፈልጉበትን *ዋጋ* በብር ይላኩ። (ለምሳሌ: 6.5 ETB) {cancel_hint}"
    )
    return G_AWAITING_PRICE_PER_10

async def g_get_price_per_10(update: Update, context):
    """ዋጋ per 10 Star ከተቀበለ በኋላ የአድራሻ (Contact) መረጃ ይጠይቃል።"""
    context.user_data['price_per_10'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ገዢዎች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ። (ለምሳሌ: @username ወይም ስልክ ቁጥር) {cancel_hint}"
    )
    return G_AWAITING_ADDRESS_S

async def g_get_address_seller(update: Update, context):
    """አድራሻን ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል። (ለ Star ሻጭ)"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    # የ Star ሻጭ ቅጽ መረጃ (ኢሞጂዎች ተጨምረዋል)
    ad_item_summary = (
        f"✅ **ቴሌግራም Star ሻጭ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"🔢 **ብዛት ለሽያጭ:** {data['quantity']} Star\n"
        f"💲 **ዋጋ per 10 Star:** {data['price_per_10']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    # የማስታወቂያውን መረጃ በሙሉ ያዘጋጃል
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"{data['quantity']} Star @ {data['price_per_10']} per 10",
        'quantity': data['quantity'],
        'price_per_10': data['price_per_10'],
        'price': data['price_per_10'], # ለዋጋ ማሳያ
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context) 
    return ConversationHandler.END

# ====================================================================
# --- የቴሌግራም ስታር ገዢ ቅጽ ፍሰት (New Logic) ---
# ====================================================================

async def bg_get_quantity(update: Update, context):
    """የሚፈለገውን Star ብዛት ከተቀበለ በኋላ ዋጋ per 10 Star ይጠይቃል።"""
    quantity = update.message.text.strip()
    if not quantity.isdigit():
        await update.message.reply_text("❌ እባክዎ መግዛት የሚፈልጉትን የ Star ብዛት በትክክል በቁጥር ይላኩ።")
        return BG_AWAITING_QUANTITY
        
    context.user_data['quantity'] = quantity
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. ለአንድ *10 Star* መክፈል የሚችሉበትን *ከፍተኛ ዋጋ* በብር ይላኩ። (ለምሳሌ: 6.0 ETB) {cancel_hint}"
    )
    return BG_AWAITING_PRICE_PER_10

async def bg_get_price_per_10(update: Update, context):
    """ዋጋ per 10 Star ከተቀበለ በኋላ የአድራሻ (Contact) መረጃ ይጠይቃል።"""
    context.user_data['price_per_10'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ። (ለምሳሌ: @username ወይም ስልክ ቁጥር) {cancel_hint}"
    )
    return BG_AWAITING_ADDRESS_B

async def bg_get_address_buyer(update: Update, context):
    """አድራሻን ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል። (ለ Star ገዢ)"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    # የ Star ገዢ ቅጽ መረጃ (ኢሞጂዎች ተጨምረዋል)
    ad_item_summary = (
        f"✅ **ቴሌግራም Star ገዢ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"🔢 **ብዛት መግዛት:** {data['quantity']} Star\n"
        f"💲 **ዋጋ per 10 Star:** {data['price_per_10']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    # የማስታወቂያውን መረጃ በሙሉ ያዘጋጃል
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"{data['quantity']} Star @ {data['price_per_10']} per 10",
        'quantity': data['quantity'],
        'price_per_10': data['price_per_10'],
        'price': data['price_per_10'], # ለዋጋ ማሳያ
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context) 
    return ConversationHandler.END

# ====================================================================
# --- Full Handler Functions (All Remaining States - Kept for Compatibility) ---
# ====================================================================

# TG Group Seller Form
async def get_year(update: Update, context):
    """ግሩፑ የተከፈተበትን ዓመተ ምህረት ከተቀበለ በኋላ የመልዕክት ደረጃ ይጠይቃል።"""
    context.user_data['year'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. የመልዕክት ደረጃውን ይምረጡ (High ወይም Low) {cancel_hint}:",
        reply_markup=message_level_keyboard()
    )
    return AWAITING_MESSAGE_LEVEL

async def get_message_level(update: Update, context):
    """የመልዕክት ደረጃ ከተቀበለ በኋላ የአባል ብዛት ይጠይቃል።"""
    context.user_data['message_level'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ግሩፑ ስንት አባል ይዤ ነው? {cancel_hint}\n(ለምሳሌ: 5000)"
    )
    return AWAITING_MEMBERS

async def get_members(update: Update, context):
    """የአባል ብዛት ከተቀበለ በኋላ ዋጋ ይጠይቃል።"""
    context.user_data['members'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"4. ግሩፑን የሚሸጡበትን ዋጋ ይላኩ {cancel_hint}\n(ለምሳሌ: 5000 ብር)"
    )
    return AWAITING_PRICE

async def get_price(update: Update, context):
    """ዋጋ ከተቀበለ በኋላ ያያ (Contact) መረጃ ይጠይቃል።"""
    context.user_data['price'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"5. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ {cancel_hint}\n(ለምሳሌ: @username ወይም ስልክ ቁጥር)"
    )
    return AWAITING_ADDRESS

async def get_address(update: Update, context):
    """አድራሻ ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል።"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    ad_item_summary = (
        f"✅ **ቴሌግራም ግሩፕ ሻጭ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"📅 **ዓመተ ምህረት:** {data['year']}\n"
        f"📢 **መልዕክት ደረጃ:** {data['message_level']}\n"
        f"👥 **አባል ብዛት:** {data['members']}\n"
        f"💲 **ዋጋ:** {data['price']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"TG Group ({data['year']}, {data['members']} members, {data['message_level']} engagement)",
        'year': data['year'],
        'members': data['members'],
        'message_level': data['message_level'],
        'price': data['price'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context)
    return ConversationHandler.END

# TG Group Buyer Form
async def b_get_year(update: Update, context):
    """ዝቅተኛ ዓመተ ምህረት ከተቀበለ በኋላ ግሩፓት ብዛት ይጠይቃል።"""
    context.user_data['min_year'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. መግዛት የሚፈልጉት ግሩፋት ብዛት ስንት ይሁን? {cancel_hint}\n(ለምሳሌ: 3)"
    )
    return B_AWAITING_QUANTITY

async def b_get_quantity(update: Update, context):
    """ግሩፋት ብዛት ከተቀበለ በኋላ ከፍተኛ ዋጋ ይጠይቃል።"""
    context.user_data['quantity'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ከፍተኛ ዋጋ ስንት ይሁን? {cancel_hint}\n(ለምሳሌ: 10000 ብር)"
    )
    return B_AWAITING_PRICE

async def b_get_price(update: Update, context):
    """ከፍተኛ ዋጋ ከተቀበለ በኋላ አድራሻ ይጠይቃል።"""
    context.user_data['max_price'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"4. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ {cancel_hint}\n(ለምሳሌ: @username ወይም ስልክ ቁጥር)"
    )
    return B_AWAITING_ADDRESS

async def b_get_address(update: Update, context):
    """አድራሻ ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል።"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    ad_item_summary = (
        f"✅ **ቴሌግራም ግሩፕ ገዢ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"📅 **ዝቅተኛ ዓመተ ምህረት:** {data['min_year']}\n"
        f"📊 **ብዛት:** {data['quantity']}\n"
        f"💲 **ከፍተኛ ዋጋ:** {data['max_price']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"TG Group Buyer (Min {data['min_year']}, {data['quantity']} groups)",
        'min_year': data['min_year'],
        'quantity': data['quantity'],
        'max_price': data['max_price'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context)
    return ConversationHandler.END

# TG Channel Seller Form
async def c_get_members(update: Update, context):
    """ቻናሉ ስንት አባል ይዤ ነው ከተቀበለ በኋላ ቪው ይጠይቃል።"""
    context.user_data['members'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. በአማካይ በአንድ ፖስት ሳይት እይታ? {cancel_hint}\n(ለምሳሌ: 5000)"
    )
    return C_AWAITING_VIEWS

async def c_get_views(update: Update, context):
    """በአማካይ ቪው ከተቀበለ በኋላ ዋጋ ይጠይቃል።"""
    context.user_data['views'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ቻናሉን የሚሸጡበትን ዋጋ ይላኩ {cancel_hint}\n(ለምሳሌ: 8000 ብር)"
    )
    return C_AWAITING_PRICE

async def c_get_price(update: Update, context):
    """ዋጋ ከተቀበለ በኋላ አድራሻ ይጠይቃል።"""
    context.user_data['price'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"4. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ {cancel_hint}\n(ለምሳሌ: @username ወይም ስልክ ቁጥር)"
    )
    return C_AWAITING_ADDRESS

async def c_get_address(update: Update, context):
    """አድራሻ ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል።"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    ad_item_summary = (
        f"✅ **ቴሌግራም ቻናል ሻጭ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"👥 **አባል ብዛት:** {data['members']}\n"
        f"👁️ **እይታ per post:** {data['views']}\n"
        f"💲 **ዋጋ:** {data['price']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"TG Channel ({data['members']} members, {data['views']} avg views)",
        'members': data['members'],
        'views': data['views'],
        'price': data['price'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context)
    return ConversationHandler.END

# TG Channel Buyer Form
async def bc_get_min_members(update: Update, context):
    """ዝቅተኛ አባል ብዛት ከተቀበለ በኋላ ዋጋ ይጠይቃል።"""
    context.user_data['min_members'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. ከፍተኛ ዋጋ ወይም በስምምነት? {cancel_hint}",
        reply_markup=negotiable_keyboard()
    )
    return BC_AWAITING_PRICE

async def bc_get_price(update: Update, context):
    """ዋጋ/negotiable ከተቀበለ በኋላ አድራሻ ይጠይቃል።"""
    context.user_data['price'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ {cancel_hint}\n(ለምሳሌ: @username ወይም ስልክ ቁጥር)"
    )
    return BC_AWAITING_ADDRESS

async def bc_get_address(update: Update, context):
    """አድራሻ ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል።"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    ad_item_summary = (
        f"✅ **ቴሌግራም ቻናል ገዢ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"👥 **ዝቅተኛ አባል ብዛት:** {data['min_members']}\n"
        f"💲 **ዋጋ:** {data['price']}\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"TG Channel Buyer (Min {data['min_members']} members)",
        'min_members': data['min_members'],
        'price': data['price'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context)
    return ConversationHandler.END

# USDT Seller Form
async def u_get_quantity(update: Update, context):
    """ጠቅላላ USDT ብዛት ከተቀበለ በኋላ ዋጋ per USDT ይጠይቃል።"""
    quantity = update.message.text.strip()
    if not quantity.isdigit():
        await update.message.reply_text("❌ እባክዎ ሚሸጡትን USDT ብዛት በተሻሸ በቁጥር ይላኩ።")
        return U_AWAITING_QUANTITY
        
    context.user_data['quantity'] = quantity
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. ለአንድ USDT መሸጥ የሚፈልጉበትን ዋጋ ይላኩ {cancel_hint}\n(ለምሳሌ: 32.5 ብር)"
    )
    return U_AWAITING_PRICE_PER

async def u_get_price_per(update: Update, context):
    """ዋጋ per USDT ከተቀበለ በኋላ አድራሻ ይጠይቃል።"""
    context.user_data['price_per'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ገዢዎች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ {cancel_hint}\n(ለምሳሌ: @username ወይም ስልክ ቁጥር)"
    )
    return U_AWAITING_ADDRESS_S

async def u_get_address_seller(update: Update, context):
    """አድራሻ ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል።"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    ad_item_summary = (
        f"✅ **USDT ሻጭ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"💰 **USDT ብዛት:** {data['quantity']} USDT\n"
        f"💲 **ዋጋ per USDT:** {data['price_per']} ብር\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"{data['quantity']} USDT @ {data['price_per']} each",
        'quantity': data['quantity'],
        'price_per': data['price_per'],
        'price': data['price_per'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context)
    return ConversationHandler.END

# USDT Buyer Form
async def bu_get_quantity(update: Update, context):
    """ጠቅላላ USDT ብዛት ከተቀበለ በኋላ ዋጋ per USDT ይጠይቃል።"""
    quantity = update.message.text.strip()
    if not quantity.isdigit():
        await update.message.reply_text("❌ እባክዎ መግዛት የሚፈልጉትን USDT ብዛት በትክክል በቁጥር ይላኩ።")
        return BU_AWAITING_QUANTITY
        
    context.user_data['quantity'] = quantity
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"2. ለአንድ USDT መክፈል የሚችሉበትን ከፍተኛ ዋጋ ይላኩ {cancel_hint}\n(ለምሳሌ: 32 ብር)"
    )
    return BU_AWAITING_PRICE_PER

async def bu_get_price_per(update: Update, context):
    """ዋጋ per USDT ከተቀበለ በኋላ አድራሻ ይጠይቃል።"""
    context.user_data['price_per'] = update.message.text.strip()
    cancel_hint = "(ለመሰረዝ /cancel ይጻፉ)"
    
    await update.message.reply_text(
        f"3. ሻጮች ሊያገኙዎ የሚችሉበትን አድራሻ (Contact) ይላኩ {cancel_hint}\n(ለምሳሌ: @username ወይም ስልክ ቁጥር)"
    )
    return BU_AWAITING_ADDRESS_B

async def bu_get_address_buyer(update: Update, context):
    """አድራሻ ከተቀበለ በኋላ ማስታወቂያውን ያስቀምጣል።"""
    context.user_data['address'] = update.message.text.strip()
    
    data = context.user_data
    category_key = data['category_key']
    
    ad_item_summary = (
        f"✅ **USDT ገዢ ማስታወቂያ ተመዝግቧል!**\n\n"
        f"**ዘርፍ:** {data['category_name']}\n"
        f"**አይነት:** {data['ad_type_label']}\n"
        f"💰 **USDT ብዛት:** {data['quantity']} USDT\n"
        f"💲 **ከፍተኛ ዋጋ per USDT:** {data['price_per']} ብር\n"
        f"📞 **አድራሻ:** {data['address']}"
    )
    
    ad_data_to_store = {
        'type': data['ad_type'],
        'item': f"{data['quantity']} USDT @ {data['price_per']} each (buy)",
        'quantity': data['quantity'],
        'price_per': data['price_per'],
        'price': data['price_per'],
        'address': data['address'],
        'user_id': update.effective_user.id,
        'username': update.effective_user.username,
    }

    AD_STORAGE[category_key].append(ad_data_to_store)
    await update.message.reply_text(ad_item_summary, parse_mode='Markdown')
    await start_command(update, context)
    return ConversationHandler.END

# ====================================================================
# 5. ማስታወቂያ ዝርዝር (View Ads ConversationHandler)
# ====================================================================

async def view_ads_menu(update: Update, context):
    """ማስታወቂያ ይመልከት ማውጫ።"""
    query = update.callback_query
    await query.answer()
    
    category_key = query.data.split(':')[1]
    
    await query.edit_message_text(
        f"ማስታወቂያዎችን ይመልከት",
        reply_markup=view_ads_inline_keyboard(category_key)
    )
    return ACTION

async def show_ads(update: Update, context):
    """ስላልህ አይነት ማስታወቂያዎችን ያሳያል።"""
    query = update.callback_query
    await query.answer()
    
    _, ad_type, category_key = query.data.split(':')
    
    ads = AD_STORAGE.get(category_key, [])
    filtered_ads = [ad for ad in ads if ad['type'] == ad_type]
    
    if not filtered_ads:
        await query.edit_message_text(
            f"{'ሻጮች' if ad_type == 'seller' else 'ገዢዎች'} ማስታወቂያ ያለ።",
            reply_markup=view_ads_inline_keyboard(category_key)
        )
        return ACTION
    
    ad_list = ""
    for i, ad in enumerate(filtered_ads, 1):
        ad_list += f"{i}. {ad['item']}\n💲 {ad.get('price', 'N/A')}\n📞 {ad.get('address', 'N/A')}\n\n"
    
    await query.edit_message_text(
        ad_list,
        reply_markup=view_ads_inline_keyboard(category_key)
    )
    return ACTION

# ====================================================================
# 6. Admin Panel
# ====================================================================

async def admin_panel(update: Update, context):
    """Admin panel ለአስተዳዳሪ ብቻ።"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ ይህ ትዕዛዝ አስተዳዳሪ ብቻ ይጠቀማሉ።")
        return CATEGORY
    
    admin_menu = """
🔐 **Admin Panel**

📊 **ወደ ማውጫ ሮጥ:**
"""
    for key, name in CATEGORIES.items():
        count = len(AD_STORAGE.get(key, []))
        admin_menu += f"- {name}: {count} ማስታወቂያ\n"
    
    await update.message.reply_text(admin_menu, reply_markup=main_menu_reply_keyboard())
    return CATEGORY

# ====================================================================
# 7. Application Configuration
# ====================================================================

def main():
    """Bot Application ውን ይጀምራል።"""
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Conversation Handler
    post_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(post_start, pattern=r'^post_start:')],
        states={
            # TG Group Seller
            AWAITING_YEAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_year)],
            AWAITING_MESSAGE_LEVEL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_message_level)],
            AWAITING_MEMBERS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_members)],
            AWAITING_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_price)],
            AWAITING_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_address)],
            # TG Group Buyer
            B_AWAITING_YEAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, b_get_year)],
            B_AWAITING_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, b_get_quantity)],
            B_AWAITING_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, b_get_price)],
            B_AWAITING_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, b_get_address)],
            # TG Channel Seller
            C_AWAITING_MEMBERS: [MessageHandler(filters.TEXT & ~filters.COMMAND, c_get_members)],
            C_AWAITING_VIEWS: [MessageHandler(filters.TEXT & ~filters.COMMAND, c_get_views)],
            C_AWAITING_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, c_get_price)],
            C_AWAITING_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, c_get_address)],
            # TG Channel Buyer
            BC_AWAITING_MIN_MEMBERS: [MessageHandler(filters.TEXT & ~filters.COMMAND, bc_get_min_members)],
            BC_AWAITING_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, bc_get_price)],
            BC_AWAITING_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, bc_get_address)],
            # USDT Seller
            U_AWAITING_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, u_get_quantity)],
            U_AWAITING_PRICE_PER: [MessageHandler(filters.TEXT & ~filters.COMMAND, u_get_price_per)],
            U_AWAITING_ADDRESS_S: [MessageHandler(filters.TEXT & ~filters.COMMAND, u_get_address_seller)],
            # USDT Buyer
            BU_AWAITING_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, bu_get_quantity)],
            BU_AWAITING_PRICE_PER: [MessageHandler(filters.TEXT & ~filters.COMMAND, bu_get_price_per)],
            BU_AWAITING_ADDRESS_B: [MessageHandler(filters.TEXT & ~filters.COMMAND, bu_get_address_buyer)],
            # TikTok Seller
            T_AWAITING_FOLLOWERS: [MessageHandler(filters.TEXT & ~filters.COMMAND, t_get_followers)],
            T_AWAITING_LIKES: [MessageHandler(filters.TEXT & ~filters.COMMAND, t_get_likes)],
            T_AWAITING_VIEWS_PER_POST: [MessageHandler(filters.TEXT & ~filters.COMMAND, t_get_views_per_post)],
            T_AWAITING_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, t_get_price)],
            T_AWAITING_ADDRESS_S: [MessageHandler(filters.TEXT & ~filters.COMMAND, t_get_address_seller)],
            # TikTok Buyer
            BT_AWAITING_FOLLOWERS: [MessageHandler(filters.TEXT & ~filters.COMMAND, bt_get_followers)],
            BT_AWAITING_ADDRESS_B: [MessageHandler(filters.TEXT & ~filters.COMMAND, bt_get_address_buyer)],
            # TG Star Seller
            G_AWAITING_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, g_get_quantity)],
            G_AWAITING_PRICE_PER_10: [MessageHandler(filters.TEXT & ~filters.COMMAND, g_get_price_per_10)],
            G_AWAITING_ADDRESS_S: [MessageHandler(filters.TEXT & ~filters.COMMAND, g_get_address_seller)],
            # TG Star Buyer
            BG_AWAITING_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, bg_get_quantity)],
            BG_AWAITING_PRICE_PER_10: [MessageHandler(filters.TEXT & ~filters.COMMAND, bg_get_price_per_10)],
            BG_AWAITING_ADDRESS_B: [MessageHandler(filters.TEXT & ~filters.COMMAND, bg_get_address_buyer)],
        },
        fallbacks=[
            CommandHandler('cancel', cancel_post),
            CommandHandler('start', start_command),
            CallbackQueryHandler(select_category, pattern=r'^select_category:'),
        ]
    )
    
    # Add handlers
    app.add_handler(CommandHandler('start', start_command))
    app.add_handler(post_conv_handler)
    app.add_handler(CommandHandler('admin', admin_panel))
    app.add_handler(CallbackQueryHandler(select_category, pattern=r'^select_category:'))
    app.add_handler(CallbackQueryHandler(select_category, pattern=r'^back_to_main'))
    app.add_handler(CallbackQueryHandler(view_ads_menu, pattern=r'^view_ads_menu:'))
    app.add_handler(CallbackQueryHandler(show_ads, pattern=r'^show_ads:'))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, select_category))
    
    # Long polling mode
    print("🤖 ቦቱ እየሮጠ ነው...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()