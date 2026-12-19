# Runbook

## Як запустити

Запуск сервісу з публічного релізного образу GHCR (порт `8000`, обов'язкова змінна `APP_ENV`):

```sh
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/marnyidanylo/engineering-culture-2026-kn42-marnyi:v0.1.0
```

Для запуску з `/summary` додатково передайте `-e INTERNAL_API_KEY=<ключ>`.

Локальний запуск із клону репозиторію (має бути створений `.env` з `APP_ENV=local`):

```sh
make run
```

## Як перевірити, що сервіс живий

Перевірте HTTP-відповідь ендпойнта `/health`, скрипт доступності та лічильники `/metrics`:

```sh
curl -fsS http://127.0.0.1:8000/health
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
```

Очікувана відповідь `/health`: `{"status":"ok","version":"0.1.0"}` (код `200`, код виходу `healthcheck.py` дорівнює `0`).

## Де логи

Сервіс пише структуровані JSON-логи у `stdout` (`PYTHONUNBUFFERED=1`, власний access-лог `uvicorn` вимкнений) з полями `ts`, `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`. Перегляд логів фонового контейнера:

```sh
docker ps --filter "ancestor=ghcr.io/marnyidanylo/engineering-culture-2026-kn42-marnyi:v0.1.0"
docker logs --tail 100 -f <container_id>
```

При локальному запуску `make run > service.log 2>&1` пошук помилок і конкретного запиту за `request_id`:

```sh
grep '"level": "error"' service.log
grep '"status": 404' service.log | head -5
```

## Як відкотити реліз

У разі падіння нової версії одразу поверніть попередній стабільний тег `v0.1.0`:

```sh
docker run --rm -p 8000:8000 ghcr.io/marnyidanylo/engineering-culture-2026-kn42-marnyi:v0.1.0
```

Детальна процедура, приклад логу падіння та перевірка після відкату описані в [docs/rollback.md](rollback.md).

## Аварії з масовими 500

Як переконатися, що сервіс почав віддавати `500`, і знайти причину за 1 хвилину:

```sh
curl -fsS http://127.0.0.1:8000/metrics
grep '"status": 500' incident.log | head -5
grep -A 15 '"status": 500' incident.log | head -20
```

Що робити першим:

1. Перевірити `errors_total` та розбивку `status_codes` у `/metrics`, а також точний час початку (`ts`) і виняток (`error`) у JSON-логах.
2. Якщо причина у недавньому злитті на `main` - зупинити шкоду відкатом через `git revert <хеш>` у новій гілці + PR або переключенням контейнера на попередній стабільний тег (`docs/rollback.md`).
3. Після відновлення перевірити `python3 tools/healthcheck.py http://127.0.0.1:8000` (код виходу `0`) та прогнати навантаження `python3 tools/load.py --seconds 120`.