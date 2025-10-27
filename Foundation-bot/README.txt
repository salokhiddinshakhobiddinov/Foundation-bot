Railway Deploy Instructions

1️⃣ GitHub'da yangi repo oching (masalan: foundation-bot)
2️⃣ Quyidagi fayllarni joylashtiring:
   - bot.py
   - requirements.txt
   - Procfile
   - .env.example
   - credentials.json
3️⃣ Railway.app saytiga kiring → "New Project" → "Deploy from GitHub repo"
4️⃣ Build Command: pip install -r requirements.txt
5️⃣ Start Command: python bot.py
6️⃣ Variables bo‘limida BOT_TOKEN ni qo‘shing
7️⃣ credentials.json faylni Railway “Files” bo‘limiga yuklang
8️⃣ Deploy bosing — bot ishga tushadi 🚀
