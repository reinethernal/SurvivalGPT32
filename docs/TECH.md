# SurvivalGPT-32 — техническая документация

Целевая плата: ESP-WROOM-32 / Dev Module, **4 МБ Flash, без PSRAM**. Без внешнего сервера.

Пользовательская инструкция: [README.md](../README.md).

---

## Возможности (кратко)

| Область | Содержание |
|---------|------------|
| База | SKB1, до 1500 карточек / 820 КиБ; сейчас ~415 карточек, 16 категорий (~748 КиБ) |
| Поиск | RAG: лексика + INT8-эмбеддинги классификатора, до 5 кандидатов |
| Диалог | Уточнения из карточки + история в `localStorage` клиента |
| Модели | MLP ~33k INT8 (классификатор/эмбеддинги), GRU ~261k INT8 (эксперимент, не для советов) |
| Калькуляторы | 14 типов (мощность, вода, темп, азимут, …) |
| Журналы | LittleFS, ~48 КиБ / раздел, последние ~20 в UI, без шифрования |
| Android | BLE → SoftAP → bind SoftAP → WebView; проверка `/api/status` по структуре, не по номеру версии |
| Админ | Ключ из Serial; загрузка `.skb`/`.smd`; sleep 1–60 мин |

Ответы **не генерируются** как свободный LLM: выдаётся карточка из Flash/LittleFS.

---

## Прошивка (PlatformIO)

Из корня проекта:

```
python -m pip install platformio
pio run
pio run -t upload --upload-port COMx
pio run -t uploadfs --upload-port COMx
pio device monitor -b 115200
```

Нужны: Python, PlatformIO, драйвер USB-UART, `partitions.csv`. BLE: NimBLE-Arduino 1.4.3.

**Первый переход со старых разделов:** `uploadfs` затирает LittleFS — сохраните данные. Дальше базу лучше обновлять через UI, не `uploadfs`.

Serial Monitor:

- SSID `SurvivalGPT-32`, пароль по умолчанию `survivalgpt32`
- URL `http://192.168.4.1/`
- ключ администратора
- PIN BLE `0000`

### Flash (4 МиБ)

| Раздел | Размер |
|--------|--------|
| NVS/PHY/служебное | ~64 КиБ |
| Приложение | 1856 КиБ |
| Модели A / B | по 320 КиБ |
| LittleFS | 1536 КиБ |

---

## Android

- Модуль: `android/` (SDK 35, **JDK 17**)
- Release APK: `android/app/build/outputs/apk/release/app-release.apk`
- JDK в этой среде: `X:\CODE\leaf\.build-tools\jdk-17` (если системный Java 11)

```
set JAVA_HOME=...jdk-17
cd android
gradlew.bat assembleRelease
```

Поток: BLE UUID → PIN → команда AP → NetworkSpecifier SoftAP → `GET /api/status` → WebView.  
Сервисная панель: long-press на бренд. Web Bluetooth в браузере нет.

HTTP внутри SoftAP **без TLS**. Пароли AP в SharedPreferences не аппаратно шифруются.

---

## BLE radio

После питания — режим BLE-only. Команды GATT: `WIFI ON`, `WIFI OFF`, `WIFI STATUS`, `AP <канал> <пароль>`.  
Статусы: WAIT, ON, OFF, BUSY, ERR. После reboot Wi‑Fi снова выкл. Deep sleep отключает BLE до таймера.

Парсер на ПК: `g++ -std=c++17 tests/radio_cli.cpp -o radio_test`.

---

## HTTP API

Заголовок клиента: `X-Survival-Client: 1`. Админ: `X-Survival-Admin`.

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/` | Веб-UI |
| GET | `/api/status` | `version`, `parameters`, `lm_parameters`, `heap`, `flash`, `clients` |
| POST | `/api/rag` | поиск карточек по `q` |
| POST | `/api/ask` | вопрос → карточка (RAG + fallback) |
| GET | `/api/kb/status\|categories\|search\|card` | справочник |
| GET | `/api/topics`, `/api/topic` | краткие темы |
| GET | `/api/calc` | калькулятор |
| GET/POST | `/api/log` | заметки / общий чат |
| POST | `/api/generate` | экспериментальный LM |
| * | `/api/update/*`, `/api/model/reset`, `/api/sleep`, `/api/admin/status` | сервис |

Companion принимает любой непустой `version` + поле `parameters`.

Веб в прошивку: `python training/embed_web.py` (из `web/index.html` → `firmware/.../web.h`).

---

## База знаний

Формат: [knowledge/FORMAT.md](../knowledge/FORMAT.md).

```
# правки cards.json, затем:
python knowledge/expand_v14.py   # при необходимости структуры ответов
python knowledge/expand_v15.py   # доп. карточки
python knowledge/add_diagrams.py # ASCII + крошечный SVG (:::)
python knowledge/import_ready_gov.py # Ready.gov RU → шаги 1..N (сплит при >4096)
python knowledge/import_kb_md.py docs/KB-FULL-expanded.md  # markdown → cards.json + skb
python knowledge/build.py
python knowledge/build_embed_slim.py   # LittleFS skb + slim builtin
python training/embed_web.py         # после правок web/index.html
```

Схемы в карточках: маркеры `:::ascii` / `:::svg` (см. [FORMAT.md](../knowledge/FORMAT.md)); UI санитизирует SVG. Base64-картинки не используются.

Импорт Ready.gov: число шагов = число пунктов источника (не фиксировано на 3); длинные процедуры режутся на `…-p2` с продолжением нумерации. Кэш HTML в `knowledge/_cache_ready/`.

Загрузка на устройство: UI «Сервис» → `.skb` (ключ админа).  
`seed.py` перезаписывает JSON — не запускать без копии.

---

## Модели

```
python -m pip install -r training/requirements.txt
python training/train.py
python training/train_lm.py
python training/pack_models.py
```

`models/default.smd` — обе модели; слоты A/B во Flash; сброс на встроенные через UI. Архитектура слоёв фиксирована.

---

## Тесты и preview

```
python tests/check.py
python tests/check_lm.py
python tests/check_kb.py
python tests/check_extra.py
python tests/check_survival_v13.py
python web/preview.py
```

Preview: http://127.0.0.1:8765/ , админ-ключ демо `preview-only`.  
На Windows для CLI: `g++ -static`; русские аргументы через `@файл` UTF-8 (`tests/utf8_arg.py`).

---

## История версий (сжато)

| Версия | Суть |
|--------|------|
| v1.1 | BLE-управление Wi‑Fi SoftAP |
| v1.2 | + карточки навигация/лес/город |
| v1.3 | ~500 карточек, RAG top-5, журналы, калькуляторы |
| v1.4+ | Пошаговые ответы, диалог, убрана жёсткая привязка версии API, расширение KB |

Статус: интеграционный прототип. См. также `PROGRESS.md`, `tests/v1-results.txt`.
