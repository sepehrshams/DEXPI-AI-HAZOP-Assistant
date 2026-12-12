"""
Process & Safety Symbol Knowledge Base derived from South Pars Phases 9 & 10
(Project 6340S) Legend Sheets 0001-0013D + ISA-5.1 + ISO-10628.
"""

from __future__ import annotations

from typing import Any

# Equipment 1st-letter codes (Legend 6340S-999-0030-0001)
EQUIPMENT_CODES: dict[str, dict[str, str]] = {
    "A": {"en": "Air Cooler", "fa": "ایرکولر (خنک‌کن هوایی)", "dexpi_class": "AirCooler", "role": "خنک‌سازی/چگالش جریان فرایندی با هوای محیط"},
    "B": {"en": "Boiler", "fa": "بویلر بخار", "dexpi_class": "FiredHeater", "role": "تولید بخار فرایندی"},
    "C": {"en": "Column / Tower", "fa": "برج فرایندی (جذب/احیا/تقطیر)", "dexpi_class": "Column", "role": "انتقال جرم، جداسازی فازی یا جذب گازهای اسیدی"},
    "D": {"en": "Drum / Separator", "fa": "درام / سپراتور (KO / Flash / Reflux)", "dexpi_class": "Drum", "role": "جداسازی فاز گاز، مایع هیدروکربنی و آب"},
    "E": {"en": "Heat Exchanger / Reboiler / Cold Box", "fa": "مبدل حرارتی / ری‌بویلر / چیلر / کلدباکس", "dexpi_class": "HeatExchanger", "role": "انتقال حرارت، گرمایش، سرمایش یا تبخیر"},
    "F": {"en": "Filter / Coalescer", "fa": "فیلتر / کوالسر", "dexpi_class": "Filter", "role": "حذف ذرات جامد و قطرات ریز مایع از گاز یا حلال"},
    "G": {"en": "Electric Generator", "fa": "ژنراتور برق", "dexpi_class": "Equipment", "role": "تولید توان الکتریکی"},
    "H": {"en": "Fired Furnace / Heater", "fa": "کوره احتراقی / هیتر گازی", "dexpi_class": "FiredHeater", "role": "گرمایش مستقیم سیال تا دمای بالا (مثلاً ۲۸۰°C احیا)"},
    "J": {"en": "Ejector", "fa": "اجکتور", "dexpi_class": "Equipment", "role": "ایجاد مکش یا اختلاط سیال"},
    "K": {"en": "Compressor / Blower", "fa": "کمپرسور / بلوئر", "dexpi_class": "Compressor", "role": "افزایش فشار گاز فرایندی یا صادراتی"},
    "L": {"en": "Scraper Launcher/Receiver", "fa": "توپک‌ران / گیرنده توپک", "dexpi_class": "Equipment", "role": "تمیزکاری و بازرسی خطوط لوله"},
    "M": {"en": "Mixer / Agitator", "fa": "میکسر / همزن", "dexpi_class": "Equipment", "role": "اختلاط مواد شیمیایی یا سیالات"},
    "P": {"en": "Pump", "fa": "پمپ فرایندی", "dexpi_class": "Pump", "role": "انتقال و افزایش فشار مایعات (آمین، MEG، NGL، آب)"},
    "R": {"en": "Reactor / Molecular Sieve / Mercury Guard", "fa": "راکتور / بستر جاذب (غربال مولکولی / جیوه‌گیر)", "dexpi_class": "Reactor", "role": "واکنش یا جذب سطحی رطوبت (H2O) و جیوه (Hg)"},
    "T": {"en": "Storage Tank", "fa": "مخزن ذخیره", "dexpi_class": "StorageTank", "role": "ذخیره‌سازی اتمسفریک/کم‌فشار حلال یا محصول تحت نیتروژن"},
    "U": {"en": "Package Unit", "fa": "پکیج فرایندی", "dexpi_class": "PackageUnit", "role": "پکیج یکپارچه (احیا MEG، تزریق شیمیایی، فیلتراسیون)"},
    "V": {"en": "Vessel / Drum / Separator", "fa": "ظرف فرایندی / سپراتور (Vessel / Drum)", "dexpi_class": "Drum", "role": "جداسازی فاز گاز/مایع یا ذخیره موقت"},
    "X": {"en": "Turbo-Expander / Special Equipment", "fa": "توربواکسپندر / تجهیز ویژه", "dexpi_class": "Expander", "role": "انبساط آیزنتروپیک و تولید سرمای کرایوژنیک"},
}

