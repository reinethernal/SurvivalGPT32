"""v1.5: add ~200 real procedure cards (no checklist spam). Uses expand_v14 detailize."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
from expand_v14 import BANKS, FOOT, OVERRIDE, detailize, enrich_tags, pack  # noqa: E402

S = {
    "cdc_water": "https://www.cdc.gov/water-emergency/about/",
    "cdc_outage": "https://www.cdc.gov/natural-disasters/response/what-to-do-protect-yourself-during-a-power-outage.html",
    "cdc_disaster": "https://www.cdc.gov/natural-disasters/response/",
    "cdc_chem": "https://www.cdc.gov/chemical-emergencies/response/shelter-in-place.html",
    "cdc_ticks": "https://www.cdc.gov/ticks/prevention/",
    "ready_kit": "https://www.ready.gov/kit",
    "ready_power": "https://www.ready.gov/power-outages",
    "ready_fire": "https://www.ready.gov/home-fires",
    "ready_flood": "https://www.ready.gov/floods",
    "ready_plan": "https://www.ready.gov/plan",
    "ready_winter": "https://www.ready.gov/winter-weather",
    "ready_evac": "https://www.ready.gov/evacuation",
    "ready_water": "https://www.ready.gov/water",
    "ready_comms": "https://www.ready.gov/get-tech-ready",
    "ready_heat": "https://www.ready.gov/heat",
    "ready_thunder": "https://www.ready.gov/thunderstorms-lightning",
    "foodsafety": "https://www.foodsafety.gov/food-safety-charts/food-safety-during-power-outage",
    "redcross_fa": "https://www.redcross.org/take-a-class/first-aid",
    "redcross_bleed": "https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/bleeding.html",
    "nps_hike": "https://home.nps.gov/articles/hiking-safety.htm",
    "nps_fire": "https://www.nps.gov/articles/campfires.htm",
    "nws_flood": "https://www.weather.gov/pbz/floods",
    "nws_heat": "https://www.weather.gov/safety/heat",
    "nws_cold": "https://www.weather.gov/safety/cold",
    "nws_thunder": "https://www.weather.gov/safety/thunderstorms",
    "fema_radio": "https://www.ready.gov/alerts",
    "who_hygiene": "https://www.who.int/health-topics/handwashing",
    "mchs_forest": "https://67.mchs.gov.ru/deyatelnost/propaganda/pamyatka-zabludivshimsya-v-lesu",
    "rei_nav": "https://www.rei.com/learn/expert-advice/navigation-basics.html",
}

NEW: list[dict] = []


def add(cat, cid, title, tags, related, src, seed: str):
    NEW.append(
        {
            "id": cid,
            "title": title,
            "category": cat,
            "tags": tags.split("|") if isinstance(tags, str) else tags,
            "related": related.split() if isinstance(related, str) else related,
            "source": S[src],
            "answer": seed,
        }
    )


# ---- Вода ----
W = "Вода"
add(W, "wat-bottle-store", "Срок и хранение бутилированной воды", "бутылка|срок|хранить запас воды", "wat-store water", "ready_water", "Держите заводскую воду в прохладе без прямого солнца; проверяйте срок; после вскрытия используйте быстро.")
add(W, "wat-hot-tap", "Горячая вода из бойлера", "бойлер|горячая вода пить|бак нагрева", "water water-heating", "cdc_water", "Вода из бойлера/накопителя может быть условно пригодной только если службы так указали; иначе предпочитайте холодную магистраль после кипячения.")
add(W, "wat-rain", "Дождевая вода", "дождь|собрать дождевую|жёлоб", "wat-cloudy water-boil", "cdc_water", "Собирайте с чистых поверхностей в чистую тару, осветляйте и обязательно обеззараживайте; с крыш с битумом/химией не берите.")
add(W, "wat-dew", "Роса как источник", "роса|конденсат|плёнка утро", "wat-snow forest-water", "cdc_water", "Роса даёт мало объёма; собирайте чистой тканью в тару и обеззараживайте; не заменяет запас.")
add(W, "wat-tablet", "Таблетки для воды", "таблетки|аква|иод|хлор таблетка", "wat-bleach water-boil", "cdc_water", "Следуйте дозе и времени на упаковке; осветлите воду заранее; не смешивайте с другими химикатами наугад.")
add(W, "wat-iodine", "Йод для воды", "йод|настойка йода вода", "wat-tablet wat-bleach", "cdc_water", "Используйте только если есть инструкция по дозе для питьевой воды; противопоказано многим (щитовидка, беременность) — предпочитайте кипячение.")
add(W, "wat-pool", "Вода из бассейна", "бассейн|хлорка бассейн", "wat-chemical-risk water", "cdc_water", "Бассейн часто с химией; не пейте без указаний служб; для смыва/туалета возможно отдельно от питьевой.")
add(W, "wat-toilet-tank", "Бачок унитаза", "бачок унитаза|техническая вода", "water-heating wat-chemical-risk", "cdc_water", "Бачок без таблеток-очистителей иногда рассматривают как технический запас; чаша — нет. Предпочитайте кипячёную/бутилированную.")
add(W, "wat-mark-dirty", "Маркировка сырой воды", "подписать тару|сырая питьевая", "wat-containers water", "ready_water", "Чётко подписывайте «сырая» и «питьевая»; разные кружки; не макайте грязное в питьевую.")
add(W, "wat-child-amount", "Вода для детей", "ребёнок вода|младенец питьё", "wat-amount wat-breastfeed", "ready_water", "Детям нужен приоритет чистой воды; грудное вскармливание продолжайте; смеси — только на безопасной воде по инструкции.")

# ---- Первая помощь ----
FA = "Первая помощь"
add(FA, "fa-cut-deep", "Глубокий порез", "глубокий порез|резал ножом сильно", "fa-bleed-press fa-wound-clean", "redcross_bleed", "Давление на рану, возвышенное положение если можно, срочно помощь при фонтане крови, зиянии, онемении.")
add(FA, "fa-puncture", "Колотая рана", "гвоздь|колотая|прокол", "fa-wound-clean fa-tetanus", "redcross_fa", "Промойте, не зондируйте глубину, прикройте, оцените столбняк и инфекцию у врача.")
add(FA, "fa-scrapes", "Сильные ссадины", "ссадина|содрал колено", "fa-wound-clean hygiene-hands", "redcross_fa", "Промойте чистой водой, удалите грязь, накройте неплотно; следите за инфекцией.")
add(FA, "fa-fishhook", "Крючок в коже", "рыболовный крючок|застрял крючок", "fa-wound-clean fa-tetanus", "redcross_fa", "Не рвите варварски; если не обучены — медпомощь; после извлечения промойте и прикройте.")
add(FA, "fa-tick-remove", "Снятие клеща", "вытянуть клеща|пинцет клещ", "forest-tick-bite fa-infection", "cdc_ticks", "Пинцетом у захвата кожи, тяните ровно вверх, промойте; не маслом/огнём; сохраните клеща по возможности.")
add(FA, "fa-jelly", "Ожог медузы", "медуза|ожог море", "fa-burn-cool fa-allergy", "redcross_fa", "Смойте морской водой (не пресной сразу), удалите щупальца осторожно; при затруднении дыхания — 112.")
add(FA, "fa-sunburn", "Солнечный ожог", "сгорел на солнце|солнечный ожог", "fa-burn-cool fa-heat-illness", "nws_heat", "Прохлада, не мажьте маслом, пейте воду; при пузырях на большой площади — врач.")
add(FA, "fa-heat-cramp", "Тепловые судороги", "сводит мышцы жара|судорога от жары", "fa-heat-illness", "nws_heat", "Тень, отдых, питьё с электролитами если можно; при спутанности — как тепловой удар.")
add(FA, "fa-faint", "Обморок", "упал в обморок|потерял сознание коротко", "fa-unconscious fa-call-112", "redcross_fa", "Уложите, ноги приподнимите если нет травмы, проверьте дыхание; при отсутствии реакции — 112.")
add(FA, "fa-nose-break", "Подозрение на перелом носа", "сломан нос|удар в нос", "fa-nosebleed fa-head-injury", "redcross_fa", "Холод через ткань, не вправляйте; при сильном кровотечении/травме головы — помощь.")
add(FA, "fa-tooth", "Выбит зуб", "выбил зуб|зуб выпал от удара", "fa-bleed-press", "redcross_fa", "Найдите зуб, не трите корень, молоко/слюна в контейнере, срочно к стоматологу.")
add(FA, "fa-sprain-ankle", "Растяжение лодыжки в походе", "лодыжка подвернул|растянул ногу тропа", "fa-sprain forest-kit", "nps_hike", "Покой, холод через ткань, не нагружайте; эвакуация если не наступает.")
add(FA, "fa-blister-pop", "Когда вскрывать мозоль", "вскрыть мозоль|волдырь лопнул", "fa-blister fa-infection", "nps_hike", "По возможности не вскрывайте; если лопнул — чистота, пластырь, следите за гноем.")
add(FA, "fa-eye-scratch", "Царапина роговицы", "соринка глаз|поцарапал глаз", "fa-eye-trauma", "redcross_fa", "Не трите; промойте; при боли/светобоязни — офтальмолог.")
add(FA, "fa-inhalation", "Вдыхание дыма", "надышался дымом|кашель после пожара", "fire-smoke-inhal fa-call-112", "ready_fire", "Свежий воздух, покой; при одышке/спутанности — 112.")

# ---- Пожар ----
FI = "Пожар"
add(FI, "fire-grease", "Горящее масло на плите", "масло загорелось|сковорода огонь", "fire-kitchen fire-extinguisher", "ready_fire", "Не лей водой; накройте крышкой, выключите нагрев; огнетушитель класса для жира если обучены.")
add(FI, "fire-outlet", "Искра из розетки", "розетка дымит|провод греется", "fire-after power-line", "ready_fire", "Обезточьте автомат если безопасно, не тушите водой под напряжением, вызовите службы.")
add(FI, "fire-clothes-dry", "Сушка у обогревателя", "бельё на обогревателе|пожар сушка", "fire-heater fire-candles", "ready_fire", "Не сушите на открытых ТЭНах; соблюдайте дистанцию; не оставляйте без присмотра.")
add(FI, "fire-evac-kids", "Эвакуация детей при пожаре", "дети пожар|вывести ребёнка дым", "fire-escape-plan fire-crawl", "ready_fire", "Заранее учите два выхода; ползком под дымом; точка сбора снаружи; не прятаться в шкафу.")
add(FI, "fire-pets", "Животные при пожаре", "питомец пожар|кот дым", "fire-escape-plan prep-pets", "ready_fire", "Не возвращайтесь сами; сообщите пожарным о животных внутри.")
add(FI, "fire-co-alarm-fire", "Датчик дыма сработал ночью", "датчик дыма ночь|сигнализация дым", "fire-smoke-alarm fire-door-check", "ready_fire", "Вставайте, проверяйте двери, эвакуируйтесь по плану, снаружи звоните 112.")
add(FI, "fire-balcony-jump", "Прыгать с балкона", "прыгать балкон|высота пожар", "fire-balcony fire-crawl", "ready_fire", "Не прыгайте без крайней нужды; сигнал пожарным, уплотните дверь, дышите у пола.")
add(FI, "fire-ext-class", "Классы огнетушителей", "огнетушитель класс|A B C", "fire-extinguisher", "ready_fire", "Подбирайте тип под риск (твердое/жидкость/газ/электро); читайте инструкцию до ЧС.")

# ---- Холод ----
C = "Холод"
add(C, "cold-car-stuck-short", "Короткое ожидание в машине", "машина зима час|обочина метель", "cold-vehicle cold-signals", "ready_winter", "Двигатель короткими сеансами, чистый выхлоп, сигнал, не уходите в метель.")
add(C, "cold-sweat", "Пот на морозе", "вспотел мороз|слой снять", "cold-layers cold-wet", "nws_cold", "Снизьте темп, снимите слой до сильного пота; мокрый слой смените.")
add(C, "cold-tea", "Горячее питьё зимой", "чай мороз|термос", "cold-hydrate-cold cold-food-heat", "nws_cold", "Тёплое питьё в термосе; не алкоголь; пейте до жажды.")
add(C, "cold-gloves-wet", "Мокрые рукавицы", "промокли рукавицы|сменить перчатки", "cold-extremities cold-wet", "nws_cold", "Смените на сухие; запасные в герметичном пакете; грейте у тела.")
add(C, "cold-face-mask", "Защита лица на ветру", "балаклава|лицо обветрило", "cold-wind cold-extremities", "ready_winter", "Закройте нос/щёки тканью, оставляя дыхание свободным; следите за обморожением.")
add(C, "cold-kids-walk", "Прогулка детей на морозе", "ребёнок мороз гулять", "cold-kids cold-forecast", "ready_winter", "Коротко, много слоёв, щёки/руки проверяйте; при сильном ветре — домой.")
add(C, "cold-battery-phone", "Телефон сел на морозе", "телефон замёрз|батарея холод", "cold-battery com-battery-phone", "ready_winter", "Держите у тела, powerbank тёплым; авиарежим между проверками.")
add(C, "cold-ice-rescue", "Провалился под лёд рядом", "провалился лёд|спасти с льда", "cold-ice fa-hypothermia", "nws_cold", "Не бегите следом; ложитесь, подайте шест/верёвку; после — согревание и 112.")

# ---- Связь / радио ----
CM = "Связь"
add(CM, "com-ice", "Карточка ICE в телефоне", "ICE контакт|на случай ЧС телефон", "com-paper city-contacts", "ready_plan", "Запишите ICE в контактах и на бумаге; разблокированный экран с медсведениями по возможности.")
add(CM, "com-whistle-city", "Свисток в городе", "свисток завал|сигнал в подъезде", "tool-whistle city-trapped", "ready_plan", "Три коротких сигнала, пауза; экономьте голос.")
add(CM, "com-power-share", "Делёж зарядки", "один пауэрбанк на семью", "en-powerbank com-battery-phone", "ready_comms", "Очередь: связь → свет → прочее; короткие сеансы зарядки.")
add(CM, "com-offline-maps", "Офлайн-карты заранее", "скачать карты|офлайн навигация", "nav-offline nv-gps-backup", "ready_comms", "Скачайте карты района до ЧС; компас как резерв.")
add(CM, "com-family-code", "Семейный код сообщений", "код смс|короткие сигналы семье", "com-sms com-meeting", "ready_plan", "Договоритесь о коротких кодах («дома ок», «едем к точке B»).")

RD = "Радиосвязь"
add(RD, "rad-channel-plan", "Заранее выбранный канал", "канал рации|частота группа", "rad-vhf rad-discipline", "fema_radio", "Запишите канал/CTCSS на бумаге у всех; проверка до выхода.")
add(RD, "rad-weather-alert", "Приёмник оповещений", "радио предупреждение|NOAA аналог", "rad-broadcast com-radio-wx", "fema_radio", "Держите приёмник с батареями; слушайте официальные частоты.")
add(RD, "rad-relay", "Ретрансляция коротких сообщений", "передать дальше|релей рация", "rad-sos rad-discipline", "fema_radio", "Коротко: кто/где/что нужно; не занимайте эфир болтовнёй.")
add(RD, "rad-phone-bridge", "Рация и телефон вместе", "рация плюс смартфон", "rad-vhf com-battery-phone", "ready_comms", "Рация для группы рядом, телефон для 112 когда ловит; не путайте приоритеты.")
add(RD, "rad-license-note", "Ограничения любительской связи", "лицензия рация|запрет эфир", "rad-privacy rad-discipline", "fema_radio", "Соблюдайте местные правила; бедствие — приоритет спасения жизни.")

# ---- Эвакуация / подготовка ----
EV = "Эвакуация"
add(EV, "ev-docs-scan", "Скан документов в облаке и офлайн", "сканы паспорт|флешка документы", "prep-docs ev-grab", "ready_evac", "Сканы на зашифрованной флешке/офлайн; бумажные копии в герметичном файле.")
add(EV, "ev-night", "Эвакуация ночью", "ночь эвакуация|темно выезд", "ev-routes tool-light", "ready_evac", "Фонари, обувь у двери, маршруты заранее; не паникуйте на дороге.")
add(EV, "ev-traffic-alt", "Объезд пробок при эвакуации", "пробка эвакуация|второй маршрут", "ev-traffic ev-routes", "ready_evac", "Два маршрута на бумаге; слушайте указания служб, не ломайте поток навстречу.")
add(EV, "ev-shelter-rules", "Правила ПВР", "пункт размещения|убежище временно", "ev-shelter-go", "ready_evac", "Документы, лекарства, спокойствие; следуйте администрации пункта.")
add(EV, "ev-return-check", "Осмотр жилья после ЧС", "вернуться домой после|осмотр квартиры", "ev-reentry city-damage", "ready_evac", "Газ/проводка/трещины; не включайте сразу всё; фото для служб.")

PR = "Подготовка"
add(PR, "prep-water-rotate", "Ротация запаса воды", "менять воду запас|срок бутылок", "wat-store prep-review", "ready_water", "Раз в срок обновляйте бутылки; отмечайте дату на таре.")
add(PR, "prep-light-redund", "Три источника света", "три фонаря|запас света", "en-flashlight tool-light", "ready_kit", "Основной, запасной, световой стик/динамик; батарейки отдельно.")
add(PR, "prep-med-list", "Список лекарств и доз", "список лекарств|рецепты копия", "prep-meds fa-kit-contents", "ready_kit", "Названия, дозы, аллергии на бумаге в аптечке и у родственников.")
add(PR, "prep-cash-small", "Мелкие купюры", "мелочь наличные|банкомат не работает", "prep-cash urb-atm", "ready_plan", "Небольшая сумма мелкими купюрами в герметичном месте.")
add(PR, "prep-meetup-two", "Две точки встречи", "точка встречи семья|школа дом", "com-meeting city-plan", "ready_plan", "У дома и вне района; все знают адреса.")
add(PR, "prep-drill", "Учебная эвакуация семьи", "тренировка эвакуация|учебная тревога", "fire-escape-plan prep-skills", "ready_plan", "Раз в сезон пройдите оба выхода за время; обсудите ошибки.")
add(PR, "prep-go-bag-weight", "Вес тревожного рюкзака", "рюкзак не тяжёлый|тревожный вес", "prep-go-bag pack_weight", "ready_kit", "Только необходимое; вода+документы+медикаменты+связь+слой одежды.")
add(PR, "prep-neighbor-key", "Ключ у доверенного соседа", "ключ сосед|маломобильный", "prep-neighbors ev-disabled", "ready_plan", "Договорённость о проверке пожилых соседей при ЧС.")

# ---- Гигиена / продукты / энергия ----
HY = "Гигиена"
add(HY, "hyg-latrine", "Полевой туалет", "туалет яма|полевая уборная", "hyg-sanitation hyg-waste", "who_hygiene", "Вниз по склону от лагеря и воды; засыпайте; мойка рук после.")
add(HY, "hyg-period-supply", "Запас средств гигиены", "прокладки запас|менструация ЧС", "hyg-menstrual prep-go-bag", "ready_kit", "Запас в тревожном наборе; пакеты для отходов.")
add(HY, "hyg-disinfect-surface", "Дезинфекция поверхностей после потопа", "дезинфекция стол|после потопа мыть", "hyg-mold hygiene-flood", "cdc_disaster", "Мойте с мылом безопасной водой, затем средство по инструкции служб; просушите.")
add(HY, "hyg-hand-no-water", "Руки без воды", "антисептик|спирт руки", "hyg-hands hygiene-hands", "who_hygiene", "≥60% спирт; при видимой грязи сначала вода/салфетки.")
add(HY, "hyg-trash-seal", "Герметизация мусора", "мусор мешки|запах отходы", "hyg-waste", "who_hygiene", "Двойные мешки, вдали от еды и воды, вывоз при возможности.")

FD = "Продукты"
add(FD, "fd-can-heat", "Подогрев консервов безопасно", "нагреть банку|консервы огонь", "fd-cook-safe co-stove", "foodsafety", "Переложите в посуду; не нагревайте закрытую банку в костре; плита только с вентиляцией.")
add(FD, "fd-dry-goods", "Сухие продукты влага", "крупа отсырела|рис влажный", "fd-stock fd-rotate", "ready_kit", "Герметичные контейнеры; выбрасывайте с плесенью/вредителями.")
add(FD, "fd-baby-formula", "Смесь при отключении воды", "смесь младенец|кипячёная для смеси", "fd-baby wat-tap-boil", "ready_water", "Только безопасная вода по инструкции смеси; приоритет чистой воды ребёнку.")
add(FD, "fd-insulin-cold", "Холод для лекарств", "инсулин холодильник|лекарства холод", "prep-meds en-fridge", "cdc_outage", "Заранее план охлаждения; не замораживайте если нельзя; спросите врача о допусках.")
add(FD, "fd-smell-test-no", "Не нюхать и не пробовать", "попробовать испорченное|нюхать банку", "fd-can food-cans", "foodsafety", "При сомнении выбрасывайте; вкус/запах не гарантия безопасности.")

EN = "Энергия"
add(EN, "en-candle-safe", "Свеча только под присмотром", "свеча пожар|оставить свечу", "fire-candles en-flashlight", "ready_fire", "Предпочитайте фонари; свеча на негорючем, далеко от штор, никогда без присмотра.")
add(EN, "en-usb-priority", "Приоритет USB-нагрузки", "что заряджать первым", "en-charge-queue en-priority-loads", "ready_power", "Связь и свет → медтехника → прочее.")
add(EN, "en-extension-safe", "Удлинители и нагрузка", "удлинитель перегруз|тройник нагрев", "en-surge fire-outlet", "ready_power", "Не перегружайте; смотрите нагрев вилок; отключайте при уходе.")
add(EN, "en-car-charge", "Зарядка от прикуривателя", "прикуриватель заряд|авто USB", "en-ev-car cold-vehicle", "ready_power", "Двигатель периодически; вентиляция; не тратьте весь АКБ авто.")
add(EN, "en-solar-cloud", "Солнечная панель в облачность", "облачно солнечная|мало ватт", "en-solar-use", "ready_power", "Ожидайте меньше энергии; копите в пауэрбанк в пик света.")

# ---- Стихия / лес / город / навигация / инструменты ----
WX = "Стихия"
add(WX, "wx-window-tape", "Окна при урагане", "скотч окна|ураган стекло", "wx-wind urb-glass", "ready_thunder", "Уйдите во внутреннюю комнату; скотч не делает стекло безопасным — держитесь дальше окон.")
add(WX, "wx-basement-flood", "Подвал и ливень", "подвал топит|ливень вода", "wx-basement wx-flood-move", "nws_flood", "Не спускайтесь в быстро прибывающую воду; отключите электричество если указано и безопасно.")
add(WX, "wx-tree-wind", "Падающие деревья", "дерево ветер|ветка упала", "wx-wind forest-wildfire", "ready_thunder", "Держитесь дальше одиноких высоких деревьев и линий; после бури не трогайте оборванные провода.")
add(WX, "wx-heat-night", "Жара ночью без кондиционера", "душно ночь|жара квартира", "wx-heat-plan city-blackout", "ready_heat", "Проветривание ночью, шторы днём, охлаждение тела, соседи/пункты прохлады.")
add(WX, "wx-lightning-radio", "Радио в грозу", "радио гроза|антенна молния", "lightning-shelter rad-broadcast", "nws_thunder", "В капитальном здании; отключите внешние антенны; слушайте на батарейках.")

LS = "Лес"
add(LS, "forest-bear", "Встреча с медведем", "медведь тропа|встреча зверь", "for-wildlife forest-storage", "nps_hike", "Не бегите, говоритие спокойно, отступайте; еду храните правильно; следуйте местным правилам.")
add(LS, "forest-snake", "Змея на тропе", "змея укус|обойти змею", "fa-bite-animal for-wildlife", "nps_hike", "Обойдите; при укусе покой, 112, не отсасывайте яд.")
add(LS, "forest-storm-ridge", "Гроза на хребте", "гроза хребет|молния гора", "lightning-outside wx-thunder", "nws_thunder", "Спуститесь с гребня, избегайте одиноких деревьев, ждите 30 мин после грома.")
add(LS, "forest-ford", "Брод осторожно", "брод река|перейти ручей", "forest-river for-water-cross-alt", "nps_hike", "Ищите широкое мелкое; расстёгнутый рюкзак; шест; при сомнении — обход.")
add(LS, "forest-smoke-signal", "Дымовой сигнал", "дым сигнал|костёр три", "forest-rescue forest-fire", "mchs_forest", "Только если безопасно и разрешено; три сигнала; контроль искр.")
add(LS, "forest-camp-water", "Лагерь относительно воды", "лагерь у реки|где ставить палатку", "forest-shelter hyg-latrine", "nps_hike", "Выше возможного паводка; туалет ниже и в стороне от забора воды.")
add(LS, "forest-nav-dark", "Выход к линейному ориентиру", "выйти к реке|лэп тропа", "nav-landmarks nav-lost", "rei_nav", "Держите азимут к линейному ориентиру; не срезайте наугад в темноте.")

CT = "Город"
add(CT, "city-elevator-fire", "Лифт и пожарная тревога", "лифт тревога|не лифт дым", "fire-elevator city-fire", "ready_fire", "Только лестница; лифт может остановиться в дыму.")
add(CT, "city-smoke-stair", "Лестничная клетка в дыму", "лестница дым|дверь в подъезд", "fire-crawl city-trapped", "ready_fire", "Проверьте дверь рукой; если горячая/дым — другой путь или комната с сигналом.")
add(CT, "city-water-bucket", "Запас воды в ванне", "ванна запас|набрать ванну", "wat-store city-blackout", "ready_water", "Наберите заранее по указанию служб; используйте для смыва/гигиены отдельно от питьевой.")
add(CT, "city-neighbor-check", "Проверка соседей после удара", "стучать соседям|проверка квартиры", "prep-neighbors city-damage", "ready_plan", "Если безопасно — проверьте маломобильных; не лезьте в завалы без служб.")
add(CT, "city-atm-cash", "Наличные до пика ЧС", "снять деньги заранее", "prep-cash urb-atm", "ready_plan", "Небольшой запас до очередей; не носите всю сумму с собой.")
add(CT, "city-mask-ash", "Маска от пыли/золы", "маска пыль|зола воздух", "urb-mask-dust fire-smoke-inhal", "cdc_disaster", "Плотно прилегающая маска; ограничьте выход; детям — особая осторожность.")

NV = "Навигация"
add(NV, "nav-sun", "Солнце как грубый ориентир", "солнце сторона света|юг днём", "nav-compass nv-baseline", "rei_nav", "Грубо; ошибка велика — только дополнение к карте/компасу.")
add(NV, "nav-stars", "Полярная звезда", "полярная звезда|ночь ориентир", "nv-night-nav nav-compass", "rei_nav", "Найдите ковш Большой Медведицы; не заменяет компас в облачность.")
add(NV, "nav-pacing-cal", "Калибровка пары шагов", "калибровка шагов|100 метров шаги", "nv-pace-count nav-scale", "rei_nav", "Отмерьте 100 м, посчитайте пары шагов своим темпом.")
add(NV, "nav-aim-handrail", "Выход к дороге уводом", "увод азимут|handrail дорога", "nv-aiming-off nv-handrail", "rei_nav", "Целитесь с уводом к линейному ориентиру, затем вдоль него к точке.")
add(NV, "nav-gps-battery", "GPS и батарея", "gps жрёт батарею|навигатор экономия", "nv-gps-backup com-battery-phone", "ready_comms", "Точки и трек короткими сеансами; бумага/компас основной план.")

TL = "Инструменты"
add(TL, "tool-knife-cut", "Резать от себя", "нож безопасность|резать правильно", "tool-knife fa-cut-deep", "nps_hike", "Фиксируйте заготовку, режьте от тела, чехол сразу.")
add(TL, "tool-fire-leave", "Потушить костёр полностью", "залить костёр|угли холодные", "forest-fire tool-firesteel", "nps_fire", "Вода+перемешать+проверить рукой осторожно; угли не оставляйте.")
add(TL, "tool-tape-blister", "Скотч на мозоль временно", "скотч мозоль|tape стопа", "fa-blister tool-tape", "nps_hike", "Чистое место, без перетяжки; смените на пластырь при возможности.")
add(TL, "tool-cord-shelter", "Растяжки укрытия", "паракорд растяжка|тент верёвка", "tool-cord forest-shelter", "nps_hike", "Надёжные узлы, не травмируйте деревья без нужды, контрастный шнур.")
add(TL, "tool-saw-green", "Пила по сырой древесине", "пила сучья|складная пила", "tool-saw forest-fire", "nps_hike", "Только где разрешено; защитные очки/перчатки; не рубите живое без нужды.")

# more FA / water / prep fillers to boost count meaningfully
for i, (cid, title, tags, rel, seed) in enumerate(
    [
        ("fa-pressure-wound", "Давление при венозном кровотечении", "венозное|тёмная кровь", "fa-bleed-press", "Постоянное давление тканью, возвышение, помощь при слабости."),
        ("fa-capillary", "Капиллярное кровотечение", "ссадина кровит|капилляры", "fa-wound-clean", "Промойте, чистая повязка, обычно останавливается само."),
        ("fa-ice-pack", "Холод через ткань", "лёд через ткань|холод ушиб", "fa-sprain", "Не кладите лёд на кожу напрямую; короткие сеансы."),
        ("fa-recovery", "Устойчивое боковое положение", "на бок без сознания|recovery", "fa-unconscious", "Только если дышит и нет травмы позвоночника по оценке; по указанию диспетчера."),
        ("wat-clear-jar", "Отстаивание в банке", "отстоять муть|банка осадок", "wat-cloudy", "Ждите осадок, сливайте верх, затем кипятите."),
        ("wat-lid-seal", "Герметичная крышка запаса", "крышка герметичная|не пыль", "wat-containers", "Плотно закрывайте; протирайте горлышко чистой тканью."),
        ("prep-radio-batteries", "Батарейки отдельно от прибора", "батарейки вынуть|коррозия", "prep-review en-flashlight", "Вынимайте при хранении; проверяйте срок."),
        ("prep-shoes-door", "Обувь у двери", "кроссовки у выхода|эвакуация обувь", "ev-grab fire-escape-plan", "Пара обуви и фонарь у выхода постоянно."),
        ("com-note-door", "Записка на двери при уходе", "записка куда ушли", "com-meeting city-evac", "Куда и когда ушли — для семьи/спасателей, без лишних секретов."),
        ("cold-layer-zip", "Регулировка молнией", "молния вентиляция|слой открыть", "cold-layers cold-sweat", "Вентилируйте до пота; закройте на остановках."),
    ]
):
    cat = FA if cid.startswith("fa") else W if cid.startswith("wat") else PR if cid.startswith("prep") else CM if cid.startswith("com") else C
    src = "redcross_fa" if cid.startswith("fa") else "cdc_water" if cid.startswith("wat") else "ready_kit" if cid.startswith("prep") else "ready_plan" if cid.startswith("com") else "nws_cold"
    add(cat, cid, title, tags, rel, src, seed)


def main():
    cards = json.loads((ROOT / "cards.json").read_text(encoding="utf-8"))
    existing = {c["id"] for c in cards}
    added = 0
    for n in NEW:
        if n["id"] in existing:
            continue
        if not re.fullmatch(r"[a-z0-9_-]{1,48}", n["id"]):
            raise SystemExit(f"bad id {n['id']}")
        cards.append(n)
        existing.add(n["id"])
        added += 1
    # Fix related to existing only, then detailize all (idempotent structure)
    ids = {c["id"] for c in cards}
    out = []
    for c in cards:
        c = dict(c)
        c["related"] = [r for r in c.get("related", []) if r in ids and r != c["id"]][:8]
        # Only re-detailize short seeds / non-structured
        if not str(c.get("answer", "")).startswith("Цель:"):
            c["answer"] = detailize(c)
        c["tags"] = enrich_tags(c, c["answer"])
        out.append(c)
    ids = {c["id"] for c in out}
    for c in out:
        c["related"] = [r for r in c["related"] if r in ids][:8]
    (ROOT / "cards.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"added={added} total={len(out)}")


if __name__ == "__main__":
    main()
