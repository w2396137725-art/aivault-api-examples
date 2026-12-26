# Примеры работы с API AIVault

[English](README.md) · Русский · [简体中文](README.zh-CN.md)

Узнайте, какие модели доступны вашему ключу, отправьте запрос и сравните два ответа. Для Python 3.9+ и Node.js 18+ хватает стандартных библиотек. Для командной строки нужны Bash 3.2+, curl 7.55+ и обычные утилиты Unix.

| Сайт | Базовый адрес API | Публичные цены |
| --- | --- | --- |
| [Россия](https://ru.aivessio.com) | `https://ru-api.aivessio.com/v1` | [Цены в USD](https://ru.aivessio.com/pricing) |
| [Глобальный](https://hub.aivessio.com) | `https://api.aivessio.com/v1` | [Цены в USD](https://hub.aivessio.com/pricing) |

## Первый запрос

Создайте отдельный ключ с небольшим лимитом расходов. Передайте его через менеджер секретов или введите в локальном терминале Bash либо zsh после команды `read`. Работайте из корня проекта. Если переменная уже задана, пропустите первые три строки. Файл [.env.example](.env.example) служит справкой, скрипты читают только переменные окружения.

```sh
set +x
read -r -s AIVAULT_API_KEY
export AIVAULT_API_KEY
export AIVAULT_BASE_URL=https://ru-api.aivessio.com/v1
python3 client.py models
```

Команда запрашивает `GET /v1/models` с авторизацией. Сверьте точный ID, возможности модели и тариф. Примеры ниже используют ID из каталога на 26 декабря 2026 года. Их можно заменить без изменения кода. Генерация оплачивается по фактическому расходу. Баланс ведётся в долларах США. При оплате рублями сумма к оплате рассчитывается до подтверждения платежа.

```sh
export AIVAULT_MODEL=deepseek-v4.1-flash-1214
export AIVAULT_MODEL_2=qwen4-max
python3 client.py chat
```

Вы получите краткое объяснение HTTP 429. Лимит ответа в примере составляет 256 токенов. Для каждой операции выберите один клиент.

| Задача | Python | Node.js | cURL |
| --- | --- | --- | --- |
| Каталог | `python3 client.py models` | `node client.mjs models` | `bash curl.sh models` |
| Диалог | `python3 client.py chat` | `node client.mjs chat` | `bash curl.sh chat` |
| Поток | `python3 client.py stream` | `node client.mjs stream` | `bash curl.sh stream` |
| Две модели | `python3 client.py compare` | `node client.mjs compare` | `bash curl.sh compare` |
| Изображение | `python3 client.py vision chart.png` | `node client.mjs vision chart.png` | `bash curl.sh vision chart.png` |

`compare` делает два последовательных запроса с одним заданием. Расход учитывается отдельно. Для `vision` выберите модель, принимающую изображения и возвращающую текст. Клиент отправит содержимое локального PNG или JPEG до 1 МиБ. Используйте файл без конфиденциальных данных. Python и Node.js собирают текст из событий SSE и проверяют завершение потока. В cURL смотрите исходный поток и проверяйте событие `[DONE]`.

## Подключение инструментов

- [Claude Code](docs/claude-code.md) использует адрес без `/v1`. См. [проверенные параметры и ограничения](https://ru.aivessio.com/guides/claude-code).
- [Cline](docs/cline.md) использует адрес с `/v1`. См. [пример и расходы](https://ru.aivessio.com/guides/cline-deepseek-claude).
- [Миграция с OpenRouter](docs/openrouter.md) и [диагностика ошибок](docs/troubleshooting.md).

Для локальной проверки всех трёх клиентов выполните `python3 -B -m unittest discover -s tests -v`. Тесты заменяют сетевые ответы фикстурами. Ключ не требуется. Не публикуйте ключи в коде, скриншотах и логах. В конце выполните `unset AIVAULT_API_KEY AIVAULT_MODEL AIVAULT_MODEL_2 AIVAULT_BASE_URL` и отзовите временный ключ в кабинете.

[MIT](LICENSE) распространяется только на примеры, тесты и документацию этого репозитория. Сам сервис, другие проекты, веса моделей, логотипы и товарные знаки в лицензию не входят.