# Safety Valves, Shutdown Valves & Control Valves (Legend 0003, 0004, 0005, 0010, 0011)
SAFETY_VALVE_SYMBOLS: dict[str, dict[str, str]] = {
    "ESDV": {
        "category": "Safety Shutdown Valve",
        "en": "Emergency Shutdown Valve",
        "fa": "شیر قطع اضطراری (ESDV)",
        "safety_role": "ایزولاسیون سریع کل واحد در مرز (Battery Limit / خارج از Fire Zone) هنگام حریق یا ESD1/USS؛ معمولاً FC و TSO.",
        "dexpi_class": "ControlValve",
    },
    "SDV": {
        "category": "Safety Shutdown Valve",
        "en": "Shutdown Valve",
        "fa": "شیر قطع حفاظتی (SDV)",
        "safety_role": "قطع خودکار جریان بخش/تجهیز در سطح SD2 یا SD3 (مثلاً جلوگیری از Gas Blowby در LALL یا سرریز در LAHH).",
        "dexpi_class": "ControlValve",
    },
    "BDV": {
        "category": "Safety Depressurization",
        "en": "Blowdown / Emergency Depressurization Valve",
        "fa": "شیر تخلیه فشار اضطراری به فلر (BDV)",
        "safety_role": "تخلیه سریع فشار تجهیزات به شبکه فلر در حالت EDP1 (معمولاً Fail Open + RO اوریفیس محدودکننده).",
        "dexpi_class": "ControlValve",
    },
    "PSV": {
        "category": "Pressure Relief",
        "en": "Pressure Safety Valve",
        "fa": "شیر اطمینان فشار (PSV)",
        "safety_role": "آخرین خط دفاع مکانیکی در برابر Overpressure (Blocked Outlet / Fire Case) با شیرهای ایزوله CSO.",
        "dexpi_class": "SafetyValve",
    },
    "PRV": {
        "category": "Pressure/Vacuum Relief",
        "en": "Pressure / Vacuum Relief Valve",
        "fa": "شیر تنفسی فشار/خلأ (PRV)",
        "safety_role": "محافظت از مخازن سقف‌ثابت در برابر افزایش فشار یا مچاله‌شدن ناشی از خلأ (مثلاً -5/+25 mbar).",
        "dexpi_class": "SafetyValve",
    },
    "TSV": {
        "category": "Thermal Relief",
        "en": "Thermal Expansion Relief Valve",
        "fa": "شیر اطمینان انبساط حرارتی (TSV)",
        "safety_role": "جلوگیری از افزایش فشار مایع محبوس‌شده در لوله‌ها و مبدل‌ها بر اثر گرمایش محیط یا خورشید.",
        "dexpi_class": "SafetyValve",
    },
    "PSE": {
        "category": "Pressure Relief",
        "en": "Rupture Disc",
        "fa": "دیسک پاره‌شونده (Rupture Disc)",
        "safety_role": "حفاظت سریع یا ایزوله کردن PSV در سرویس‌های بسیار خورنده/پلیمری.",
        "dexpi_class": "SafetyValve",
    },
    "KV": {
        "category": "Sequential Valve",
        "en": "Sequential Operated Valve (Orbit Valve)",
        "fa": "شیر ترتیبی خودکار (KV / Orbit Valve)",
        "safety_role": "تعویض خودکار و بدون نشتی مسیر جذب/احیا در بسترهای غربال مولکولی واحد ۱۰۴.",
        "dexpi_class": "ControlValve",
    },
    "MOV": {
        "category": "Motor Operated Valve",
        "en": "Motor Operated Valve",
        "fa": "شیر موتوردار برقی (MOV)",
        "safety_role": "باز و بسته کردن از راه دور خطوط سایز بزرگ (≥24 اینچ یا مکش کمپرسور).",
        "dexpi_class": "ControlValve",
    },
    "XV": {
        "category": "Process On/Off Valve",
        "en": "Process On/Off Valve",
        "fa": "شیر قطع‌ووصلی فرایندی (XV)",
        "safety_role": "کنترل باز/بسته فرایندی از راه دور از طریق PCS.",
        "dexpi_class": "ControlValve",
    },
    "LV": {"category": "Control Valve", "en": "Level Control Valve", "fa": "شیر کنترل سطح (LV)", "safety_role": "کنترل سطح مایع درام/برج برای حفظ Liquid Seal و جلوگیری از سرریز یا Gas Blowby.", "dexpi_class": "ControlValve"},
    "PV": {"category": "Control Valve", "en": "Pressure Control Valve", "fa": "شیر کنترل فشار / JT Bypass (PV)", "safety_role": "تنظیم فشار فرایند یا انبساط ژول-تامسون هنگام تریپ توربواکسپندر.", "dexpi_class": "ControlValve"},
    "FV": {"category": "Control Valve", "en": "Flow Control Valve", "fa": "شیر کنترل دبی (FV)", "safety_role": "تنظیم دبی خوراک، حلال، ریفلاکس یا بخار.", "dexpi_class": "ControlValve"},
    "TV": {"category": "Control Valve", "en": "Temperature Control Valve", "fa": "شیر کنترل دما (TV)", "safety_role": "تنظیم دمای مبدل، ری‌بویلر یا چیلر.", "dexpi_class": "ControlValve"},
    "PCV": {"category": "Self-Acting Regulator", "en": "Self-Acting Pressure Regulator", "fa": "رگولاتور فشار خودکار (PCV)", "safety_role": "تنظیم فشار گاز پوششی نیتروژن (Blanketing) یا گاز سوخت.", "dexpi_class": "ControlValve"},
    "RO": {"category": "Safety Orifice", "en": "Restriction Orifice", "fa": "اوریفیس محدودکننده جریان (RO)", "safety_role": "محدود کردن دبی تخلیه BDV به فلر جهت جلوگیری از شوک فشار و سرمای شدید (Auto-refrigeration).", "dexpi_class": "Valve"},
}

