from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

BTN_START = "▶️ Начать"
BTN_PAUSE = "⏸ Пауза"
BTN_RESUME = "▶️ Продолжить"
BTN_FINISH = "🏁 Завершить"

BTN_START_SET = {BTN_START, "▶️ Boshlash"}
BTN_PAUSE_SET = {BTN_PAUSE, "⏸ Pauza"}
BTN_RESUME_SET = {BTN_RESUME, "▶️ Davom etish"}
BTN_FINISH_SET = {BTN_FINISH, "🏁 Yakunlash"}


def worker_idle_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=BTN_START)]],
        resize_keyboard=True,
    )


def worker_active_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_PAUSE), KeyboardButton(text=BTN_FINISH)],
        ],
        resize_keyboard=True,
    )


def worker_paused_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_RESUME), KeyboardButton(text=BTN_FINISH)],
        ],
        resize_keyboard=True,
    )
