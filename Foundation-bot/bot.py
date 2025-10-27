import gspread
from google.oauth2.service_account import Credentials
import asyncio
import logging
import random
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, PassportElementError
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import Command
from datetime import datetime, timedelta
from aiogram.types import CallbackQuery
from aiogram import Router


from pyparsing import empty

###########################################Telegram##########################################################
BOT_TOKEN = "8461388086:AAFlnJQ6KB20uhOflTsqfTVR8nwAWclwIwA"
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)
router = Router()
dp.include_router(router)
CHANNEL_USERNAME = "https://t.me/Level3_Foundation"
video_url = "https://drive.google.com/file/d/1mEGHX4TozAI9AQ3KkSCtEFtmkuEAXf82/view?usp=sharing"
time_to_update_database = 30
##################################Google sheets###############################################################
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]
creds = Credentials.from_service_account_file("_________", scopes=SCOPES)
gc = gspread.authorize(creds)
gs = gc.open("Foundation")
Question_sheet = gs.worksheet("Sheet1")
User_sheet = gs.worksheet("Sheet2")
############################################# Ram Database ###############################################################
_question_database = []
_user_database = []
################################# useful functions ###########################################################
def gdrive_to_direct(url: str) -> str:
    if "drive.google.com" in url and "/d/" in url:
        file_id = url.split("/d/")[1].split("/")[0]
        return f"https://drive.google.com/uc?export=view&id={file_id}"
    return url
#############################################################################################################
def update_full_database():
    global _user_database
    User_sheet.update(f"A2", _user_database)
    print("Database updated successfully")

def getting_questions():
    print("Getting Question Database")
    global _question_database
    if not _question_database:
        _question_database = Question_sheet.get_all_values()
        _question_database.pop(0)
    print(_question_database)
    return _question_database

def getting_users_data():
    print("Getting User Database")
    global _user_database
    if not _user_database:
        _user_database = User_sheet.get_all_values()
        _user_database.pop(0)
    print(f"user database : {_user_database}")

def find_by_id(user_id: str):
    global _user_database
    for user in _user_database:
        if user[0] == user_id:
            print("user found")
            return user
    print("user not found")
    return None

def update_user_data(user_row):
    index = None
    for i in range(len(_user_database)):
        if user_row[0] == _user_database[i][0]:
            index =i
    for i in range(9):
        _user_database[index][i] = user_row[i]
    print("user data updated successfully!")

async def is_user_subscribed(bot, user_id):
    try:
        member = await bot.get_chat_member(chat_id="@Level3_Foundation", user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception as e:
        print("Error checking subscription:", e)
        return False


def question_maker(quest_num):
    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=_question_database[quest_num - 1][2], callback_data=f"1 {quest_num}")],
        [InlineKeyboardButton(text=_question_database[quest_num - 1][3], callback_data=f"2 {quest_num}")],
        [InlineKeyboardButton(text=_question_database[quest_num - 1][4], callback_data=f"3 {quest_num}")],
        [InlineKeyboardButton(text=_question_database[quest_num - 1][5], callback_data=f"4 {quest_num}")],
    ])
    return buttons

def randomizeed_test():
    nums1 = random.sample(range(1, 51), 20)
    nums2 = random.sample(range(51, 101), 20)
    all_nums = nums1 + nums2
    print(all_nums)
    print("test numbers randomized")
    return ', '.join(str(n) for n in all_nums)

def randomized_math_test():
    nums1 = random.sample(range(1, 51), 20)
    print("test numbers randomized")
    return ', '.join(str(n) for n in nums1)

def randomized_english_test():
    nums2 = random.sample(range(51, 101), 20)
    print("test numbers randomized")
    return ', '.join(str(n) for n in nums2)

def split_to_int(s: str):
    # Split by comma, strip spaces, and convert each part to int
    return [int(x.strip()) for x in s.split(",") if x.strip().isdigit()]