# SIS / Interlock & Safety Symbols (Legend 0004 & 0010)
INTERLOCK_SYMBOLS: dict[str, dict[str, str]] = {
    "USS": {"fa": "سیستم ایمنی نهایی کل پالایشگاه (USS)", "en": "Ultimate Safety System", "safety_role": "بالاترین سطح توقف اضطراری کل مجتمع؛ فرمان قطع ESDVها و تخلیه فشار."},
    "ESD1": {"fa": "توقف اضطراری سطح ۱ (ESD1)", "en": "Emergency Shutdown Level 1", "safety_role": "ایزولاسیون کامل واحد در شرایط حریق یا نشت شدید با بستن ESDVها."},
    "SD2": {"fa": "توقف حفاظتی سطح ۲ (SD2)", "en": "Shutdown Level 2 (Unit/Section)", "safety_role": "ایزولاسیون زیرواحد یا ردیف فرایندی از طریق SDVها."},
    "SD3": {"fa": "توقف حفاظتی سطح ۳ (SD3)", "en": "Shutdown Level 3 (Equipment)", "safety_role": "توقف تجهیز منفرد (پمپ، بستر، برج) روی آلارم‌های بحرانی LAHH/LALL/PAHH/TAHH."},
    "EDP1": {"fa": "تخلیه فشار اضطراری (EDP1)", "en": "Emergency Depressurization", "safety_role": "بازکردن خودکار شیرهای BDV به فلر جهت کاهش فشار ایمن هنگام آتش‌سوزی."},
    "HIPS": {"fa": "سیستم حفاظت فشار بالا (HIPS)", "en": "High Integrity Protection System", "safety_role": "ایزولاسیون سریع با SIL بالا برای جلوگیری از رسیدن فشار بیش‌ازحد به بخش کم‌فشار."},
    "UCP": {"fa": "پنل کنترل محلی پکیج (UCP)", "en": "Unit Control Panel", "safety_role": "کنترل اختصاصی و حفاظت سرعت، ارتعاش و Anti-Surge در کمپرسور/اکسپندر."},
    "2OO3": {"fa": "منطق رأی‌گیری ایمنی ۲ از ۳ (2oo3 Voting)", "en": "Two-out-of-Three Safety Voting", "safety_role": "جلوگیری همزمان از تریپ کاذب و از دست رفتن حفاظت در حلقه‌های حیاتی."},
    "CSO": {"fa": "قفل سربی باز (Car Seal Open)", "en": "Car Seal Open", "safety_role": "تضمین باز ماندن مسیر PSV و BDV در حین بهره‌برداری عادی."},
    "CSC": {"fa": "قفل سربی بسته (Car Seal Closed)", "en": "Car Seal Closed", "safety_role": "جلوگیری از بازشدن ناخواسته مسیرهای بای‌پس یا درین."},
    "TSO": {"fa": "آب‌بندی کامل (Tight Shut-Off)", "en": "Tight Shut-Off", "safety_role": "قطع بدون نشتی سیال در شیرهای ایمنی ESDV/SDV/BDV/KV."},
}

