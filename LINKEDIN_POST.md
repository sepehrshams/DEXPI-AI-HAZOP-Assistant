# متن آماده انتشار در لینکدین (LinkedIn Launch Post)

---

## نسخه انگلیسی (پیشنهادی برای دیده‌شدن بین‌المللی در حوزه Process Safety)

🚀 **Excited to share my new open-source Process Safety tool: DEXPI-AI-PHA!** 🧠🏭🛡️

In oil, gas, and petrochemical plants, critical safety workflows like **HAZOP (IEC 61882)**, **Management of Change (MOC)**, and **Maintenance Isolation Plans (LOTO & Blinding)** depend heavily on reading complex P&IDs accurately.

To bridge raw P&IDs with AI & Large Language Models cleanly, I built **DEXPI-AI-PHA** — an interactive web platform powered by the open **DEXPI 1.3 / Proteus XML 4.1** standard:

✅ **P&ID Image / PDF Upload & Symbol Recognition:** Upload any P&ID image or PDF to automatically detect equipment & safety symbols (`ESDV`, `SDV`, `BDV`, `PSV`, `PRV`, `KV`, `PT/LT/TT/AI/GD`, `ESD1/SD2/SD3/EDP1/USS`), render color-coded annotations, explain the process, highlight hazards & recommendations, and synthesize a **DEXPI Proteus XML** model.  
✅ **AI-Assisted HAZOP (IEC 61882):** Auto-partitions DEXPI nodes, extracts real existing safeguards directly from the P&ID graph (preventing LLM safeguard hallucination), scores Risk (`S×L`), and exports Excel-ready CSV & printable PDF reports.  
✅ **Management of Change (MOC) Impact Analyzer:** Traverses the DEXPI knowledge graph upstream & downstream to flag affected vessels, PSV relief margins, MDMT/brittle-fracture limits, and SIS interlocks.  
✅ **Maintenance Isolation Plans (LOTO & Blinding):** Automatically generates boundary valve cut-sets, Double Block & Bleed (DBB) + Positive Blinding (`SP/BL`), flare depressurization (`BDV`), closed drain, and N₂ purge checklists.  
✅ **Pre-Loaded Industrial Gas Processing Models:** Includes 4 complete DEXPI unit models (Acid Gas Removal / MDEA, MEG Regeneration & 200 bara Injection, Molecular Sieve Dehydration & Mercury Guard, and Cryogenic Ethane Recovery / Cold Box).

🌐 **Try the Live Interactive Web App (Free, Zero Installation):**  
👉 https://sepehrshams.github.io/DEXPI-AI-HAZOP-Assistant/

💻 **Full Open-Source Code (Web + Python FastAPI / OpenCV / NetworkX):**  
👉 https://github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant

Feedback from Process Safety, Chemical Engineering, and Industrial AI professionals is warmly welcomed!

#ProcessSafety #HAZOP #DEXPI #ChemicalEngineering #OilAndGas #MOC #LOTO #AIinEngineering #PID #SafetyEngineering #PHA #IEC61882

---

## نسخه فارسی (برای جامعه مهندسی شیمی و ایمنی فرایند ایران)

🚀 **معرفی ابزار متن‌باز جدیدم در حوزه ایمنی فرایند و هوش مصنوعی: DEXPI-AI-PHA** 🧠🏭🛡️

یکی از چالش‌های اصلی استفاده از هوش مصنوعی (LLM) در مطالعات ایمنی فرایند (**HAZOP**، **مدیریت تغییرات MOC** و **طرح‌های ایزولاسیون تعمیراتی LOTO**) این است که مدل‌های زبانی باید ابتدا ساختار واقعی نقشه‌های **P&ID** و ارتباط بین تجهیزات و لایه‌های حفاظتی را به درستی درک کنند.

در این پروژه با بهره‌گیری از استاندارد باز **DEXPI 1.3 / Proteus XML 4.1** و بینایی ماشین، یک وب‌سایت تعاملی و رایگان طراحی کردم که همه مهندسان فرایند و ایمنی می‌توانند بدون نصب هیچ نرم‌افزاری مستقیم در مرورگر از آن استفاده کنند:

🔹 **آپلود عکس یا PDF نقشه P&ID:** تشخیص خودکار نمادهای تجهیزات و ایمنی (`ESDV/SDV/BDV/PSV/KV/PT/LT/ESD1/SD2/SD3`)، کادربندی رنگی روی نقشه، توضیح فرایند در حال انجام، استخراج خطرات و پیشنهادها و تبدیل خودکار به فایل **DEXPI XML**  
🔹 **مطالعه HAZOP هوشمند (IEC 61882):** نودبندی خودکار روی گراف DEXPI، استخراج واقعی Safeguardهای موجود روی نقشه و خروجی اکسل (CSV) و چاپ PDF  
🔹 **تحلیل اثرات تغییرات (MOC):** ردیابی بالادست و پایین‌دست تغییر روی گراف فرایند و بررسی حاشیه PSV، خوردگی/جیوه/شکست ترد کرایوژنیک و اینترلاک‌های SIS  
🔹 **تولید طرح ایزولاسیون تعمیراتی (LOTO & Blinding):** استخراج خودکار شیرهای مرزی، الزامات DBB + بلیند مکانیکی، مسیر تخلیه فلر، درین بسته و پرجینگ N₂  
🔹 **مدل‌های آماده ۴ واحد پالایشگاه گاز (فاز ۹ و ۱۰):** شیرین‌سازی آمین (۱۰۱)، احیا و تزریق MEG پرفشار ۲۰۰ بار (۱۰۲)، نم‌زدایی و حذف جیوه (۱۰۴) و بازیافت کرایوژنیک اتان / Cold Box (۱۰۵)

🌐 **لینک مستقیم وب‌سایت (رایگان و قابل استفاده در مرورگر):**  
👉 https://sepehrshams.github.io/DEXPI-AI-HAZOP-Assistant/

💻 **کد کامل در گیتهاب (نسخه وب + بک‌اند پایتون FastAPI / OpenCV / NetworkX):**  
👉 https://github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant

خوشحال می‌شم تست کنید و نظرات تخصصی‌تون رو برام بنویسید!

#ایمنی_فرایند #مهندسی_شیمی #HAZOP #DEXPI #هوش_مصنوعی #نفت_و_گاز #MOC #LOTO #PID #ProcessSafety
