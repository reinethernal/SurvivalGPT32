# SurvivalGPT-32

Автономный справочник на случай ЧС: **ESP32** + Android-компаньон.  
Работает **без интернета и облака** — инструкции из локальной базы на плате.

> При угрозе жизни звоните **112**. Это справочник, не замена врачам, диспетчеру и спасателям.

## Возможности

- **Диалог** — ситуация → уточнения → пошаговая инструкция из карточки
- **Справочник** — вода, первая помощь, пожар, холод, лес, город, эвакуация и др. (~760 карточек)
- **Схемы** — ASCII / крошечный SVG в ответах (где есть)
- **Калькуляторы** — вода, энергия, навигация и др. (считаются на ESP32)
- **Заметки и общий чат** — для клиентов, подключённых к точке доступа платы

Ответы **не выдумываются** как у облачного ChatGPT: выдаётся карточка из Flash / LittleFS (поиск + RAG по локальной базе).

## Быстрый старт (пользователь)

### Приложение

1. Соберите или возьмите APK: `android/app/build/outputs/apk/release/app-release.apk`
2. Включите Bluetooth, выдайте разрешения
3. Питание на ESP32 → в приложении **«Подключить»**
4. PIN Bluetooth: **0000** (на части телефонов **000000**)
5. Wi‑Fi SoftAP: **SurvivalGPT-32** / пароль **`survivalgpt32`**
6. После «Готово» откроется панель — задайте вопрос

Сервисные кнопки (Wi‑Fi и т.п.): **долгое нажатие** на «SurvivalGPT-32».

### Браузер

1. Поднимите SoftAP через приложение («Подключить»)
2. Подключитесь к Wi‑Fi **SurvivalGPT-32**
3. Откройте http://192.168.4.1/

Сеть без интернета — так и задумано.

## Железо

| | |
|--|--|
| Плата | ESP-WROOM-32 / Dev Module |
| Flash | **4 МБ**, без PSRAM |
| Связь | SoftAP + BLE (NimBLE), HTTP на `192.168.4.1` |

## Сборка прошивки

Нужны Python, [PlatformIO](https://platformio.org/), драйвер USB‑UART.

```bash
cd SurvivalGPT32   # корень репозитория с platformio.ini
pio run
pio run -t upload --upload-port COMx
pio run -t uploadfs --upload-port COMx   # LittleFS: база knowledge.skb
pio device monitor -b 115200
```

В Serial: SSID, пароль, URL, **ключ администратора**, PIN BLE.

Первый `uploadfs` затирает LittleFS. Дальше базу удобнее обновлять через UI («Сервис» → `.skb`).

## Android

JDK **17**, модуль `android/`:

```bash
cd android
./gradlew assembleRelease    # Windows: gradlew.bat
```

APK: `android/app/build/outputs/apk/release/app-release.apk`.

Поток: BLE → SoftAP → bind к сети платы → WebView с UI.

## База знаний

Формат **SKB1**: до 1500 карточек, файл ≤ ~820 КиБ, ответ ≤ 4096 байт UTF‑8.  
См. [knowledge/FORMAT.md](knowledge/FORMAT.md).

```bash
# правка cards.json или импорт из docs/KB-FULL-expanded.md
python knowledge/import_kb_md.py docs/KB-FULL-expanded.md
python knowledge/build_embed_slim.py
python training/embed_web.py          # после правок web/index.html
```

Полный текстовый дамп: [docs/KB-FULL-expanded.md](docs/KB-FULL-expanded.md).  
Технические детали (API, разделы Flash, модели): **[docs/TECH.md](docs/TECH.md)**.

## Структура репозитория

```
firmware/SurvivalGPT32/   прошивка ESP32
android/                  компаньон
web/                      UI (вшивается в web.h)
knowledge/                cards.json, сборка SKB
data/knowledge.skb        образ базы для LittleFS
docs/                     TECH.md, дампы KB
training/                 обучение/упаковка моделей
```

## Важно

- История диалога — в браузере/приложении (`localStorage`); на плате — база и журналы
- Не пишите пароли и секреты в заметки/чат
- HTTP внутри SoftAP без TLS
- Контент карточек — справочный; источники указаны у карточек, формулировки адаптированы

## Лицензия

Уточните лицензию кода в репозитории при публикации. Материалы базы сохраняют ограничения исходных открытых руководств (Ready.gov / CDC и др.) — см. поля `source` у карточек.