# ISA Instrumentation Bubbles (Legend 0004)
INSTRUMENT_SYMBOLS: dict[str, dict[str, str]] = {
    "PT": {"var": "Pressure", "fa": "ترانسمیتر فشار (PT)", "role": "اندازه‌گیری مداوم فشار و ارسال به PCS/SIS"},
    "PI": {"var": "Pressure", "fa": "نمایشگر فشار (PI)", "role": "نمایش فشار در اتاق کنترل یا پانل محلی"},
    "PIC": {"var": "Pressure", "fa": "کنترلر فشار (PIC)", "role": "کنترل خودکار فشار تجهیز/خط"},
    "PA": {"var": "Pressure", "fa": "آلارم فشار (PA/PAH/PAHH)", "role": "هشدار فشار بالا/پایین و فعال‌سازی تریپ"},
    "PAHH": {"var": "Pressure", "fa": "آلارم/تریپ فشار خیلی بالا (PAHH)", "role": "قطع اضطراری پیش از رسیدن به فشار تنظیم PSV"},
    "PG": {"var": "Pressure", "fa": "گیج فشار محلی (PG)", "role": "قرائت محلی فشار و تایید Zero-Energy در ایزولاسیون"},
    "PDT": {"var": "DifferentialPressure", "fa": "ترانسمیتر اختلاف فشار (PDT)", "role": "پایش گرفتگی فیلترها و فومینگ/Flooding در برج‌ها"},
    "PDI": {"var": "DifferentialPressure", "fa": "نمایشگر اختلاف فشار (PDI)", "role": "نمایش افت فشار روی فیلترها، مبدل‌ها و برج‌ها"},
    "PDG": {"var": "DifferentialPressure", "fa": "گیج اختلاف فشار محلی (PDG)", "role": "قرائت محلی افت فشار فیلتر/شیر"},
    "LT": {"var": "Level", "fa": "ترانسمیتر سطح (LT)", "role": "پایش سطح مایع ظروف و برج‌ها"},
    "LI": {"var": "Level", "fa": "نمایشگر سطح مایع (LI)", "role": "نمایش سطح مایع ظرف/برج در PCS یا کنار شیر بای‌پس"},
    "LIC": {"var": "Level", "fa": "کنترلر سطح (LIC)", "role": "کنترل سطح مایع برای جلوگیری از Carryover یا Blowby"},
    "LG": {"var": "Level", "fa": "سطح‌سنج شیشه‌ای محلی (LG)", "role": "رویت مستقیم سطح مایع در سایت"},
    "LAHH": {"var": "Level", "fa": "آلارم/تریپ سطح خیلی بالا (LAHH)", "role": "جلوگیری از سرریز مایع به کمپرسور/برج/کلدباکس"},
    "LALL": {"var": "Level", "fa": "آلارم/تریپ سطح خیلی پایین (LALL)", "role": "جلوگیری از عبور گاز پرفشار (Gas Blowby) یا خشک‌کارکردن پمپ"},
    "FT": {"var": "Flow", "fa": "ترانسمیتر دبی (FT)", "role": "اندازه‌گیری دبی جریان فرایندی"},
    "FI": {"var": "Flow", "fa": "نمایشگر دبی (FI)", "role": "نمایش لحظه‌ای دبی جریان در اتاق کنترل/سایت"},
    "FIC": {"var": "Flow", "fa": "کنترلر دبی (FIC)", "role": "تنظیم دبی خوراک، آمین، گلایکول یا بخار"},
    "TT": {"var": "Temperature", "fa": "ترانسمیتر دما (TT)", "role": "پایش دما (ممانعت از تخریب حلال، یخ‌زدگی یا شکست ترد)"},
    "TI": {"var": "Temperature", "fa": "نمایشگر دما (TI)", "role": "نمایش دمای سیال فرایندی"},
    "TG": {"var": "Temperature", "fa": "دماسنج محلی (TG)", "role": "قرائت محلی دما در محل تجهیز"},
    "LA": {"var": "Level", "fa": "آلارم سطح (LA/LAHH/LALL)", "role": "هشدار سطح بالا/پایین و فعال‌سازی تریپ"},
    "TIC": {"var": "Temperature", "fa": "کنترلر دما (TIC)", "role": "کنترل حرارت ری‌بویلر، کوره احیا یا چیلر"},
    "TAHH": {"var": "Temperature", "fa": "آلارم/تریپ دمای خیلی بالا (TAHH)", "role": "قطع حرارت برای جلوگیری از تخریب حلال یا پارگی تیوب کوره"},
    "TALL": {"var": "Temperature", "fa": "آلارم/تریپ دمای خیلی پایین (TALL)", "role": "جلوگیری از هیدرات، یخ‌زدگی یا شکست ترد فولاد کربنی"},
    "AI": {"var": "Analysis", "fa": "آنالایزر آنلاین (AI — H2O/H2S/Hg)", "role": "تشخیص نفوذ رطوبت، گاز ترش یا جیوه"},
    "AE": {"var": "Analysis", "fa": "سنسور آنالایزر (AE)", "role": "نمونه‌گیری آنلاین کیفیت گاز"},
    "GD": {"var": "GasDetection", "fa": "دتکتور نشت گاز (GD)", "role": "تشخیص نشت هیدروکربن/گاز سمی (به‌ویژه روی Cold Box 105-E-101)"},
    "CC": {"var": "Corrosion", "fa": "کوپن خوردگی (CC)", "role": "پایش نرخ خوردگی در سرویس‌های ترش و آمین"},
    "ER": {"var": "Corrosion", "fa": "پروب مقاومت الکتریکی خوردگی (ER)", "role": "پایش آنلاین خوردگی داخلی خطوط لوله"},
}

