# bot/keyboards.py


@router.callback_query(F.data == "shop")
async def shop(cb: CallbackQuery):
await cb.message.edit_text("🛒 Do‘kon — vaqtincha demo. Tez orada to‘lovlar qo‘shiladi.", reply_markup=shop_menu())


@router.callback_query(F.data == "buy_energy")
async def buy_energy(cb: CallbackQuery):
# TODO: To'lov integratsiyasi (Stars/Click/Payme) qo'shing.
await db.give_energy(cb.from_user.id, 3)
await cb.answer("Energiya +3!", show_alert=True)


@router.callback_query(F.data == "buy_premium")
async def buy_premium(cb: CallbackQuery):
# TODO: To'lov integratsiyasi. Hozircha demo sifatida yoqamiz.
await db.set_premium(cb.from_user.id, 1)
await cb.answer("Premium yoqildi! 🎉", show_alert=True)


@router.callback_query(F.data == "back")
async def back(cb: CallbackQuery):
await cb.message.edit_text("Asosiy menyu", reply_markup=main_menu())


@router.message(F.web_app_data)
async def on_webapp_data(message: Message):
# WebApp'dan keladigan JSON: {"score": int, "energy_spent": 1}
import json
try:
data = json.loads(message.web_app_data.data)
score = int(data.get("score", 0))
energy_spent = int(data.get("energy_spent", 1))
except Exception:
return


# Energiya tekshiruv (soddalashtirilgan)
user = await db.get_user(message.from_user.id)
energy = (user["energy"] or 0)
if energy <= 0:
await message.answer("⚡ Energiya tugagan. Do‘kondan to‘ldiring yoki kuting.")
return


await db.take_energy(message.from_user.id, energy_spent)


# Premium 2x coin bonusi
reward = max(1, score // 5)
if DOUBLE_COIN_PREMIUM and (user["premium"] or 0) == 1:
reward *= 2


await db.add_coins(message.from_user.id, reward)
await db.save_score(message.from_user.id, score)


await message.answer(f"🔥 Natija qabul qilindi!\n🏁 Score: {score}\n💰 Mukofot: +{reward} coin")