def remaining_minutes(start_time_str: str) -> int:
    start_time = datetime.strptime(start_time_str, "%Y-%m-%d %H:%M:%S.%f")
    duration = timedelta(minutes=40)
    end_time = start_time + duration
    now = datetime.now()
    remaining = end_time - now
    return int(remaining.total_seconds() // 60)  # can be negative
############################################# Message Handlers ###############################################
@dp.message(Command("help"))
async def help_handler(message: types.Message):
    await message.answer("Botda qandaydir muammo yuzaga kelgan bolsa @kahogi ga murojaat eting!!!")
    await bot.send_message(chat_id=1476113948, text=f"Problem occured user_id = {message.from_user.id}")

@dp.message(Command("start"))
async def start(message: types.Message):
    global _user_database
    user_id = message.from_user.id
    username = message.from_user.username
    user_name = message.from_user.full_name
    user_data = find_by_id(str(user_id))
    if user_data is None:
        arr = [str(user_id), username, user_name]
        for i in range(13):
            arr.append("NO")
        _user_database.append(arr)
        print(f"user added successfully!\n {_user_database}")
        contact_button = KeyboardButton(text="📱 Telefon raqam ulashish", request_contact=True)
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[contact_button]],
            resize_keyboard=True,
            one_time_keyboard=True
        )
        await message.answer("Iltimos biroz kuting \nVideo jo'natilmoqda👇")
        await message.answer_video(
            video=gdrive_to_direct(video_url),
            caption="Xush kelibsiz!\nLoyihamiz bilan video orqali tanishib chiqing! 👆"
        )
        await message.answer("Iltimos telefon raqamimngizni pastdagi tugma orqali jo'nating 👇", reply_markup=keyboard)
    else:
        if user_data[8] != "NO": ###checking for sertificate status
            await message.answer("Siz imtixon topshirib bo'lgansiz!\nE'tiboringiz uchun raxmat",)
        else:
            contact_button = KeyboardButton(text="📱 Telefon raqam ulashish", request_contact=True)
            keyboard = ReplyKeyboardMarkup(
                keyboard=[[contact_button]],
                resize_keyboard=True,
                one_time_keyboard=True
            )
            await message.answer("Iltimos telefon raqamimngizni jo'nating 👇", reply_markup=keyboard)





class Registration(StatesGroup):
    waiting_for_fullname = State()
    waiting_for_passport = State()
    waiting_for_school = State()
    waiting_for_class = State()
    finished = State()
# ------------------------------
# Start command
# ------------------------------
@dp.message(lambda message: message.contact)
async def start_handler(message: types.Message, state: FSMContext):
    await message.answer(
        f"📱 Telefon raqam saqlandi... ",
        reply_markup=ReplyKeyboardRemove()
    )
    user_data = find_by_id(str(message.from_user.id))
    user_data[4] = message.contact.phone_number
    await message.answer("👋 Salom\nHurmatli o'quvchi marhamat ism familiyangizni to'liq yozib yuboring!\n➡️Ism Familiya", reply_markup = None)


    await state.set_state(Registration.waiting_for_fullname)
# ------------------------------
# Step 1: Full name
# ------------------------------
@dp.message(Registration.waiting_for_fullname)
async def get_fullname(message: types.Message, state: FSMContext):
    fullname = message.text.strip()
    if len(fullname.split()) < 2:
        await message.answer("❗ Iltimos ko'rsatilganidek qilib yozing!\nIsm Familiya.")
        return
    await state.update_data(fullname=fullname)
    await message.answer("✅ Juda soz\nEndi passport yoki metrka ID raqamini kiriting...\nMisol uchun: AB1234567")
    await state.set_state(Registration.waiting_for_passport)
# ------------------------------
# Step 2: Passport
# ------------------------------
@dp.message(Registration.waiting_for_passport)
async def get_passport(message: types.Message, state: FSMContext):
    passport_id = message.text.strip()
    if len(passport_id) != 9 and len(passport_id) != 7:
        await message.answer("❗ Iltimos passport yoki metrka ID raqamingizni to'g'ri yozib jo'nating...\nPassport 9 xonali\nMetrka 7 xonali\nMisol uchun: AB1234567")
        return
    await message.answer("✅ Juda soz\nEndi maktab nomini kiriting...\nMisol uchun: 38-DIMI")
    await state.update_data(passport=passport_id)
    await state.set_state(Registration.waiting_for_school)
    #XAMMAQAYAYMAQMASHEYDA