# Fluid / Service Codes (Legend 0003)
SERVICE_CODES: dict[str, dict[str, Any]] = {
    "G": {"fa": "گاز هیدروکربنی", "en": "Hydrocarbon Gas", "flammable": True},
    "L": {"fa": "مایع هیدروکربنی / میعانات", "en": "Hydrocarbon Liquid", "flammable": True},
    "HC": {"fa": "هیدروکربن دوفاز", "en": "Two-Phase Hydrocarbon", "flammable": True},
    "AM": {"fa": "محلول آمین (MDEA)", "en": "Amine (MDEA)", "corrosive": True},
    "GM": {"fa": "گلایکول (MEG)", "en": "Glycol (MEG)", "corrosive": False},
    "ME": {"fa": "متانول (ضد هیدرات/ضد یخ)", "en": "Methanol", "flammable": True, "toxic": True},
    "PR": {"fa": "مبرد پروپان", "en": "Propane Refrigerant", "flammable": True, "cryogenic": True},
    "FG": {"fa": "گاز سوخت (Fuel Gas)", "en": "Fuel Gas", "flammable": True},
    "SL": {"fa": "بخار کم‌فشار (LP Steam)", "en": "LP Steam", "hot": True},
    "SH": {"fa": "بخار پرفشار (HP Steam)", "en": "HP Steam", "hot": True},
    "CL": {"fa": "کندانس بخار کم‌فشار", "en": "LP Steam Condensate", "hot": True},
    "SW": {"fa": "آب دریا خنک‌کن", "en": "Sea Water"},
    "CW": {"fa": "آب خنک‌کن", "en": "Cooling Water"},
    "WS": {"fa": "آب ترش (حاوی H2S)", "en": "Sour Water", "sour": True},
    "FA9": {"fa": "فلر گاز مرطوب پرفشار (فاز ۹)", "en": "HP Wet/Met Gas Flare (Phase 9)", "flare": True},
    "FA10": {"fa": "فلر گاز مرطوب پرفشار (فاز ۱۰)", "en": "HP Wet/Met Gas Flare (Phase 10)", "flare": True},
    "FS9": {"fa": "فلر گاز ترش (فاز ۹)", "en": "Sour Gas Flare (Phase 9)", "flare": True, "sour": True},
    "FS10": {"fa": "فلر گاز ترش (فاز ۱۰)", "en": "Sour Gas Flare (Phase 10)", "flare": True, "sour": True},
    "FC9": {"fa": "فلر سرد پرفشار (کرایوژنیک)", "en": "HP Cold Flare", "flare": True, "cryogenic": True},
    "FT9": {"fa": "فلر سرد میان‌فشار", "en": "MP Cold Flare", "flare": True, "cryogenic": True},
    "FB9": {"fa": "فلر سرد کم‌فشار", "en": "LP Cold Flare", "flare": True},
    "DR": {"fa": "درین بسته هیدروکربنی", "en": "Hydrocarbon Closed Drain", "drain": True},
    "DA": {"fa": "درین بسته آمین", "en": "Amine Closed Drain", "drain": True},
    "DP": {"fa": "درین بسته سرد (کرایوژنیک)", "en": "Cold Closed Drain", "drain": True, "cryogenic": True},
    "MD": {"fa": "درین بسته گلایکول (MEG)", "en": "Glycol Closed Drain", "drain": True},
}
