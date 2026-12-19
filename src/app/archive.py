"""Вікно останніх звернень до списку записів.

Модуль рахує, скільки записів бачили останні читачі, і раз на кілька звернень
віддає середнє. Потрібен для майбутньої сторінки статистики: там хочуть бачити,
наскільки великі списки просять клієнти, не зберігаючи кожен запит окремо.

Вікно живе в памʼяті процесу. Раз на зміну (дефолт девʼяносто секунд) воно
оновлюється, бо значення з попередньої зміни вже не описують поточне
навантаження.
"""

from __future__ import annotations

import time

# Скільки секунд вікно вважається свіжим.
WINDOW_SECONDS = 90

# Кожне яке звернення віддає середнє. Проміжні лише накопичують значення, щоб
# не рахувати суму на кожен запит.
SAMPLE_EVERY = 3


class RecentWindow:
    def __init__(self) -> None:
        self._started = time.monotonic()
        self._seen: list[int] = []
        self._calls = 0

    def observe(self, count: int) -> float | None:
        """Записати розмір списку. Повертає середнє на кожному третьому виклику."""
        now = time.monotonic()
        if now - self._started >= WINDOW_SECONDS:
            # Оновлюємо вікно один раз і переносимо відлік часу на новий період.
            self._seen.clear()
            self._started = now

        self._calls += 1
        self._seen.append(count)

        if self._calls % SAMPLE_EVERY:
            return None

        if not self._seen:
            return None

        return round(sum(self._seen) / len(self._seen), 2)


window = RecentWindow()


def test_window_rotation_does_not_raise_zero_division():
    win = RecentWindow()
    win._started -= 1000

    results = [win.observe(count) for count in range(1, 10)]

    assert results[2] is not None
    assert results[5] is not None
    assert results[8] is not None