# ------------------------------
# Step 3: After registration
# ------------------------------
@dp.message(Registration.waiting_for_school)
async def get_school(message: types.Message, state: FSMContext):
    school_id = message.text.strip()
    await state.update_data(school_id=school_id)
    await message.answer("✅ Juda soz\nEndi sinfingizni kiriting...\nMisol uchun: 9 - A")
    await state.set_state(Registration.waiting_for_class)

@dp.message(Registration.waiting_for_class)
async def get_class(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    class_id = message.text.strip()
    await state.update_data(class_id=class_id)
    user_data = await state.get_data()
    fullname = user_data["fullname"]
    passport_id = user_data["passport"]
    school_id = user_data["school_id"]
    await state.set_state(Registration.finished)
    user_row = find_by_id(str(user_id))
    user_row[1] = message.from_user.username
    user_row[3] = fullname
    user_row[2] = message.from_user.full_name
    user_row[5] = passport_id
    user_row[12] = school_id
    user_row[13] = class_id
    update_user_data(user_row)
    sertificate_button = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Milliy sertifikat matematika / SAT", callback_data="math")],
        [types.InlineKeyboardButton(text="IELTS / Multilevel", callback_data="english")],
        [types.InlineKeyboardButton(text="Davom etish", callback_data="continue")]
    ])
    await message.answer("‼️Sertifikatlaringizni belgilang\nAgar sertifikatlaringizni belgilab bo'lgan bo'lsangiz yoki sizda sertifikat bo'lmasa davom etish tugmasini bosing",
                         reply_markup=sertificate_button)

@dp.message(Registration.finished)
async def after_registration(message: types.Message):
    pass

@router.callback_query(F.data.in_(["math", "english"]))
async def sertificate_handler(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer("‼️Sizning sertifikatingiz ro‘yxatga olindi...")
    user_id = callback.from_user.id
    user_row = find_by_id(str(user_id))
    data = callback.data
    if data == "math":
        user_row[15] = "Yes"
    else:
        user_row[14] = "Yes"
    update_user_data(user_row)



@router.callback_query(F.data == "continue")
async def continue_handler(callback: types.CallbackQuery, state: FSMContext):
    join_button = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✈️Kanalga o'tish✈️", url = CHANNEL_USERNAME)],
        [types.InlineKeyboardButton(text="✅Tekshirish✅", callback_data="check_sub")],
    ])
    await callback.message.delete()
    await callback.message.answer(
        "Yangiliklar bilan xabardor bo'lish uchun,kanalimizga qo'shiling. Qo'shilmasangiz botimiz ishlamaydi. Iltimos qo'shilib davom eting!",
        reply_markup=join_button)




@dp.callback_query(lambda c: c.data == "check_sub")
async def check_subscription(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    if await is_user_subscribed(bot, user_id):
        await callback.message.delete()
        await callback.message.answer("✅ Tayyor! \n"
                                            "(Agar qaysidir malumotingizni notog'ri kiritgan bo'lsangiz /start tugmasi"
                                      " orqali malumotlaringizni qayta kiriting \n Test boshlanganidan so'ng ma'lumotlaringizni o'zgartira olmaysiz!!!)\n"
                                         "Test davomiyligi 40 daqiqa!\n"
                                         "20 ta matematikadan savol\n"
                                         "20 ta ingliz tilidan savol\n"
                                      "(Agar sizning sertifikatingiz bo'lsa shu fandan savollar ishlamaysiz)"
                                         "Siz quyidagi tugma orqali testni boshlashingiz mumkin...\n"
                                         "Omad !👇",
                                      reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text= "Start", callback_data="start")]]),)
        user_data = find_by_id(str(user_id))
        user_data [6] = "Yes"
        update_user_data(user_data)

    else:
        await callback.answer("❌ Iltimos kanalimizga a'zo bo'ling, yo'qsa botimiz ishlamaydi!", show_alert=True)


@dp.callback_query(F.data == "start")
async def handle_start_button(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user_data = find_by_id(str(user_id))
    if user_data[14] == "Yes" or user_data[15] == "Yes":
        if user_data[14] == "Yes" and user_data[15] != "Yes":
            test_numbers = randomized_math_test()
            user_data[7] = test_numbers
            user_data[10] = str(datetime.now())
            print(user_data[10])
            test_num = split_to_int(user_data[7])[0]
            reply_markup = question_maker(test_num)
            user_data[9] = ''.join(str(random.randint(0, 9)) for _ in range(15))
            await callback.message.delete()
            await callback.message.answer_photo(
                photo=gdrive_to_direct(_question_database[test_num - 1][1]),
                caption=f"1 - Savol\n"
                        f"Qolgan vaqt : {remaining_minutes(user_data[10])} minutes\n",
                reply_markup=reply_markup
            )
            update_user_data(user_data)
            return
        elif user_data[15] == "Yes" and user_data[14] != "Yes":
            test_numbers = randomized_english_test()
            user_data[7] = test_numbers
            user_data[10] = str(datetime.now())
            print(user_data[10])
            test_num = split_to_int(user_data[7])[0]
            reply_markup = question_maker(test_num)
            user_data[9] = ''.join(str(random.randint(0, 9)) for _ in range(15))
            await callback.message.delete()
            await callback.message.answer_photo(
                photo=gdrive_to_direct(_question_database[test_num - 1][1]),
                caption=f"1 - Savol\n"
                        f"Qolgan vaqt : {remaining_minutes(user_data[10])} minutes\n",
                reply_markup=reply_markup
            )
            update_user_data(user_data)
            return
        else:
            user_data[9] = ''.join(str(random.randint(0, 9)) for _ in range(15))
            await callback.message.delete()
            await callback.message.answer(
                text=f"Sizning sertifikatlaringiz sababli:\n"
                     f"Sizning umumiy to'plagan balingiz..\n\n"
                     f"40 / 40 \n\n"
                     f"Imtixon natijalarini tasdiqlovchi raqam...\n\n"
                     f"{user_data[9]} \n\n"
                     f"Iltimos xabarni yo'qotmang!"
            )
            update_user_data(user_data)
            return


    test_numbers = randomizeed_test()
    user_data[7] = test_numbers
    user_data[10] = str(datetime.now())
    print(user_data[10])
    test_num = split_to_int(user_data[7])[0]
    reply_markup = question_maker(test_num)
    user_data[9] = ''.join(str(random.randint(0, 9)) for _ in range(15))
    update_user_data(user_data)
    await callback.message.delete()
    await callback.message.answer_photo(
        photo = gdrive_to_direct(_question_database[test_num-1][1]),
        caption = f"1 - Savol\n"
                  f"Qolgan vaqt : {remaining_minutes(user_data[10])} minutes\n",
        reply_markup=reply_markup
    )

@router.callback_query(F.data.startswith(("1 ", "2 ", "3 ", "4 ")))
async def handle_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    answer, quest_num = callback.data.split()
    user_row = find_by_id(str(user_id))
    quest_num = int(quest_num)
    answer = int(answer)
    quest_index = split_to_int(user_row[7]).index(quest_num)
    if user_row[14] == "NO" and user_row[15] == "NO":
        # if time is up
        if remaining_minutes(user_row[10]) < 0:
            await callback.message.delete()
            score = int(user_row[11]) if user_row[11].isdigit() else 0
            await callback.message.answer(
                text=f"Sizning vaqtingiz tugadi!"
                     f"Sizning umumiy to'plagan balingiz..\n\n"
                     f"{score} / 40 \n\n"
                     f"Imtixon natijalarini tasdiqlovchi raqam...\n\n"
                     f"{user_row[9]} \n\n"
                     f"Iltimos xabarni yo'qotmang!"
            )
            return

        if user_row[8] == "NO":
            user_row[8] = f"{str(answer)} , "
            print("answaers : ", user_row[8])
        else:
            arr = split_to_int(user_row[8])
            arr.append(answer)
            user_row[8] = ",".join(map(str, arr)) + ","
            print("answaers : ", user_row[8])
        print("quest index:", quest_index)
        if _question_database[quest_num - 1][answer + 1] == _question_database[quest_num - 1][6]:
            if user_row[11] == "NO":
                user_row[11] = "1"
            else:
                val = int(user_row[11])
                user_row[11] = str(val + 1)
        update_user_data(user_row)
        if quest_index + 1 != 40:
            test_num = split_to_int(user_row[7])[quest_index + 1]
            reply_markup = question_maker(test_num)
            await callback.message.delete()
            await callback.message.answer_photo(
                photo=gdrive_to_direct(_question_database[test_num - 1][1]),
                caption=f"{quest_index + 2} - Savol\n"
                        f"Qolgan vaqt : {remaining_minutes(user_row[10])} minutes\n",
                reply_markup=reply_markup
            )

        else:
            await callback.message.delete()
            score = int(user_row[11]) if user_row[11].isdigit() else 0
            await callback.message.answer(
                text=f"Sizning umumiy to'plagan balingiz..\n\n"
                     f"{score} / 40 \n\n"
                     f"Imtixon natijalarini tasdiqlovchi raqam...\n\n"
                     f"{user_row[9]} \n\n"
                     f"Iltimos xabarni yo'qotmang!"
            )
            #agar sertifikat bolsa
    elif user_row[15] == "Yes" or user_row[14] == "Yes":
        if remaining_minutes(user_row[10])-20 < 0:
            await callback.message.delete()
            score = int(user_row[11]) if user_row[11].isdigit() else 0
            await callback.message.answer(
                text=f"Sizning vaqtingiz tugadi!"
                     f"Sizning umumiy to'plagan balingiz..\n\n"
                     f"{score+20} / 40 \n\n"
                     f"Imtixon natijalarini tasdiqlovchi raqam...\n\n"
                     f"{user_row[9]} \n\n"
                     f"Iltimos xabarni yo'qotmang!"
            )
            return
        if user_row[8] == "NO":
            user_row[8] = f"{str(answer)} , "
            print("answaers : ", user_row[8])
        else:
            arr = split_to_int(user_row[8])
            arr.append(answer)
            user_row[8] = ",".join(map(str, arr)) + ","
            print("answaers : ", user_row[8])
        print("quest index:", quest_index)
        if _question_database[quest_num - 1][answer + 1] == _question_database[quest_num - 1][6]:
            if user_row[11] == "NO":
                user_row[11] = "1"
            else:
                val = int(user_row[11])
                user_row[11] = str(val + 1)
        update_user_data(user_row)
        if quest_index + 1 != 20:
            test_num = split_to_int(user_row[7])[quest_index + 1]
            reply_markup = question_maker(test_num)
            await callback.message.delete()
            await callback.message.answer_photo(
                photo=gdrive_to_direct(_question_database[test_num - 1][1]),
                caption=f"{quest_index + 2} - Savol\n"
                        f"Qolgan vaqt : {remaining_minutes(user_row[10]) - 20} minutes\n",
                reply_markup=reply_markup
            )

        else:
            await callback.message.delete()
            score = int(user_row[11]) if user_row[11].isdigit() else 0
            await callback.message.answer(
                text=f"Sizning umumiy to'plagan balingiz..\n\n"
                     f"{score+20} / 40 \n\n"
                     f"Imtixon natijalarini tasdiqlovchi raqam...\n\n"
                     f"{user_row[9]} \n\n"
                     f"Iltimos xabarni yo'qotmang!"
            )

# ------------------------------
# Fallback for any other message
# ------------------------------
@dp.message()
async def fallback(message: types.Message):
    await message.answer("Iltimos kuting\nAgar bot ishlamasa yoki qandaydir muammo yuzaga kelsa /start tugmasini bosing yoki @kahogi ga murojaat eting!")

# ==========================
# RUN BOT
# ==========================
async def scheduler():
    while True:
        await asyncio.sleep(time_to_update_database)
        update_full_database()

async def main():
    asyncio.create_task(scheduler())

    await dp.start_polling(bot)

if __name__ == "__main__":
    print("🚀 Bot is starting...")
    getting_questions()
    getting_users_data()
    asyncio.run(main())