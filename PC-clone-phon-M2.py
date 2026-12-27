import json
import random
import re
import threading
import time
import urllib.parse
from java import dynamic_proxy, jarray, jclass
import nexa
# ==============================================================================
# CONFIGURATION (Edit defaults if needed)
# ==============================================================================
# 4 Link slots: ("Display Name", "URL"). Default selected is the first one (link1).
LINKS = [
    ("M_method", "https://m.facebook.com/login/identify/"),
    ("Prod_method", "https://m.prod.facebook.com/login/identify/"),
    ("Beta_method", "https://m.beta.facebook.com/login/identify/"),
    ("Alpha_method", "https://m.alpha.facebook.com/login/identify/"),
]
DEFAULT_LINK_NAME = "link1"       # Default selected Link name from LINKS
# 10 Custom User-Agent slots: ("Display Name", "UA String"). Default selected is the first one (UA1).
USER_AGENTS = [
    ("Samsung Official", "Mozilla/5.0 (Linux; Android 9; SM-A205YN Build/PPR1.180610.011; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/80.0.3987.99 Mobile Safari/537.36 [FBAN/DiscoverApp;FBAV/2.0.0.0.1266;]"),
    ("Default Android", "Mozilla/5.0 (Linux; Android 16; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.4402.78 Mobile Safari/537.36"),
    ("Msngr 138", "Mozilla/5.0 (Linux; Android 5.1.1; SM-J320F Build/LMY47V; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/61.0.3163.98 Mobile Safari/537.36 [FB_IAB/MESSENGER;FBAV/138.0.0.20.92;]"),
    ("UA4", ""),
    ("UA5", ""),
    ("UA6", ""),
    ("UA7", ""),
    ("UA8", ""),
    ("UA9", ""),
    ("UA10", ""),
]
DEFAULT_UA_NAME = "UA1"           # Default selected User-Agent name from USER_AGENTS
DEFAULT_NUMBER = True             # Default Number toggle: True = ON (E-Voult Auto), False = OFF (Manual)
DEFAULT_WT = "400-1500"           # Default random Wait Time range in ms before EVERY click
DEFAULT_SPLIT_PROXY = True        # Default Split Proxy toggle: True = ON (activates on Radio page), False = OFF (leave untouched)
DEFAULT_LANGUAGE = "fr-FR"        # Default: "fr-FR" (France - Francais)
DEFAULT_ADVANCED = True           # Default Advanced Split Mode: True = ON, False = OFF (New Profile)
DEFAULT_RESOLUTION_NAME = "Modern Android · 360×800 · DPR 3"
DEFAULT_RESOLUTION_WIDTH = 360
DEFAULT_RESOLUTION_HEIGHT = 800
DEFAULT_RESOLUTION_DPR = 3.0
DEFAULT_RESOLUTION_ZOOM = 100
SELECTOR_VISIBLE_ROWS = 3         # Number of rows visible in Resolution & Language scroll boxes
PROXY_APPLY_MAX_ATTEMPTS = 3      # Smart retry limit for apply() when route fails or native test fails
PROXY_VERIFY_MAX_RETRIES = 2      # Extra verify()-only retries when route is already applied
PROXY_RETRY_DELAY_SECONDS = 2.0   # Delay between proxy retry attempts (interruptible by Stop)
PROXY_GATE_WAIT_TIMEOUT_SECONDS = 120.0  # Max wait for sibling windows behind the proxy gate
MIN_DIGITS = 8                    # Manual mode: trigger Continue click when total digits >= 8
POLL_INTERVAL_SECONDS = 0.25      # DOM polling interval
COOKIE_COOLDOWN_SECONDS = 0.9     # Brief pause after clicking an all-cookies button
COOKIE_GRACE_SECONDS = 3.0        # Number ON: wait for late cookie popup if input appears first
AFTER_FILL_DELAY_SECONDS = 0.25   # Short wait after filling number so JS enables Continue
BRANCH_INITIAL_DELAY_SECONDS = 0.6 # Brief wait after Continue click before scanning for Branch 1
BRANCH_TIMEOUT_SECONDS = 25.0     # Stop slot if Branch 1 ('another') or Branch 2 ('Try') does not appear
BRANCH_2_POST_CLEAR_DELAY_SECONDS = 1.0 # Wait after Branch 2 clear_data + close_tab before reload
BRANCH_3_MIN_ROWS = 2             # Min clickable chevron rows to trigger Branch 3
BRANCH_3_MAX_ROWS = 5             # Max clickable chevron rows to trigger Branch 3
BRANCH_3_SETTLE_SECONDS = 0.5     # Brief settle check before selecting Branch 3 row card
BRANCH_3_AFTER_ROW_TIMEOUT_SECONDS = 25.0 # Wait for 'another' after Branch 3 bottom row click
BRANCH_3_CLICK_MAX_ATTEMPTS = 3   # Branch 3 row attempts (native center, native left-center, js_real)
BRANCH_3_VERIFY_WAIT_SECONDS = 1.0 # Post-click non-loading verify window before Branch 3 re-click
BRANCH_3_VERIFY_LOADING_WAIT_SECONDS = 4.0 # Extra cap if loading starts after Branch 3 row click
BRANCH_3_READ_RETRIES = 3         # Re-read attempts when Choose/your keywords are not yet matched
POST_RADIO_INITIAL_DELAY_SECONDS = 0.7 # Brief wait after Radio Continue before checking Branch 1.1 / 1.2
POST_RADIO_TIMEOUT_SECONDS = 45.0 # Max wait after Radio Continue (covers proxy switch + slow SPA load)
BRANCH_1_2_SETTLE_SECONDS = 3.0   # Grace window on non-'another' page WITH controls before declaring Branch 1.2
BRANCH_1_2_EMPTY_SETTLE_SECONDS = 8.0 # Longer grace window on text-only/buttonless page before declaring Branch 1.2
BRANCH_1_1_TIMEOUT_SECONDS = 90.0 # Per-cycle timeout for Branch 1.1 (silent AI scan + fill + Continue)
BRANCH_1_1_AFTER_FILL_MIN_MS = 1000 # Branch 1.1: min random delay (ms) after filling code before Continue (no extra WT)
BRANCH_1_1_AFTER_FILL_MAX_MS = 1500 # Branch 1.1: max random delay (ms) after filling code before Continue (no extra WT)
BRANCH_1_1_MAX_TOTAL_SCANS = 5    # Total scans in Branch 1.1 (1 initial + up to 4 TRY cycles)
BRANCH_1_1_RESULT_INITIAL_DELAY_SECONDS = 0.7 # Wait after Branch 1.1 Continue before TRY / receive check
BRANCH_1_1_RESULT_TIMEOUT_SECONDS = 30.0 # Post-load timeout for clickable TRY or receive button
BRANCH_1_1_RESULT_HARD_LOADING_GRACE_SECONDS = 15.0 # Extra cap if spinner stays stuck
BRANCH_1_1_AFTER_TRY_SETTLE_SECONDS = 0.9 # Wait after TRY click before verifying popup close
BRANCH_1_1_TRY_MAX_RECLICKS = 4   # Max re-clicks on same stuck TRY popup (excluded from scan limit)
BRANCH_1_1_TRY_RECLICK_MIN_MS = 800 # Min gap (ms) before re-clicking stuck TRY popup
BRANCH_1_1_TRY_RECLICK_MAX_MS = 1200 # Max gap (ms) before re-clicking stuck TRY popup
BRANCH_1_1_TRY_VERIFY_POLL_SECONDS = 1.0 # Extra non-loading verify window before TRY re-click
BRANCH_1_1_POPUP_CLOSE_TIMEOUT_SECONDS = 8.0 # Max loading wait after TRY click
BRANCH_1_1_POST_TRY_FORM_TIMEOUT_SECONDS = 30.0 # Post-TRY wait for another+Continue+input or receive
BRANCH_1_1_POST_TRY_HARD_LOADING_GRACE_SECONDS = 15.0 # Extra cap if spinner sticks after TRY closes
EXT_ID = "dip_ai_scanner"         # DIP Multi-AI 6-Code Scanner extension ID
EXT_INITIAL_DELAY_SECONDS = 0.5   # Brief wait before silent scan so challenge media paints cleanly
EXT_MAX_SCAN_ATTEMPTS = 3         # Retry count if scan fails, returns empty, or is not exact 6 chars
EXT_RETRY_DELAY_SECONDS = 1.0     # Delay between extension scan retries (interruptible by Stop)
EXT_BUSY_WAIT_SECONDS = 15.0      # Wait up to this long if extension reports busy before starting scan
EXT_REQUIRE_EXACT = True          # Require exact=True (6 chars for 6char/6upper; non-empty for any)
EXT_RESET_INSTANCES_ON_START = True # Disable -> enable EXT_ID once on Start to clear stale live WebViews (preserves approvals)
RADIO_INITIAL_DELAY_SECONDS = 0.6 # Brief wait after Branch 1 click before scanning radio options
RADIO_TIMEOUT_SECONDS = 25.0      # Stop slot if radio options / Continue do not appear
AFTER_RADIO_DELAY_SECONDS = 0.25  # Short wait after selecting radio option before Continue
MAX_RADIO_SELECT_RETRIES = 4      # Re-click limit if 2nd-from-bottom radio does not stay selected
MAX_REFILL_ATTEMPTS = 5           # Re-fill limit if page re-renders and clears the field
JS_EVAL_TIMEOUT_SECONDS = 4.0     # Per-evaluation timeout
LOAD_START_WAIT_SECONDS = 3.5     # Wait before retrying a blank/unstarted load
ATTACH_RETRY_SECONDS = 1.0        # Throttle WebView re-attach attempts in poll loop
WAIT_TIMEOUT_SECONDS = None       # Set seconds (e.g. 600) to auto-stop; None = wait
# ==============================================================================
COOKIE_WORD_PAIRS = {"en":[('cookie','all')],"bn":[('কুকি','সব')],"as":[('কুকি','সকলো')],"hi":[('कुकी','सभी')],"ne":[('कुकी','सबै')],"mr":[('कुकी','सर्व')],"gu":[('કૂકી','બધી')],"pa":[('ਕੂਕੀ','ਸਾਰੀਆਂ')],"ta":[('குக்கீ','அனைத்து')],"te":[('కుక్కీ','అన్ని')],"ml":[('കുക്കി','എല്ലാ')],"kn":[('ಕುಕೀ','ಎಲ್ಲಾ')],"ur":[('کوکی','تمام')],"fa":[('کوکی','همه')],"ar":[('ملفات تعريف الارتباط','بجميع')],"he":[('cookie','כל')],"fr":[('cookie','tous')],"de":[('cookie','alle')],"es":[('cookie','todas')],"pt":[('cookie','todo'),('cookie','toda')],"it":[('cookie','tutti')],"nl":[('cookie','alle')],"tr":[('çerez','tüm')],"pl":[('cookie','wszystkie')],"ru":[('cookie','все')],"uk":[('cookie','всі')],"cs":[('cookie','všechny')],"sk":[('cookie','všetky')],"hu":[('cookie','minden')],"ro":[('cookie','toate')],"el":[('cookies','όλα')],"sv":[('cookies','alla')],"no":[('informasjonskapsler','alle')],"nb":[('informasjonskapsler','alle')],"da":[('cookies','alle')],"fi":[('eväste','kaikki')],"hr":[('kolačić','sve')],"sr":[('колачић','све')],"ja":[('cookie','すべて')],"ko":[('쿠키','모든')],"zh":[('cookie','所有')],"id":[('cookie','semua')],"ms":[('kuki','semua')],"vi":[('cookie','tất cả')],"th":[('คุกกี้','ทั้งหมด')],"fil":[('cookie','lahat')],"sw":[('vidakuzi','vyote')],"af":[('koekies','alle')]}
CONTINUE_LABELS = {"en_US":["Continue"],"en_GB":["Continue"],"bn":["চালিয়ে যান","এগিয়ে যান"],"fr":["Continuer"],"de":["Weiter","Fortfahren"],"es":["Continuar"],"es_419":["Continuar"],"pt_BR":["Continuar"],"pt_PT":["Continuar"],"it":["Continua"],"nl":["Doorgaan"],"tr":["Devam et","Devam"],"pl":["Kontynuuj"],"ru":["Продолжить"],"uk":["Продовжити"],"ar":["متابعة","المتابعة"],"fa":["ادامه دهید","ادامه"],"ur":["جاری رکھیں"],"hi":["जारी रखें"],"ne":["जारी राख्नुहोस्"],"ta":["தொடரவும்"],"te":["కొనసాగించండి"],"ml":["തുടരുക"],"kn":["ಮುಂದುವರಿಸಿ"],"mr":["सुरू ठेवा","पुढे जा"],"gu":["ચાલુ રાખો"],"pa":["ਜਾਰੀ ਰੱਖੋ"],"as":["আগবাঢ়ক"],"ja":["続ける","続行"],"ko":["계속하기","계속"],"zh_CN":["继续"],"zh_TW":["繼續"],"id":["Lanjutkan","Lanjut"],"ms":["Teruskan","Terus"],"vi":["Tiếp tục"],"th":["ดำเนินการต่อ","ต่อไป"],"fil":["Magpatuloy"],"sw":["Endelea"],"af":["Gaan voort"],"cs":["Pokračovat"],"sk":["Pokračovať"],"hu":["Tovább","Folytatás"],"ro":["Continuă"],"el":["Συνέχεια"],"sv":["Fortsätt"],"nb":["Fortsett"],"da":["Fortsæt"],"fi":["Jatka"],"he":["המשך","המשיכו"],"hr":["Nastavi"],"sr":["Настави"]}
BRANCH_1_WORDS = {"en_US":["another"],"en_GB":["another"],"bn":["অন্য","অন্যভাবে","অন্যান্য","অন্যকোনো","বিকল্প"],"fr":["autre","autres","autrement"],"de":["andere","anderen","anderes","anderer","anderem","ander"],"es":["otra","otro","otras","otros"],"es_419":["otra","otro","otras","otros"],"pt_BR":["outra","outro","outras","outros"],"pt_PT":["outra","outro","outras","outros"],"it":["altro","altra","altri","altre"],"nl":["andere","ander","anders"],"tr":["başka","farklı"],"pl":["inny","inną","innego","innym","inne"],"ru":["другой","другую","другому","другим","другие","другое","по-другому"],"uk":["інший","іншу","іншому","іншим","інші","інше","іншого"],"ar":["أخرى","آخر","اخرى","اخر"],"fa":["دیگری","دیگر"],"ur":["اور","دوسرا","دوسری","دوسرے"],"hi":["दूसरा","दूसरे","दूसरी","अन्य"],"ne":["अर्को","अन्य"],"ta":["வேறு","மற்றொரு"],"te":["మరో","వేరే","ఇతర"],"ml":["മറ്റൊരു","മറ്റ്","വേറെ"],"kn":["ಬೇರೆ","ಇನ್ನೊಂದು","ಇತರ"],"mr":["दुसरा","दुसरे","दुसरी","इतर"],"gu":["બીજી","બીજો","બીજા","અન્ય"],"pa":["ਹੋਰ","ਦੂਜਾ","ਦੂਜੇ","ਦੂਜੀ"],"as":["আন","অন্য","অন্যভাবে"],"ja":["別の","他の","別な"],"ko":["다른"],"zh_CN":["其他","其它","另一","换一种"],"zh_TW":["其他","其它","另一","換一種"],"id":["lain","lainnya"],"ms":["lain","lainnya"],"vi":["khác"],"th":["อื่น"],"fil":["ibang","iba"],"sw":["nyingine","mwingine","lingine"],"af":["ander"],"cs":["jiný","jinou","jiným","jiné","jiná"],"sk":["iný","inú","iným","iné","iná"],"hu":["másik","más"],"ro":["altă","alt","alte","alți","altfel"],"el":["άλλο","άλλη","άλλον","άλλος","άλλα"],"sv":["annat","annan","andra"],"nb":["annen","annet","andre"],"da":["anden","andet","andre"],"fi":["toista","toinen","toisen","muu","muuta"],"he":["אחרת","אחר","אחרים"],"hr":["drugi","drugu","drugim","drugo","druge","druga"],"sr":["други","другу","другим","друго","друге","друга"]}
TRY_WORDS = {"en_US":["TRY","retry"],"en_GB":["TRY","retry"],"bn":["চেষ্টা"],"fr":["RÉESSAYER","REESSAYER","ESSAYER","RESSAYER","TENTER"],"de":["VERSUCHEN","VERSUCHE"],"es":["INTENTAR","REINTENTAR","INTÉNTALO","INTENTA"],"es_419":["INTENTAR","REINTENTAR","INTÉNTALO","INTENTA"],"pt_BR":["TENTAR","TENTE"],"pt_PT":["TENTAR","TENTE"],"it":["RIPROVA","RIPROVARE","PROVA"],"nl":["PROBEREN","PROBEER"],"tr":["DENE","DENEYİN","DENEYIN"],"pl":["SPRÓBUJ","SPROBUJ"],"ru":["ПОПЫТКУ","ПОПРОБОВАТЬ","ПОПРОБУЙТЕ"],"uk":["СПРОБУВАТИ","СПРОБУЙТЕ"],"ar":["المحاولة","حاول","محاولة"],"fa":["امتحان","تلاش"],"ur":["کوشش"],"hi":["कोशिश","प्रयास"],"ne":["प्रयास","कोसिस"],"ta":["முயற்சிக்கவும்","முயற்சி"],"te":["ప్రయత్నించండి","ప్రయత్నించు"],"ml":["ശ്രമിക്കുക","ശ്രമിക്കൂ"],"kn":["ಪ್ರಯತ್ನಿಸಿ"],"mr":["प्रयत्न"],"gu":["પ્રયાસ","પ્રયત્ન"],"pa":["ਕੋਸ਼ਿਸ਼"],"as":["চেষ্টা"],"ja":["試す","再試行","やり直す"],"ko":["시도"],"zh_CN":["重试","再试","试"],"zh_TW":["重試","再試","試"],"id":["COBA"],"ms":["CUBA"],"vi":["THỬ"],"th":["ลอง"],"fil":["SUBUKAN"],"sw":["JARIBU"],"af":["PROBEER"],"cs":["ZKUSIT","ZKUS","ZKUSTE"],"sk":["SKÚSIŤ","SKÚS","SKÚSTE"],"hu":["PRÓBÁLD","PRÓBÁLJA"],"ro":["ÎNCEARCĂ","REÎNCEARCĂ","INCEARCA"],"el":["ΔΟΚΙΜΑΣΤΕ","ΔΟΚΙΜΑΣΕ","ΠΡΟΣΠΑΘΗΣΤΕ","ΞΑΝΑΠΡΟΣΠΑΘΗΣΕ"],"sv":["FÖRSÖK"],"nb":["PRØV"],"da":["PRØV"],"fi":["YRITÄ"],"he":["נסה","נסו","לנסות"],"hr":["POKUŠAJ","POKUŠAJTE"],"sr":["ПОКУШАЈ","ПОКУШАЈТЕ"]}
BRANCH_3_WORDS = {"en_US":["Choose","your"],"en_GB":["Choose","your"],"bn":["আপনার","বেছে নিন"],"fr":["Choisissez","votre"],"de":["Wähle","dein"],"es":["Elige","tu"],"es_419":["Elige","tu"],"pt_BR":["Escolha","sua"],"pt_PT":["Escolha","a sua"],"it":["Scegli","il tuo"],"nl":["Kies","je"],"tr":["Hesabını","seç"],"pl":["Wybierz","swoje"],"ru":["Выберите","свой"],"uk":["Виберіть","свій"],"ar":["اختر","حسابك"],"fa":["حساب خود را","انتخاب کنید"],"ur":["اپنا","منتخب کریں"],"hi":["अपना","चुनें"],"ne":["आफ्नो","छान्नुहोस्"],"ta":["உங்கள்","தேர்ந்தெடுக்கவும்"],"te":["మీ","ఎంచుకోండి"],"ml":["നിങ്ങളുടെ","തിരഞ്ഞെടുക്കുക"],"kn":["ನಿಮ್ಮ","ಆಯ್ಕೆಮಾಡಿ"],"mr":["तुमचे","निवडा"],"gu":["તમારું","પસંદ કરો"],"pa":["ਆਪਣਾ","ਚੁਣੋ"],"as":["আপোনাৰ","বাছনি কৰক"],"ja":["アカウントを","選択してください"],"ko":["계정을","선택하세요"],"zh_CN":["选择","你的"],"zh_TW":["選擇","你的"],"id":["Pilih","akun Anda"],"ms":["Pilih","akaun anda"],"vi":["Chọn","tài khoản của bạn"],"th":["เลือก","บัญชีของคุณ"],"fil":["Piliin","ang iyong"],"sw":["Chagua","akaunti yako"],"af":["Kies","jou"],"cs":["Vyberte","svůj"],"sk":["Vyberte","svoj"],"hu":["Válaszd ki","a fiókodat"],"ro":["Alege-ți","contul"],"el":["Επιλέξτε","τον λογαριασμό σας"],"sv":["Välj","ditt"],"nb":["Velg","kontoen din"],"da":["Vælg","din"],"fi":["Valitse","tilisi"],"he":["בחר","את החשבון שלך"],"hr":["Odaberi","svoj"],"sr":["Изабери","свој"]}
RECEIVE_WORDS = {"en_US":["receive","received"],"en_GB":["receive","received"],"bn":["পাননি","পাইনি"],"fr":["reçu","recu","recevoir"],"de":["erhalten","bekommen"],"es":["recibido","recibiste"],"es_419":["recibiste","recibido"],"pt_BR":["recebeu","recebido"],"pt_PT":["recebeste","recebeu"],"it":["ricevuto"],"nl":["ontvangen"],"tr":["almadın","almadınız"],"pl":["otrzymano","otrzymałeś","otrzymałaś"],"ru":["получили","получил","получить"],"uk":["отримали","отримав","отримати"],"ar":["تتلقَ","تتلقى","تصلك","يصلك","استلمت"],"fa":["دریافت","نگرفتید"],"ur":["موصول"],"hi":["मिला","मिली","मिले","प्राप्त"],"ne":["प्राप्त"],"ta":["கிடைக்கவில்லையா","கிடைக்கவில்லை"],"te":["అందలేదా"],"ml":["ലഭിച്ചില്ലേ"],"kn":["ಸ್ವೀಕರಿಸಲಿಲ್ಲವೇ"],"mr":["मिळाला","मिळाली"],"gu":["મળ્યો","મળી"],"pa":["ਮਿਲਿਆ","ਮਿਲੀ"],"as":["পোৱা"],"ja":["届かない","届きません","受け取"],"ko":["받지","수신"],"zh_CN":["收到"],"zh_TW":["收到"],"id":["menerima"],"ms":["menerima"],"vi":["nhận"],"th":["ได้รับ"],"fil":["nakatanggap"],"sw":["Hukupokea"],"af":["ontvang"],"cs":["Neobdrželi","obdrželi"],"sk":["Nedostali","dostali"],"hu":["kaptál","kapta"],"ro":["primit"],"el":["λάβατε","έλαβες"],"sv":["Fick","fått"],"nb":["Mottok","mottatt"],"da":["modtaget","fik"],"fi":["saanut"],"he":["קיבלת","התקבל"],"hr":["primili"],"sr":["примили"]}
LOADING_TEXT_HINTS = {"en":["loading","please wait","just a moment","one moment","wait a moment","redirecting"],"bn":["লোড হচ্ছে","অপেক্ষা করুন"],"hi":["लोड हो रहा","कृपया प्रतीक्षा"],"fr":["chargement","veuillez patienter","un instant"],"de":["laden","bitte warten"],"es":["cargando","por favor espere","un momento"],"pt":["carregando","aguarde"],"it":["caricamento","attendere"],"nl":["laden","even geduld"],"tr":["yükleniyor","lütfen bekleyin"],"ru":["загрузка","подождите"],"uk":["завантаження","зачекайте"],"ar":["جار التحميل","جاري التحميل","يرجى الانتظار"],"id":["memuat","harap tunggu"],"ms":["memuatkan","sila tunggu"],"vi":["đang tải","vui lòng chờ"],"th":["กำลังโหลด"],"ja":["読み込み中"],"ko":["로딩 중","불러오는 중"],"zh":["加载中","載入中"]}
FALLBACK_LANGUAGES = [("United States — English","en-US"),("United Kingdom — English","en-GB"),("Bangladesh — বাংলা","bn-BD"),("France — Français","fr-FR"),("Germany — Deutsch","de-DE"),("Spain — Español","es-ES"),("Latin America — Español","es-419"),("Brazil — Português","pt-BR"),("Portugal — Português","pt-PT"),("Italy — Italiano","it-IT"),("Netherlands — Nederlands","nl-NL"),("Türkiye — Türkçe","tr-TR"),("Poland — Polski","pl-PL"),("Russia — Русский","ru-RU"),("Ukraine — Українська","uk-UA"),("Arab Region — العربية","ar"),("Iran — فارسی","fa-IR"),("Pakistan — اردو","ur-PK"),("India — हिन्दी","hi-IN"),("Nepal — नेपाली","ne-NP"),("India — தமிழ்","ta-IN"),("India — తెలుగు","te-IN"),("India — മലയാളം","ml-IN"),("India — ಕನ್ನಡ","kn-IN"),("India — मराठी","mr-IN"),("India — ગુજરાતી","gu-IN"),("India — ਪੰਜਾਬੀ","pa-IN"),("India — অসমীয়া","as-IN"),("Japan — 日本語","ja-JP"),("South Korea — 한국어","ko-KR"),("China — 中文（简体）","zh-CN"),("Taiwan — 中文（繁體）","zh-TW"),("Indonesia — Bahasa Indonesia","id-ID"),("Malaysia — Bahasa Melayu","ms-MY"),("Vietnam — Tiếng Việt","vi-VN"),("Thailand — ไทย","th-TH"),("Philippines — Filipino","fil-PH"),("Kenya — Kiswahili","sw-KE"),("South Africa — Afrikaans","af-ZA"),("Czechia — Čeština","cs-CZ"),("Slovakia — Slovenčina","sk-SK"),("Hungary — Magyar","hu-HU"),("Romania — Română","ro-RO"),("Greece — Ελληνικά","el-GR"),("Sweden — Svenska","sv-SE"),("Norway — Norsk","nb-NO"),("Denmark — Dansk","da-DK"),("Finland — Suomi","fi-FI"),("Israel — עברית","he-IL"),("Croatia — Hrvatski","hr-HR"),("Serbia — Српски","sr-RS")]
FALLBACK_RESOLUTIONS = [('Device Default · Use current device resolution',0,0,0.0),('Very Old Phone · 240×320 · DPR 1',240,320,1.0),('Old Phone · 320×480 · DPR 1',320,480,1.0),('Older Android · 360×640 · DPR 2',360,640,2.0),('Older iPhone · 375×667 · DPR 2',375,667,2.0),('Modern Android · 360×800 · DPR 3',360,800,3.0),('Modern iPhone · 390×844 · DPR 3',390,844,3.0),('Large Android · 412×915 · DPR 2.625',412,915,2.625),('Tablet · 768×1024 · DPR 2',768,1024,2.0),('Desktop HD · 1366×768 · DPR 1',1366,768,1.0),('Desktop Full HD · 1920×1080 · DPR 1',1920,1080,1.0)]
_NUMBER_LOCK = threading.Lock()
class _Runnable(dynamic_proxy(jclass("java.lang.Runnable"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def run(self):
    self._fn()
class _DialogClick(dynamic_proxy(jclass("android.content.DialogInterface$OnClickListener"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def onClick(self, dialog, which):
    self._fn(dialog, which)
class _DialogDismiss(dynamic_proxy(jclass("android.content.DialogInterface$OnDismissListener"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def onDismiss(self, dialog):
    self._fn(dialog)
class _ViewClick(dynamic_proxy(jclass("android.view.View$OnClickListener"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def onClick(self, view):
    self._fn(view)
class _ViewTouch(dynamic_proxy(jclass("android.view.View$OnTouchListener"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def onTouch(self, view, event):
    return bool(self._fn(view, event))
class _CheckedChange(dynamic_proxy(jclass("android.widget.CompoundButton$OnCheckedChangeListener"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def onCheckedChanged(self, button_view, is_checked):
    self._fn(button_view, bool(is_checked))
class _TextWatcher(dynamic_proxy(jclass("android.text.TextWatcher"))):
  def __init__(self, on_change):
    super().__init__()
    self._on_change = on_change
  def beforeTextChanged(self, s, start, count, after):
    pass
  def onTextChanged(self, s, start, before, count):
    self._on_change(str(s))
  def afterTextChanged(self, s):
    pass
class _ValueCallback(dynamic_proxy(jclass("android.webkit.ValueCallback"))):
  def __init__(self, fn):
    super().__init__()
    self._fn = fn
  def onReceiveValue(self, value):
    self._fn(value)
def _as_bool(val):
  if isinstance(val, bool):
    return val
  return str(val).strip().lower() == "true"
def _is_blank_url(url):
  u = str(url or "").strip().lower()
  return (not u) or u == "about:blank" or u.startswith("file:///android_asset/nexa-home")
def parse_wt_range(raw_wt):
  """Parse a WT string like '400-1500' or '400ms-1500ms' into (min_ms, max_ms)."""
  nums = [int(n) for n in re.findall(r"\d+", str(raw_wt or ""))]
  if len(nums) >= 2:
    low, high = nums[0], nums[1]
    if low > high:
      low, high = high, low
    return max(0, low), max(0, high)
  if len(nums) == 1:
    val = max(0, nums[0])
    return val, val
  return 400, 1500
def _sleep_interruptible(seconds, stop_event):
  end = time.monotonic() + float(seconds)
  while not stop_event.is_set():
    rem = end - time.monotonic()
    if rem <= 0:
      break
    stop_event.wait(min(0.2, rem))
def _wait_random_wt(wt_min_ms, wt_max_ms, slot_label="", action_name="action", stop_event=None):
  delay_ms = random.randint(int(wt_min_ms), int(wt_max_ms))
  if slot_label:
    print(f"[{slot_label}] Found {action_name} -> waiting {delay_ms}ms (WT) before click...")
  if stop_event is not None:
    _sleep_interruptible(delay_ms / 1000.0, stop_event)
  else:
    time.sleep(delay_ms / 1000.0)
  return delay_ms
def _extract_evoult_value(item):
  if isinstance(item, str):
    return item.strip()
  if isinstance(item, dict):
    for key in ("value", "text", "data", "entry", "content", "item"):
      v = item.get(key)
      if v is not None and str(v).strip():
        return str(v).strip()
  return ""
def _extract_evoult_status(item):
  if isinstance(item, dict):
    for key in ("status", "state", "flag", "tag"):
      v = item.get(key)
      if v is not None:
        return str(v).strip().upper()
  return ""
def _count_n_numbers():
  try:
    items = nexa.evoult.list(mode="Number")
    if isinstance(items, list):
      return sum(
        1
        for item in items
        if _extract_evoult_status(item) == "N" and _extract_evoult_value(item)
      )
  except Exception as exc:
    print(f"E-Voult Number read warning: {exc}")
  return 0
def _claim_next_n_number():
  with _NUMBER_LOCK:
    try:
      items = nexa.evoult.list(mode="Number")
      if isinstance(items, list):
        for idx, item in enumerate(items):
          if _extract_evoult_status(item) == "N":
            val = _extract_evoult_value(item)
            if val:
              nexa.evoult.set_status(idx, "U", mode="Number")
              return idx, val
    except Exception as exc:
      print(f"E-Voult Number claim error: {exc}")
    return None, ""
def _mark_evoult_number_status(number_value, new_status="F", preferred_idx=None):
  target_val = str(number_value or "").strip()
  target_st = str(new_status or "F").strip().upper()
  if not target_val:
    return False, None
  with _NUMBER_LOCK:
    try:
      items = nexa.evoult.list(mode="Number")
      if not isinstance(items, list):
        return False, None
      hit_idx = None
      if preferred_idx is not None and 0 <= int(preferred_idx) < len(items):
        it = items[int(preferred_idx)]
        if _extract_evoult_value(it) == target_val and _extract_evoult_status(it) != target_st:
          hit_idx = int(preferred_idx)
      if hit_idx is None:
        fallback_idx = None
        for idx, it in enumerate(items):
          if _extract_evoult_value(it) == target_val:
            cur_st = _extract_evoult_status(it)
            if cur_st == "U":
              hit_idx = idx
              break
            if cur_st != target_st and fallback_idx is None:
              fallback_idx = idx
        if hit_idx is None:
          hit_idx = fallback_idx
      if hit_idx is not None:
        nexa.evoult.set_status(hit_idx, target_st, mode="Number")
        return True, hit_idx
    except Exception as exc:
      print(f"E-Voult Number status update error ({target_st}): {exc}")
    return False, None
def _find_main_activity():
  Class = jclass("java.lang.Class")
  try:
    Python = jclass("com.chaquo.python.Python")
    app = Python.getPlatform().getApplication()
    loader = app.getClassLoader()
    bridge_cls = Class.forName("com.nexabrowse01.app.BrowserBridge", False, loader)
    ref_field = bridge_cls.getDeclaredField("activityRef")
    ref_field.setAccessible(True)
    weak_ref = ref_field.get(None)
    if weak_ref is not None:
      act = weak_ref.get()
      if act is not None and not act.isFinishing() and not act.isDestroyed():
        return act
  except Exception:
    pass
  try:
    ActivityThread = jclass("android.app.ActivityThread")
    thread = ActivityThread.currentActivityThread()
    m_activities = thread.getClass().getDeclaredField("mActivities")
    m_activities.setAccessible(True)
    records = m_activities.get(thread)
    if records is not None:
      it = records.values().iterator()
      while it.hasNext():
        rec = it.next()
        act_field = rec.getClass().getDeclaredField("activity")
        act_field.setAccessible(True)
        act = act_field.get(rec)
        if act is not None and not act.isFinishing() and not act.isDestroyed():
          return act
  except Exception:
    pass
  return None
def _normalize_link(raw_text):
  text = (raw_text or "").strip()
  if not text or text.lower() == "none":
    return ""
  if text.lower().startswith(("http://", "https://", "about:")):
    return text
  if " " not in text and "." in text:
    return "https://" + text
  return "https://www.google.com/search?q=" + urllib.parse.quote_plus(text)
def _get_link_options():
  items = []
  for entry in LINKS:
    if isinstance(entry, (tuple, list)) and len(entry) >= 2:
      name = str(entry[0] or "").strip()
      val = str(entry[1] or "").strip()
      if name:
        items.append((name, val))
  if not items:
    items.append(("link1", ""))
  return items
def _pick_default_link(link_items):
  target = str(DEFAULT_LINK_NAME or "").strip().lower()
  if target:
    for item in link_items:
      if item[0].strip().lower() == target:
        return item
  return link_items[0]
def _get_ua_options():
  items = []
  for entry in USER_AGENTS:
    if isinstance(entry, (tuple, list)) and len(entry) >= 2:
      name = str(entry[0] or "").strip()
      val = str(entry[1] or "").strip()
      if name:
        items.append((name, val))
  if not items:
    items.append(("UA1", ""))
  return items
def _pick_default_ua(ua_items):
  target = str(DEFAULT_UA_NAME or "").strip().lower()
  if target:
    for item in ua_items:
      if item[0].strip().lower() == target:
        return item
  return ua_items[0]
def _apply_user_agent_to_slots(slots, user_agent, ua_name="Aura Custom UA"):
  ua = str(user_agent or "").strip()
  name = str(ua_name or "Aura Custom UA").strip() or "Aura Custom UA"
  if not ua:
    print(f"[UA] '{name}' string is empty; skipping override (fill it inside USER_AGENTS).")
    return
  for slot in slots:
    pid = slot["profile_id"]
    try:
      nexa.profile(pid).set_user_agent(name, ua)
      print(f"[{slot['label']}] Applied User-Agent: {name}")
    except Exception as exc:
      print(f"[{slot['label']}] User-Agent apply warning ({name}): {exc}")
def _get_language_options():
  try:
    presets = nexa.language.list()
    if isinstance(presets, list) and presets:
      items = []
      for entry in presets:
        if isinstance(entry, dict):
          code = str(entry.get("code") or "").strip()
          label = str(entry.get("label") or "").strip()
          if code:
            items.append((label or code, code))
      if items:
        return items
  except Exception:
    pass
  return list(FALLBACK_LANGUAGES)
def _get_initial_language():
  if DEFAULT_LANGUAGE:
    return str(DEFAULT_LANGUAGE).strip()
  return "fr-FR"
def _get_initial_advanced_state():
  state = {
    "enabled": bool(DEFAULT_ADVANCED),
    "window_count": 1,
    "layout": "fixed",
    "orientation": "horizontal",
    "external_floating": False,
  }
  try:
    adv = nexa.advanced.get()
    if isinstance(adv, dict):
      wc = int(adv.get("window_count", 1) or 1)
      if wc in (1, 2, 3, 4):
        state["window_count"] = wc
      lay = str(adv.get("layout_mode", "fixed") or "fixed").lower()
      if lay in ("fixed", "floating"):
        state["layout"] = lay
      ori = str(adv.get("two_orientation", "horizontal") or "horizontal").lower()
      if ori in ("horizontal", "vertical"):
        state["orientation"] = ori
      state["external_floating"] = bool(adv.get("external_floating", False))
  except Exception:
    pass
  return state
def _get_resolution_options():
  try:
    presets = nexa.resolution.list()
    if isinstance(presets, list) and presets:
      items = []
      for entry in presets:
        if not isinstance(entry, dict):
          continue
        name = str(entry.get("name") or "").strip()
        try:
          width = int(entry.get("width", 0))
          height = int(entry.get("height", 0))
          dpr = float(entry.get("dpr", 0.0))
        except Exception:
          continue
        if not name:
          if width == 0:
            name = "Device Default · Use current device resolution"
          else:
            dpr_txt = f"{dpr:g}"
            name = f"{width}×{height} · DPR {dpr_txt}"
        items.append((name, width, height, dpr))
      if items:
        return items
  except Exception as exc:
    print(f"Resolution preset read warning: {exc}")
  return list(FALLBACK_RESOLUTIONS)
def _pick_default_resolution(res_items):
  for item in res_items:
    name, width, height, dpr = item
    if (
      width == int(DEFAULT_RESOLUTION_WIDTH)
      and height == int(DEFAULT_RESOLUTION_HEIGHT)
      and abs(float(dpr) - float(DEFAULT_RESOLUTION_DPR)) < 0.01
    ):
      return item
  target_name = str(DEFAULT_RESOLUTION_NAME or "").strip().lower()
  if target_name:
    for item in res_items:
      if item[0].strip().lower() == target_name:
        return item
  for item in res_items:
    if "modern android" in item[0].strip().lower():
      return item
  return res_items[0]
def _resolution_key(item):
  _name, width, height, dpr = item
  return f"{int(width)}x{int(height)}@{float(dpr):.3f}"
def _proxy_key(item):
  if not isinstance(item, dict):
    return ""
  pid = str(item.get("id") or "").strip()
  if pid:
    return pid
  host = str(item.get("host") or "").strip()
  port = int(item.get("port", 0) or 0)
  return f"{host}:{port}" if host and port > 0 else ""
def _get_global_proxy_info():
  info = {
    "configured": False,
    "id": "",
    "name": "",
    "protocol": "",
    "host": "",
    "port": 0,
    "saved_count": 0,
    "stopped": False,
    "needs_apply": False,
    "error": "",
  }
  try:
    status = nexa.proxy.status()
    if not isinstance(status, dict):
      status = {}
    selected_id = str(status.get("global_selected_proxy_id") or "").strip()
    info["stopped"] = bool(status.get("global_proxy_stopped", False))
    info["needs_apply"] = bool(status.get("global_proxy_needs_apply", False))
    saved = nexa.proxy.list()
    if not isinstance(saved, list):
      saved = []
    info["saved_count"] = len(saved)
    if selected_id:
      for item in saved:
        if _proxy_key(item) == selected_id:
          info["configured"] = True
          info["id"] = selected_id
          info["name"] = str(item.get("name") or "Proxy").strip()
          info["protocol"] = str(item.get("protocol") or "HTTP").strip().upper()
          info["host"] = str(item.get("host") or "").strip()
          info["port"] = int(item.get("port", 0) or 0)
          break
      if not info["configured"]:
        info["error"] = "Selected Global Proxy no longer exists in saved list."
    else:
      info["error"] = "No Global Proxy selected in Proxy Manager."
  except Exception as exc:
    info["error"] = str(exc)
  return info
class _ProxyGate:
  def __init__(self, enabled, proxy_id, proxy_name, stop_event):
    self.enabled = bool(enabled)
    self.proxy_id = str(proxy_id or "").strip()
    self.proxy_name = str(proxy_name or "Global Proxy").strip()
    self.stop_event = stop_event
    self._lock = threading.Lock()
    self._done_event = threading.Event()
    self._state = "idle"
    self._result = {
      "enabled": self.enabled,
      "applied": False,
      "verified": False,
      "warning": False,
      "error": "",
    }
  def _run_verify_retries(self, slot_label):
    """Retry verify() without tearing down an already installed loopback route."""
    last_err = ""
    for attempt in range(1, int(PROXY_VERIFY_MAX_RETRIES) + 1):
      if self.stop_event.is_set():
        return False, False, "Stopped"
      print(
        f"[{slot_label}] Smart retry: verifying Browser proxy route "
        f"({attempt}/{PROXY_VERIFY_MAX_RETRIES})..."
      )
      _sleep_interruptible(PROXY_RETRY_DELAY_SECONDS, self.stop_event)
      if self.stop_event.is_set():
        return False, False, "Stopped"
      try:
        vres = nexa.proxy.verify()
      except Exception as exc:
        last_err = str(exc)
        continue
      if not isinstance(vres, dict):
        last_err = "Empty verify response"
        continue
      if vres.get("success"):
        ip = str(vres.get("browser_actual_ip") or "").strip()
        ip_txt = f" (IP: {ip})" if ip else ""
        print(f"[{slot_label}] Split Proxy verified{ip_txt}.")
        return True, False, ""
      v_status = str(vres.get("status") or "").strip()
      last_err = str(vres.get("error") or v_status or "verification failed")
      if v_status == "verification_precondition_failed":
        return False, True, last_err
    return False, False, last_err
  def _activate_with_smart_retry(self, slot_label, trigger_profile_id):
    if not self.proxy_id:
      err = "No Global Proxy ID available."
      print(f"[{slot_label}] WARNING: {err} Proceeding to Continue.")
      return {"enabled": True, "applied": False, "verified": False, "warning": True, "error": err}
    print(
      f"[{slot_label}] Radio options detected -> enabling & applying Split Proxy "
      f"'{self.proxy_name}' ({self.proxy_id})..."
    )
    last_applied = False
    last_err = ""
    for attempt in range(1, int(PROXY_APPLY_MAX_ATTEMPTS) + 1):
      if self.stop_event.is_set():
        return {"enabled": True, "applied": last_applied, "verified": False, "warning": True, "error": "Stopped"}
      try:
        en_res = nexa.proxy.enable(trigger_profile_id)
        if isinstance(en_res, dict) and not en_res.get("success", True):
          print(
            f"[{slot_label}] Split Proxy enable note (attempt {attempt}): "
            f"{en_res.get('status', '')}"
          )
      except Exception as exc:
        last_err = f"enable failed: {exc}"
        print(f"[{slot_label}] Split Proxy enable warning (attempt {attempt}/{PROXY_APPLY_MAX_ATTEMPTS}): {exc}")
        if attempt < int(PROXY_APPLY_MAX_ATTEMPTS):
          _sleep_interruptible(PROXY_RETRY_DELAY_SECONDS, self.stop_event)
          continue
        break
      try:
        ares = nexa.proxy.apply(self.proxy_id)
      except Exception as exc:
        last_err = str(exc)
        last_applied = False
        print(f"[{slot_label}] Split Proxy apply error (attempt {attempt}/{PROXY_APPLY_MAX_ATTEMPTS}): {exc}")
        if attempt < int(PROXY_APPLY_MAX_ATTEMPTS):
          _sleep_interruptible(PROXY_RETRY_DELAY_SECONDS, self.stop_event)
        continue
      if not isinstance(ares, dict):
        ares = {}
      applied = bool(ares.get("applied") or ares.get("route_applied"))
      last_applied = applied
      browser_verified = bool(ares.get("browser_verified"))
      native_info = ares.get("native_test") if isinstance(ares.get("native_test"), dict) else {}
      native_ok = bool(native_info.get("success", False))
      status_txt = str(ares.get("status") or "").strip()
      native_err = str(native_info.get("error") or "").strip()
      last_err = str(ares.get("error") or native_err or status_txt or "unknown proxy error")
      if applied and browser_verified:
        bv = ares.get("browser_verification") if isinstance(ares.get("browser_verification"), dict) else {}
        ip = str(bv.get("browser_actual_ip") or native_info.get("ip") or "").strip()
        ip_txt = f" (IP: {ip})" if ip else ""
        print(f"[{slot_label}] Split Proxy applied & verified{ip_txt}.")
        return {"enabled": True, "applied": True, "verified": True, "warning": False, "error": ""}
      if applied and native_ok and not browser_verified:
        print(
          f"[{slot_label}] Split Proxy route applied, Browser verification incomplete "
          f"({last_err}); starting verify-only smart retries..."
        )
        verified, needs_reapply, verr = self._run_verify_retries(slot_label)
        if verified:
          return {"enabled": True, "applied": True, "verified": True, "warning": False, "error": ""}
        last_err = verr or last_err
        if not needs_reapply:
          break
      elif applied and not native_ok:
        print(
          f"[{slot_label}] Split Proxy route applied, native test failed ({last_err}); "
          "retrying native test..."
        )
        if self.stop_event.is_set():
          break
        try:
          _sleep_interruptible(PROXY_RETRY_DELAY_SECONDS, self.stop_event)
          tres = nexa.proxy.test(self.proxy_id)
        except Exception as exc:
          tres = {"success": False, "error": str(exc)}
        if isinstance(tres, dict) and tres.get("success") and tres.get("saved", True):
          verified, _needs_reapply, verr = self._run_verify_retries(slot_label)
          if verified:
            return {"enabled": True, "applied": True, "verified": True, "warning": False, "error": ""}
          last_err = verr or last_err
        else:
          last_err = str((tres or {}).get("error") or last_err)
      else:
        print(
          f"[{slot_label}] Split Proxy apply attempt {attempt}/{PROXY_APPLY_MAX_ATTEMPTS} "
          f"failed ({last_err})."
        )
      if attempt < int(PROXY_APPLY_MAX_ATTEMPTS) and not self.stop_event.is_set():
        _sleep_interruptible(PROXY_RETRY_DELAY_SECONDS, self.stop_event)
    if last_applied:
      print(
        f"[{slot_label}] WARNING: Split Proxy route is installed, but verification failed "
        f"after smart retries ({last_err}). Proceeding to click Continue."
      )
    else:
      print(
        f"[{slot_label}] WARNING: Split Proxy failed to apply after "
        f"{PROXY_APPLY_MAX_ATTEMPTS} attempts ({last_err}). Proceeding to click Continue."
      )
    return {
      "enabled": True,
      "applied": last_applied,
      "verified": False,
      "warning": True,
      "error": last_err,
    }
  def ensure_active(self, slot_label, trigger_profile_id):
    if not self.enabled:
      return self._result
    with self._lock:
      if self._state == "done":
        return self._result
      if self._state == "idle":
        self._state = "applying"
        is_owner = True
      else:
        is_owner = False
    if not is_owner:
      print(
        f"[{slot_label}] Waiting for Split Proxy activation "
        "(triggered by another window)..."
      )
      deadline = time.monotonic() + float(PROXY_GATE_WAIT_TIMEOUT_SECONDS)
      while not self._done_event.is_set() and not self.stop_event.is_set():
        if time.monotonic() >= deadline:
          print(
            f"[{slot_label}] WARNING: Timed out waiting for Split Proxy gate. "
            "Proceeding to click Continue."
          )
          return {
            "enabled": True,
            "applied": False,
            "verified": False,
            "warning": True,
            "error": "proxy_gate_wait_timeout",
          }
        self._done_event.wait(0.2)
      return self._result
    try:
      self._result = self._activate_with_smart_retry(slot_label, trigger_profile_id)
    except Exception as exc:
      print(f"[{slot_label}] WARNING: Unexpected Split Proxy error ({exc}). Proceeding to Continue.")
      self._result = {
        "enabled": True,
        "applied": False,
        "verified": False,
        "warning": True,
        "error": str(exc),
      }
    finally:
      with self._lock:
        self._state = "done"
        self._done_event.set()
    return self._result
  def reset(self):
    """Reset gate for single-window restart after Branch 2 cleanup."""
    with self._lock:
      self._state = "idle"
      self._done_event.clear()
      self._result = {"enabled": self.enabled, "applied": False, "verified": False, "warning": False, "error": ""}
def prompt_setup_gui(activity, available_n_count=0, proxy_info=None):
 if proxy_info is None:
  proxy_info = {"configured": False, "name": "", "protocol": "", "host": "", "port": 0}
 lang_items = _get_language_options()
 initial_code = _get_initial_language()
 if not any(code.lower() == initial_code.lower() for _, code in lang_items):
  lang_items.insert(0, (f"Current — {initial_code}", initial_code))
 selected_entry = next(
  (item for item in lang_items if item[1].lower() == initial_code.lower()),
  lang_items[0],
 )
 res_items = _get_resolution_options()
 selected_res = _pick_default_resolution(res_items)
 ua_items = _get_ua_options()
 selected_ua = _pick_default_ua(ua_items)
 link_items = _get_link_options()
 selected_link = _pick_default_link(link_items)
 init_adv = _get_initial_advanced_state()
 done = threading.Event()
 state = {
  "submitted": False,
  "link_name": selected_link[0],
  "link": selected_link[1],
  "ua_name": selected_ua[0],
  "user_agent": selected_ua[1],
  "number_enabled": bool(DEFAULT_NUMBER),
  "wt": str(DEFAULT_WT or "400-1500").strip(),
  "split_proxy_enabled": bool(DEFAULT_SPLIT_PROXY),
  "advanced_enabled": init_adv["enabled"],
  "window_count": init_adv["window_count"],
  "layout": init_adv["layout"],
  "orientation": init_adv["orientation"],
  "external_floating": init_adv["external_floating"],
  "res_name": selected_res[0],
  "res_width": int(selected_res[1]),
  "res_height": int(selected_res[2]),
  "res_dpr": float(selected_res[3]),
  "res_zoom": int(DEFAULT_RESOLUTION_ZOOM),
  "lang_label": selected_entry[0],
  "lang_code": selected_entry[1],
  "error": None,
 }
 dialog_ref = [None]
 keep_refs = []
 def show_dialog():
  try:
   AlertDialogBuilder = jclass("android.app.AlertDialog$Builder")
   LinearLayout = jclass("android.widget.LinearLayout")
   LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
   ScrollView = jclass("android.widget.ScrollView")
   TextView = jclass("android.widget.TextView")
   EditText = jclass("android.widget.EditText")
   Switch = jclass("android.widget.Switch")
   InputType = jclass("android.text.InputType")
   Color = jclass("android.graphics.Color")
   Typeface = jclass("android.graphics.Typeface")
   Gravity = jclass("android.view.Gravity")
   View = jclass("android.view.View")
   MotionEvent = jclass("android.view.MotionEvent")
   WindowLayoutParams = jclass("android.view.WindowManager$LayoutParams")
   GradientDrawable = jclass("android.graphics.drawable.GradientDrawable")
   TruncateAt = jclass("android.text.TextUtils$TruncateAt")
   dp = float(activity.getResources().getDisplayMetrics().density)
   pad_h = int(10 * dp)
   pad_v = int(10 * dp)
   stroke_px = max(1, int(round(1.0 * dp)))
   active_bg = Color.parseColor("#1D4ED8")
   inactive_bg = Color.parseColor("#2A3342")
   on_color = Color.parseColor("#16A34A")
   off_color = Color.parseColor("#64748B")
   muted_color = Color.parseColor("#94A3B8")
   caption_color = Color.parseColor("#93C5FD")
   item_text_color = Color.parseColor("#E2E8F0")
   def make_box(fill_hex, stroke_hex=None, radius_dp=3.0, stroke_dp=1.0):
    d = GradientDrawable()
    d.setColor(Color.parseColor(fill_hex))
    d.setCornerRadius(float(radius_dp * dp))
    if stroke_hex:
     d.setStroke(max(1, int(round(stroke_dp * dp))), Color.parseColor(stroke_hex))
    return d
   def style_chip(tv, is_active):
    tv.setGravity(Gravity.CENTER)
    tv.setPadding(int(10 * dp), int(8 * dp), int(10 * dp), int(8 * dp))
    tv.setTextSize(float(13))
    if is_active:
     tv.setBackgroundColor(active_bg)
     tv.setTextColor(Color.WHITE)
     tv.setTypeface(Typeface.DEFAULT_BOLD)
    else:
     tv.setBackgroundColor(inactive_bg)
     tv.setTextColor(Color.parseColor("#CBD5E1"))
     tv.setTypeface(Typeface.DEFAULT)
   outer_scroll = ScrollView(activity)
   root = LinearLayout(activity)
   root.setOrientation(LinearLayout.VERTICAL)
   root.setPadding(pad_h, pad_v, pad_h, pad_v)
   outer_scroll.addView(root)
   top_labels = LinearLayout(activity)
   top_labels.setOrientation(LinearLayout.HORIZONTAL)
   top_labels.setLayoutParams(LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT))
   ua_lbl = TextView(activity)
   ua_lbl.setText("User-Agent:")
   ua_lbl.setTypeface(Typeface.DEFAULT_BOLD)
   ua_lbl_lp = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   ua_lbl_lp.rightMargin = int(6 * dp)
   ua_lbl.setLayoutParams(ua_lbl_lp)
   top_labels.addView(ua_lbl)
   link_label = TextView(activity)
   link_label.setText("Link:")
   link_label.setTypeface(Typeface.DEFAULT_BOLD)
   link_label.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(2.0)))
   top_labels.addView(link_label)
   root.addView(top_labels)
   top_row = LinearLayout(activity)
   top_row.setOrientation(LinearLayout.HORIZONTAL)
   top_row.setGravity(Gravity.CENTER_VERTICAL)
   top_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
   top_row_params.topMargin = int(4 * dp)
   top_row.setLayoutParams(top_row_params)
   ua_box = TextView(activity)
   ua_box.setText(f"{state['ua_name']} ▾")
   ua_box.setSingleLine(True)
   ua_box.setEllipsize(TruncateAt.END)
   ua_box.setGravity(Gravity.CENTER_VERTICAL)
   ua_box.setTextSize(float(13))
   ua_box.setTypeface(Typeface.DEFAULT_BOLD)
   ua_box.setTextColor(Color.WHITE)
   ua_box.setPadding(int(10 * dp), int(8 * dp), int(8 * dp), int(8 * dp))
   ua_box.setBackground(make_box("#1B2028", "#3B82F6", 4.0, 1.2))
   ua_box_lp = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   ua_box_lp.rightMargin = int(6 * dp)
   ua_box.setLayoutParams(ua_box_lp)
   top_row.addView(ua_box)
   def open_ua_picker(_view):
    try:
     ua_names = [nm for nm, _val in ua_items]
     ua_arr = jarray(jclass("java.lang.CharSequence"))(ua_names)
     def on_pick(dlg, which):
      idx = int(which)
      if 0 <= idx < len(ua_items):
       state["ua_name"] = ua_items[idx][0]
       state["user_agent"] = ua_items[idx][1]
       ua_box.setText(f"{state['ua_name']} ▾")
      try:
       dlg.dismiss()
      except Exception:
       pass
     l_pick = _DialogClick(on_pick)
     keep_refs.append(l_pick)
     b_ua = AlertDialogBuilder(activity)
     b_ua.setTitle("Select User-Agent")
     b_ua.setItems(ua_arr, l_pick)
     b_ua.setNegativeButton("Cancel", None)
     b_ua.create().show()
    except Exception as exc_ua:
     print(f"UA picker error: {exc_ua}")
   l_ua_box = _ViewClick(open_ua_picker)
   keep_refs.append(l_ua_box)
   ua_box.setOnClickListener(l_ua_box)
   link_box = TextView(activity)
   link_box.setText(f"{state['link_name']} ▾")
   link_box.setSingleLine(True)
   link_box.setEllipsize(TruncateAt.END)
   link_box.setGravity(Gravity.CENTER_VERTICAL)
   link_box.setTextSize(float(13))
   link_box.setTypeface(Typeface.DEFAULT_BOLD)
   link_box.setTextColor(Color.WHITE)
   link_box.setPadding(int(10 * dp), int(8 * dp), int(8 * dp), int(8 * dp))
   link_box.setBackground(make_box("#1B2028", "#3B82F6", 4.0, 1.2))
   link_box.setLayoutParams(
    LayoutParams(0, LayoutParams.WRAP_CONTENT, float(2.0))
   )
   top_row.addView(link_box)
   def open_link_picker(_view):
    try:
     link_names = [nm for nm, _val in link_items]
     link_arr = jarray(jclass("java.lang.CharSequence"))(link_names)
     def on_pick(dlg, which):
      idx = int(which)
      if 0 <= idx < len(link_items):
       state["link_name"] = link_items[idx][0]
       state["link"] = link_items[idx][1]
       link_box.setText(f"{state['link_name']} ▾")
      try:
       dlg.dismiss()
      except Exception:
       pass
     l_pick = _DialogClick(on_pick)
     keep_refs.append(l_pick)
     b_lnk = AlertDialogBuilder(activity)
     b_lnk.setTitle("Select Link")
     b_lnk.setItems(link_arr, l_pick)
     b_lnk.setNegativeButton("Cancel", None)
     b_lnk.create().show()
    except Exception as exc_lnk:
     print(f"Link picker error: {exc_lnk}")
   l_link_box = _ViewClick(open_link_picker)
   keep_refs.append(l_link_box)
   link_box.setOnClickListener(l_link_box)
   root.addView(top_row)
   num_row = LinearLayout(activity)
   num_row.setOrientation(LinearLayout.HORIZONTAL)
   num_row.setGravity(Gravity.CENTER_VERTICAL)
   num_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   num_row_params.topMargin = int(12 * dp)
   num_row.setLayoutParams(num_row_params)
   num_label = TextView(activity)
   num_label.setText("Number (E-Voult Auto):")
   num_label.setTypeface(Typeface.DEFAULT_BOLD)
   num_label.setLayoutParams(
    LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   )
   num_row.addView(num_label)
   num_status = TextView(activity)
   num_status.setPadding(0, 0, int(8 * dp), 0)
   num_status.setTypeface(Typeface.DEFAULT_BOLD)
   num_status.setTextSize(float(13))
   num_row.addView(num_status)
   number_switch = Switch(activity)
   number_switch.setChecked(bool(state["number_enabled"]))
   num_row.addView(number_switch)
   root.addView(num_row)
   num_hint = TextView(activity)
   num_hint.setTextSize(float(12))
   num_hint.setPadding(0, int(4 * dp), 0, 0)
   root.addView(num_hint)
   def refresh_number_ui(is_on):
    if is_on:
     num_status.setText("ON")
     num_status.setTextColor(on_color)
     num_hint.setText(
      f"Available 'N' numbers: {available_n_count}. "
      "Takes top 'N' entry per window, marks 'U', fills field & clicks Continue."
     )
    else:
     num_status.setText("OFF")
     num_status.setTextColor(off_color)
     num_hint.setText(
      f"Manual mode: paste {MIN_DIGITS}+ digits into the field to click Continue."
     )
   def on_number_toggled(_view, is_checked):
    state["number_enabled"] = bool(is_checked)
    refresh_number_ui(state["number_enabled"])
   l_switch = _CheckedChange(on_number_toggled)
   keep_refs.append(l_switch)
   number_switch.setOnCheckedChangeListener(l_switch)
   refresh_number_ui(state["number_enabled"])
   wt_row = LinearLayout(activity)
   wt_row.setOrientation(LinearLayout.HORIZONTAL)
   wt_row.setGravity(Gravity.CENTER_VERTICAL)
   wt_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   wt_row_params.topMargin = int(8 * dp)
   wt_row.setLayoutParams(wt_row_params)
   wt_label = TextView(activity)
   wt_label.setText("WT (ms):")
   wt_label.setTypeface(Typeface.DEFAULT_BOLD)
   wt_label.setPadding(0, 0, int(10 * dp), 0)
   wt_row.addView(wt_label)
   wt_input = EditText(activity)
   wt_input.setHint("400-1500")
   wt_input.setSingleLine(True)
   wt_input.setInputType(InputType.TYPE_CLASS_TEXT)
   wt_input.setText(state["wt"])
   wt_input.setLayoutParams(
    LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   )
   wt_row.addView(wt_input)
   root.addView(wt_row)
   proxy_row = LinearLayout(activity)
   proxy_row.setOrientation(LinearLayout.HORIZONTAL)
   proxy_row.setGravity(Gravity.CENTER_VERTICAL)
   proxy_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   proxy_row_params.topMargin = int(10 * dp)
   proxy_row.setLayoutParams(proxy_row_params)
   proxy_label = TextView(activity)
   proxy_label.setText("Split Proxy:")
   proxy_label.setTypeface(Typeface.DEFAULT_BOLD)
   proxy_label.setLayoutParams(
    LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   )
   proxy_row.addView(proxy_label)
   proxy_status = TextView(activity)
   proxy_status.setPadding(0, 0, int(8 * dp), 0)
   proxy_status.setTypeface(Typeface.DEFAULT_BOLD)
   proxy_status.setTextSize(float(13))
   proxy_row.addView(proxy_status)
   proxy_switch = Switch(activity)
   proxy_switch.setChecked(bool(state["split_proxy_enabled"]))
   proxy_row.addView(proxy_switch)
   root.addView(proxy_row)
   proxy_hint = TextView(activity)
   proxy_hint.setTextSize(float(12))
   proxy_hint.setPadding(0, int(4 * dp), 0, 0)
   root.addView(proxy_hint)
   warn_color = Color.parseColor("#F59E0B")
   muted_hint_colors = proxy_hint.getTextColors()
   def refresh_proxy_ui(is_on):
    if is_on:
     proxy_status.setText("ON")
     if proxy_info.get("configured"):
      proxy_status.setTextColor(on_color)
      proxy_hint.setTextColor(muted_hint_colors)
      proxy_hint.setText(
       f"Global Proxy: {proxy_info.get('name')} "
       f"({proxy_info.get('protocol')} · {proxy_info.get('host')}:{proxy_info.get('port')}). "
       "Starts OFF (direct), then enables & applies on Radio page."
      )
     else:
      proxy_status.setTextColor(warn_color)
      proxy_hint.setTextColor(warn_color)
      proxy_hint.setText(
       "Required: select a Global Proxy in Proxy Manager before pressing Start."
      )
    else:
     proxy_status.setText("OFF")
     proxy_status.setTextColor(off_color)
     proxy_hint.setTextColor(muted_hint_colors)
     proxy_hint.setText(
      "Proxy settings will not be changed (stays as currently configured)."
     )
   def on_proxy_toggled(_view, is_checked):
    state["split_proxy_enabled"] = bool(is_checked)
    refresh_proxy_ui(state["split_proxy_enabled"])
   l_proxy_switch = _CheckedChange(on_proxy_toggled)
   keep_refs.append(l_proxy_switch)
   proxy_switch.setOnCheckedChangeListener(l_proxy_switch)
   refresh_proxy_ui(state["split_proxy_enabled"])
   adv_row = LinearLayout(activity)
   adv_row.setOrientation(LinearLayout.HORIZONTAL)
   adv_row.setGravity(Gravity.CENTER_VERTICAL)
   adv_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   adv_row_params.topMargin = int(10 * dp)
   adv_row.setLayoutParams(adv_row_params)
   adv_title = TextView(activity)
   adv_title.setText("Advanced Split Mode:")
   adv_title.setTypeface(Typeface.DEFAULT_BOLD)
   adv_title.setLayoutParams(
    LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   )
   adv_row.addView(adv_title)
   adv_toggle_btn = TextView(activity)
   adv_toggle_btn.setLayoutParams(
    LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
   )
   adv_row.addView(adv_toggle_btn)
   root.addView(adv_row)
   adv_panel = LinearLayout(activity)
   adv_panel.setOrientation(LinearLayout.VERTICAL)
   adv_panel_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   adv_panel_params.topMargin = int(8 * dp)
   adv_panel.setLayoutParams(adv_panel_params)
   adv_panel.setPadding(int(10 * dp), int(8 * dp), int(10 * dp), int(8 * dp))
   adv_panel.setBackgroundColor(Color.parseColor("#18202C"))
   root.addView(adv_panel)
   win_lbl = TextView(activity)
   win_lbl.setText("Windows (creates 1 new profile per window):")
   win_lbl.setTextSize(float(12))
   win_lbl.setTypeface(Typeface.DEFAULT_BOLD)
   win_lbl.setTextColor(Color.parseColor("#E2E8F0"))
   adv_panel.addView(win_lbl)
   win_row = LinearLayout(activity)
   win_row.setOrientation(LinearLayout.HORIZONTAL)
   win_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   win_row_params.topMargin = int(4 * dp)
   win_row_params.bottomMargin = int(8 * dp)
   win_row.setLayoutParams(win_row_params)
   adv_panel.addView(win_row)
   win_chips = {}
   for count in (1, 2, 3, 4):
    chip = TextView(activity)
    chip.setText(f"{count}W")
    chip.setSingleLine(True)
    cp = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
    if count < 4:
     cp.rightMargin = int(5 * dp)
    chip.setLayoutParams(cp)
    win_chips[count] = chip
    win_row.addView(chip)
   lay_lbl = TextView(activity)
   lay_lbl.setText("Split Layout:")
   lay_lbl.setTextSize(float(12))
   lay_lbl.setTypeface(Typeface.DEFAULT_BOLD)
   lay_lbl.setTextColor(Color.parseColor("#E2E8F0"))
   adv_panel.addView(lay_lbl)
   lay_row = LinearLayout(activity)
   lay_row.setOrientation(LinearLayout.HORIZONTAL)
   lay_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   lay_row_params.topMargin = int(4 * dp)
   lay_row_params.bottomMargin = int(8 * dp)
   lay_row.setLayoutParams(lay_row_params)
   adv_panel.addView(lay_row)
   lay_chips = {}
   for key, label in (("fixed", "Fixed Split"), ("floating", "Floating")):
    chip = TextView(activity)
    chip.setText(label)
    cp = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
    if key == "fixed":
     cp.rightMargin = int(6 * dp)
    chip.setLayoutParams(cp)
    lay_chips[key] = chip
    lay_row.addView(chip)
   ori_box = LinearLayout(activity)
   ori_box.setOrientation(LinearLayout.VERTICAL)
   adv_panel.addView(ori_box)
   ori_lbl = TextView(activity)
   ori_lbl.setText("2-Window Orientation:")
   ori_lbl.setTextSize(float(12))
   ori_lbl.setTypeface(Typeface.DEFAULT_BOLD)
   ori_lbl.setTextColor(Color.parseColor("#E2E8F0"))
   ori_box.addView(ori_lbl)
   ori_row = LinearLayout(activity)
   ori_row.setOrientation(LinearLayout.HORIZONTAL)
   ori_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   ori_row_params.topMargin = int(4 * dp)
   ori_row_params.bottomMargin = int(6 * dp)
   ori_row.setLayoutParams(ori_row_params)
   ori_box.addView(ori_row)
   ori_chips = {}
   for key, label in (
    ("horizontal", "Horizontal (Side-by-Side)"),
    ("vertical", "Vertical (Top/Bottom)"),
   ):
    chip = TextView(activity)
    chip.setText(label)
    cp = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
    if key == "horizontal":
     cp.rightMargin = int(6 * dp)
    chip.setLayoutParams(cp)
    ori_chips[key] = chip
    ori_row.addView(chip)
   ext_box = LinearLayout(activity)
   ext_box.setOrientation(LinearLayout.HORIZONTAL)
   ext_box.setGravity(Gravity.CENTER_VERTICAL)
   ext_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   ext_params.topMargin = int(2 * dp)
   ext_box.setLayoutParams(ext_params)
   adv_panel.addView(ext_box)
   ext_lbl = TextView(activity)
   ext_lbl.setText("External Floating Overlay (1 Window):")
   ext_lbl.setTextSize(float(12))
   ext_lbl.setTextColor(Color.parseColor("#E2E8F0"))
   ext_lbl.setLayoutParams(
    LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   )
   ext_box.addView(ext_lbl)
   ext_chip = TextView(activity)
   ext_chip.setLayoutParams(
    LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
   )
   ext_box.addView(ext_chip)
   def refresh_advanced_ui():
    is_on = state["advanced_enabled"]
    if is_on:
     adv_toggle_btn.setText("ON (Split Windows)")
     style_chip(adv_toggle_btn, True)
     adv_panel.setVisibility(View.VISIBLE)
    else:
     adv_toggle_btn.setText("OFF (New Profile)")
     style_chip(adv_toggle_btn, False)
     adv_panel.setVisibility(View.GONE)
    for c, chip in win_chips.items():
     style_chip(chip, state["window_count"] == c)
    for k, chip in lay_chips.items():
     style_chip(chip, state["layout"] == k)
    ori_box.setVisibility(
     View.VISIBLE
     if (state["window_count"] == 2 and state["layout"] == "fixed")
     else View.GONE
    )
    for k, chip in ori_chips.items():
     style_chip(chip, state["orientation"] == k)
    ext_box.setVisibility(
     View.VISIBLE if state["window_count"] == 1 else View.GONE
    )
    ext_chip.setText("ON" if state["external_floating"] else "OFF")
    style_chip(ext_chip, state["external_floating"])
   def on_toggle_adv(_v):
    state["advanced_enabled"] = not state["advanced_enabled"]
    refresh_advanced_ui()
   l_adv = _ViewClick(on_toggle_adv)
   keep_refs.append(l_adv)
   adv_toggle_btn.setOnClickListener(l_adv)
   for count, chip in win_chips.items():
    def make_win_click(c):
     def handle(_v):
      state["window_count"] = c
      refresh_advanced_ui()
     return _ViewClick(handle)
    lc = make_win_click(count)
    keep_refs.append(lc)
    chip.setOnClickListener(lc)
   for key, chip in lay_chips.items():
    def make_lay_click(k):
     def handle(_v):
      state["layout"] = k
      refresh_advanced_ui()
     return _ViewClick(handle)
    ll = make_lay_click(key)
    keep_refs.append(ll)
    chip.setOnClickListener(ll)
   for key, chip in ori_chips.items():
    def make_ori_click(k):
     def handle(_v):
      state["orientation"] = k
      refresh_advanced_ui()
     return _ViewClick(handle)
    lo = make_ori_click(key)
    keep_refs.append(lo)
    chip.setOnClickListener(lo)
   def on_toggle_ext(_v):
    state["external_floating"] = not state["external_floating"]
    refresh_advanced_ui()
   l_ext = _ViewClick(on_toggle_ext)
   keep_refs.append(l_ext)
   ext_chip.setOnClickListener(l_ext)
   refresh_advanced_ui()
   row_h = int(36 * dp)
   visible_rows = max(1, int(SELECTOR_VISIBLE_ROWS))
   scroll_box_h = row_h * visible_rows + stroke_px * 2
   search_h = int(34 * dp)
   search_mb = int(5 * dp)
   selected_h = int(30 * dp)
   card_pad = int(5 * dp)
   item_pad_h = int(5 * dp)
   def make_inner_scroll_touch():
    def handle_touch(v, event):
     try:
      parent = v.getParent()
      if parent is not None:
       action = event.getActionMasked()
       if action == MotionEvent.ACTION_DOWN:
        parent.requestDisallowInterceptTouchEvent(True)
       elif action in (MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL):
        parent.requestDisallowInterceptTouchEvent(False)
     except Exception:
      pass
     return False
    t_listener = _ViewTouch(handle_touch)
    keep_refs.append(t_listener)
    return t_listener
   def configure_visible_scrollbar(sv):
    sv.setFillViewport(False)
    sv.setVerticalScrollBarEnabled(True)
    sv.setScrollbarFadingEnabled(False)
    sv.setScrollBarStyle(View.SCROLLBARS_INSIDE_OVERLAY)
    try:
     sv.setScrollBarFadeDuration(0)
    except Exception:
     pass
    sv.setPadding(stroke_px, stroke_px, stroke_px, stroke_px)
    sv.setBackground(make_box("#1E232A", "#3F4754", 3.0))
    sv.setOnTouchListener(make_inner_scroll_touch())
   side_row = LinearLayout(activity)
   side_row.setOrientation(LinearLayout.HORIZONTAL)
   side_row.setBaselineAligned(False)
   side_row_params = LayoutParams(
    LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT
   )
   side_row_params.topMargin = int(12 * dp)
   side_row.setLayoutParams(side_row_params)
   root.addView(side_row)
   res_col = LinearLayout(activity)
   res_col.setOrientation(LinearLayout.VERTICAL)
   res_col_params = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   res_col_params.rightMargin = int(4 * dp)
   res_col.setLayoutParams(res_col_params)
   side_row.addView(res_col)
   res_header = TextView(activity)
   res_header.setText(f"Resolution ({len(res_items)})")
   res_header.setSingleLine(True)
   res_header.setEllipsize(TruncateAt.END)
   res_header.setTextSize(float(12))
   res_header.setTypeface(Typeface.DEFAULT_BOLD)
   res_header.setPadding(int(1 * dp), 0, 0, int(4 * dp))
   res_col.addView(res_header)
   res_card = LinearLayout(activity)
   res_card.setOrientation(LinearLayout.VERTICAL)
   res_card.setPadding(card_pad, card_pad, card_pad, card_pad)
   res_card.setBackground(make_box("#252A32", "#525965", 4.0))
   res_col.addView(
    res_card, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
   )
   res_spacer = TextView(activity)
   res_spacer.setText("Scroll presets below")
   res_spacer.setSingleLine(True)
   res_spacer.setEllipsize(TruncateAt.END)
   res_spacer.setGravity(Gravity.CENTER_VERTICAL)
   res_spacer.setTextSize(float(10.5))
   res_spacer.setTextColor(muted_color)
   res_spacer.setPadding(int(3 * dp), 0, int(3 * dp), 0)
   res_spacer_params = LayoutParams(LayoutParams.MATCH_PARENT, search_h)
   res_spacer_params.bottomMargin = search_mb
   res_card.addView(res_spacer, res_spacer_params)
   res_scroll = ScrollView(activity)
   configure_visible_scrollbar(res_scroll)
   res_card.addView(
    res_scroll, LayoutParams(LayoutParams.MATCH_PARENT, scroll_box_h)
   )
   res_list_box = LinearLayout(activity)
   res_list_box.setOrientation(LinearLayout.VERTICAL)
   res_scroll.addView(res_list_box)
   res_sel_caption = TextView(activity)
   res_sel_caption.setText("SELECTED")
   res_sel_caption.setTextSize(float(8.5))
   res_sel_caption.setTypeface(Typeface.DEFAULT_BOLD)
   res_sel_caption.setTextColor(caption_color)
   res_sel_caption.setPadding(int(1 * dp), int(5 * dp), 0, int(2 * dp))
   res_card.addView(res_sel_caption)
   res_selected_box = TextView(activity)
   res_selected_box.setSingleLine(True)
   res_selected_box.setEllipsize(TruncateAt.END)
   res_selected_box.setGravity(Gravity.CENTER_VERTICAL)
   res_selected_box.setTextSize(float(10))
   res_selected_box.setTypeface(Typeface.DEFAULT_BOLD)
   res_selected_box.setTextColor(Color.WHITE)
   res_selected_box.setPadding(int(6 * dp), 0, int(6 * dp), 0)
   res_selected_box.setBackground(make_box("#0F2547", "#3B82F6", 3.0, 1.2))
   res_selected_box.setText(f"● {state['res_name']}")
   res_card.addView(
    res_selected_box, LayoutParams(LayoutParams.MATCH_PARENT, selected_h)
   )
   res_listeners = []
   res_row_refs = {}
   def style_res_rows():
    cur_key = _resolution_key(
     (state["res_name"], state["res_width"], state["res_height"], state["res_dpr"])
    )
    for r_key, (row_tv, r_name) in res_row_refs.items():
     if r_key == cur_key:
      row_tv.setText(f"● {r_name}")
      row_tv.setBackgroundColor(active_bg)
      row_tv.setTextColor(Color.WHITE)
      row_tv.setTypeface(Typeface.DEFAULT_BOLD)
     else:
      row_tv.setText(f"○ {r_name}")
      row_tv.setBackgroundColor(Color.TRANSPARENT)
      row_tv.setTextColor(item_text_color)
      row_tv.setTypeface(Typeface.DEFAULT)
    res_selected_box.setText(f"● {state['res_name']}")
   def build_res_rows():
    res_list_box.removeAllViews()
    res_listeners.clear()
    res_row_refs.clear()
    for item in res_items:
     r_name, r_w, r_h, r_dpr = item
     r_key = _resolution_key(item)
     row = TextView(activity)
     row.setSingleLine(True)
     row.setEllipsize(TruncateAt.END)
     row.setGravity(Gravity.CENTER_VERTICAL)
     row.setTextSize(float(10.5))
     row.setPadding(item_pad_h, 0, item_pad_h, 0)
     row.setLayoutParams(LayoutParams(LayoutParams.MATCH_PARENT, row_h))
     def make_res_handler(nm, w, h, d):
      def handle_click(_view):
       state["res_name"] = nm
       state["res_width"] = int(w)
       state["res_height"] = int(h)
       state["res_dpr"] = float(d)
       style_res_rows()
      return _ViewClick(handle_click)
     listener = make_res_handler(r_name, r_w, r_h, r_dpr)
     res_listeners.append(listener)
     row.setOnClickListener(listener)
     res_list_box.addView(row)
     res_row_refs[r_key] = (row, r_name)
    style_res_rows()
   build_res_rows()
   def scroll_default_res_into_view():
    try:
     cur_key = _resolution_key(
      (state["res_name"], state["res_width"], state["res_height"], state["res_dpr"])
     )
     entry = res_row_refs.get(cur_key)
     if entry is not None:
      target_tv = entry[0]
      scroll_y = max(0, int(target_tv.getTop()) - row_h)
      res_scroll.scrollTo(0, scroll_y)
    except Exception:
     pass
   r_res_scroll = _Runnable(scroll_default_res_into_view)
   keep_refs.append(r_res_scroll)
   res_scroll.post(r_res_scroll)
   lang_col = LinearLayout(activity)
   lang_col.setOrientation(LinearLayout.VERTICAL)
   lang_col_params = LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0))
   lang_col_params.leftMargin = int(4 * dp)
   lang_col.setLayoutParams(lang_col_params)
   side_row.addView(lang_col)
   lang_header = TextView(activity)
   lang_header.setText(f"Language ({len(lang_items)})")
   lang_header.setSingleLine(True)
   lang_header.setEllipsize(TruncateAt.END)
   lang_header.setTextSize(float(12))
   lang_header.setTypeface(Typeface.DEFAULT_BOLD)
   lang_header.setPadding(int(1 * dp), 0, 0, int(4 * dp))
   lang_col.addView(lang_header)
   lang_card = LinearLayout(activity)
   lang_card.setOrientation(LinearLayout.VERTICAL)
   lang_card.setPadding(card_pad, card_pad, card_pad, card_pad)
   lang_card.setBackground(make_box("#252A32", "#525965", 4.0))
   lang_col.addView(
    lang_card, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
   )
   search_input = EditText(activity)
   search_input.setHint("Search language...")
   search_input.setHintTextColor(muted_color)
   search_input.setTextColor(Color.WHITE)
   search_input.setTextSize(float(11))
   search_input.setSingleLine(True)
   search_input.setInputType(
    InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
   )
   search_input.setGravity(Gravity.CENTER_VERTICAL)
   search_input.setPadding(int(7 * dp), 0, int(7 * dp), 0)
   search_input.setBackground(make_box("#1B2028", "#64748B", 3.0))
   search_params = LayoutParams(LayoutParams.MATCH_PARENT, search_h)
   search_params.bottomMargin = search_mb
   lang_card.addView(search_input, search_params)
   lang_scroll = ScrollView(activity)
   configure_visible_scrollbar(lang_scroll)
   lang_card.addView(
    lang_scroll, LayoutParams(LayoutParams.MATCH_PARENT, scroll_box_h)
   )
   lang_list_box = LinearLayout(activity)
   lang_list_box.setOrientation(LinearLayout.VERTICAL)
   lang_scroll.addView(lang_list_box)
   lang_sel_caption = TextView(activity)
   lang_sel_caption.setText("SELECTED")
   lang_sel_caption.setTextSize(float(8.5))
   lang_sel_caption.setTypeface(Typeface.DEFAULT_BOLD)
   lang_sel_caption.setTextColor(caption_color)
   lang_sel_caption.setPadding(int(1 * dp), int(5 * dp), 0, int(2 * dp))
   lang_card.addView(lang_sel_caption)
   lang_selected_box = TextView(activity)
   lang_selected_box.setSingleLine(True)
   lang_selected_box.setEllipsize(TruncateAt.END)
   lang_selected_box.setGravity(Gravity.CENTER_VERTICAL)
   lang_selected_box.setTextSize(float(10))
   lang_selected_box.setTypeface(Typeface.DEFAULT_BOLD)
   lang_selected_box.setTextColor(Color.WHITE)
   lang_selected_box.setPadding(int(6 * dp), 0, int(6 * dp), 0)
   lang_selected_box.setBackground(make_box("#0F2547", "#3B82F6", 3.0, 1.2))
   lang_selected_box.setText(f"● {state['lang_label']}")
   lang_card.addView(
    lang_selected_box, LayoutParams(LayoutParams.MATCH_PARENT, selected_h)
   )
   lang_listeners = []
   lang_row_refs = {}
   def style_lang_rows():
    cur_code = state["lang_code"].lower()
    for cd_low, (row_tv, lbl) in lang_row_refs.items():
     if cd_low == cur_code:
      row_tv.setText(f"● {lbl}")
      row_tv.setBackgroundColor(active_bg)
      row_tv.setTextColor(Color.WHITE)
      row_tv.setTypeface(Typeface.DEFAULT_BOLD)
     else:
      row_tv.setText(f"○ {lbl}")
      row_tv.setBackgroundColor(Color.TRANSPARENT)
      row_tv.setTextColor(item_text_color)
      row_tv.setTypeface(Typeface.DEFAULT)
    lang_selected_box.setText(f"● {state['lang_label']}")
   def render_languages(query="", reset_scroll=False):
    q = (query or "").strip().lower()
    lang_list_box.removeAllViews()
    lang_listeners.clear()
    lang_row_refs.clear()
    matches = 0
    for label, code in lang_items:
     if q and (q not in label.lower() and q not in code.lower()):
      continue
     matches += 1
     row = TextView(activity)
     row.setSingleLine(True)
     row.setEllipsize(TruncateAt.END)
     row.setGravity(Gravity.CENTER_VERTICAL)
     row.setTextSize(float(10.5))
     row.setPadding(item_pad_h, 0, item_pad_h, 0)
     row.setLayoutParams(LayoutParams(LayoutParams.MATCH_PARENT, row_h))
     def make_handler(lbl, cd):
      def handle_click(_view):
       state["lang_label"] = lbl
       state["lang_code"] = cd
       style_lang_rows()
      return _ViewClick(handle_click)
     listener = make_handler(label, code)
     lang_listeners.append(listener)
     row.setOnClickListener(listener)
     lang_list_box.addView(row)
     lang_row_refs[code.lower()] = (row, label)
    if matches == 0:
     empty_tv = TextView(activity)
     empty_tv.setText("No matching language")
     empty_tv.setTextSize(float(10.5))
     empty_tv.setTextColor(muted_color)
     empty_tv.setGravity(Gravity.CENTER)
     empty_tv.setLayoutParams(LayoutParams(LayoutParams.MATCH_PARENT, row_h))
     lang_list_box.addView(empty_tv)
    style_lang_rows()
    if reset_scroll:
     lang_scroll.scrollTo(0, 0)
   search_watcher = _TextWatcher(lambda text: render_languages(text, reset_scroll=True))
   keep_refs.append(search_watcher)
   search_input.addTextChangedListener(search_watcher)
   render_languages("", reset_scroll=False)
   def scroll_default_lang_into_view():
    try:
     entry = lang_row_refs.get(state["lang_code"].lower())
     if entry is not None:
      target_tv = entry[0]
      scroll_y = max(0, int(target_tv.getTop()) - row_h)
      lang_scroll.scrollTo(0, scroll_y)
    except Exception:
     pass
   r_lang_scroll = _Runnable(scroll_default_lang_into_view)
   keep_refs.append(r_lang_scroll)
   lang_scroll.post(r_lang_scroll)
   def on_start(_dialog, _which):
    state["submitted"] = True


    state["number_enabled"] = bool(number_switch.isChecked())
    state["split_proxy_enabled"] = bool(proxy_switch.isChecked())
    state["wt"] = str(wt_input.getText().toString()).strip() or DEFAULT_WT
   def on_cancel(_dialog, _which):
    state["submitted"] = False
   def on_dismiss(_dialog):
    done.set()
   l_start = _DialogClick(on_start)
   l_cancel = _DialogClick(on_cancel)
   l_dismiss = _DialogDismiss(on_dismiss)
   keep_refs.extend([l_start, l_cancel, l_dismiss])
   builder = AlertDialogBuilder(activity)
   builder.setTitle("Nexa Automation Setup")
   builder.setView(outer_scroll)
   builder.setCancelable(True)
   builder.setPositiveButton("Start", l_start)
   builder.setNegativeButton("Cancel", l_cancel)
   dialog = builder.create()
   dialog.setOnDismissListener(l_dismiss)
   win = dialog.getWindow()
   if win is not None:
    win.setSoftInputMode(
     WindowLayoutParams.SOFT_INPUT_STATE_HIDDEN
     | WindowLayoutParams.SOFT_INPUT_ADJUST_RESIZE
    )
   dialog_ref[0] = dialog
   dialog.show()
  except Exception as exc:
   state["error"] = str(exc)
   done.set()
 ui_runnable = _Runnable(show_dialog)
 keep_refs.append(ui_runnable)
 activity.runOnUiThread(ui_runnable)
 try:
  while not done.is_set():
   done.wait(0.15)
 finally:
  if not done.is_set() and dialog_ref[0] is not None:
   try:
    dismiss_r = _Runnable(lambda: dialog_ref[0].dismiss())
    keep_refs.append(dismiss_r)
    activity.runOnUiThread(dismiss_r)
   except Exception:
    pass
 if state["error"]:
  raise RuntimeError(state["error"])
 return state
def _select_and_apply_w1_on_display(activity, pid, window_index=0):
  if activity is None:
    return
  done = threading.Event()
  keep_refs = []
  def run_on_ui():
    cls = activity.getClass()
    try:
      Class = jclass("java.lang.Class")
      StringCls = Class.forName("java.lang.String")
      is_split = False
      try:
        split_m = cls.getDeclaredMethod("splitWorkspaceEnabled")
        split_m.setAccessible(True)
        is_split = _as_bool(split_m.invoke(activity))
      except Exception:
        pass
      if not is_split:
        try:
          active_f = cls.getDeclaredField("activeProfileId")
          active_f.setAccessible(True)
          old_id = str(active_f.get(activity) or "")
          if old_id and old_id != str(pid):
            sync_m = cls.getDeclaredMethod("syncActiveProfileSession")
            sync_m.setAccessible(True)
            sync_m.invoke(activity)
        except Exception:
          pass
        try:
          ready_m = cls.getDeclaredMethod("ensureSplitProfileReady", StringCls)
          ready_m.setAccessible(True)
          ready_m.invoke(activity, str(pid))
        except Exception:
          pass
      for field_name, val in (
        ("activeProfileId", str(pid)),
        ("selectedWindowIndex", int(window_index)),
      ):
        try:
          f = cls.getDeclaredField(field_name)
          f.setAccessible(True)
          f.set(activity, val)
        except Exception:
          pass
      try:
        NexaProfiles = jclass("com.nexabrowse01.app.NexaProfiles")
        NexaProfiles.setActiveId(activity, str(pid))
      except Exception:
        pass
      if not is_split:
        try:
          session_m = cls.getDeclaredMethod("sessionFor", StringCls)
          session_m.setAccessible(True)
          session = session_m.invoke(activity, str(pid))
          if session is not None:
            s_cls = session.getClass()
            s_tabs = s_cls.getDeclaredField("tabs")
            s_urls = s_cls.getDeclaredField("urls")
            s_cur = s_cls.getDeclaredField("currentTab")
            s_tabs.setAccessible(True)
            s_urls.setAccessible(True)
            s_cur.setAccessible(True)
            tabs_list = s_tabs.get(session)
            urls_list = s_urls.get(session)
            cur_idx = int(s_cur.getInt(session))
            if tabs_list is not None and int(tabs_list.size()) > 0:
              cur_idx = max(0, min(cur_idx, int(tabs_list.size()) - 1))
            a_tabs = cls.getDeclaredField("tabs")
            a_urls = cls.getDeclaredField("tabUrls")
            a_cur = cls.getDeclaredField("currentTab")
            a_tabs.setAccessible(True)
            a_urls.setAccessible(True)
            a_cur.setAccessible(True)
            a_tabs.set(activity, tabs_list)
            a_urls.set(activity, urls_list)
            a_cur.setInt(activity, cur_idx)
        except Exception as exc:
          print(f"Session sync note: {exc}")
        try:
          load_cfg_m = cls.getDeclaredMethod("loadProfileBrowserSettings", StringCls)
          load_cfg_m.setAccessible(True)
          load_cfg_m.invoke(activity, str(pid))
        except Exception:
          pass
        try:
          btn_f = cls.getDeclaredField("profileSelectorButton")
          btn_f.setAccessible(True)
          btn = btn_f.get(activity)
          lbl_m = cls.getDeclaredMethod("profileSelectorLabel", StringCls)
          lbl_m.setAccessible(True)
          if btn is not None:
            btn.setText(str(lbl_m.invoke(activity, str(pid))))
        except Exception:
          pass
        try:
          strip_m = cls.getDeclaredMethod("renderTabStrip")
          strip_m.setAccessible(True)
          strip_m.invoke(activity)
        except Exception:
          pass
      else:
        for method_name in ("updateProfileHeader", "renderSplitWorkspace"):
          try:
            m = cls.getDeclaredMethod(method_name)
            m.setAccessible(True)
            m.invoke(activity)
          except Exception:
            pass
    except Exception as exc:
      print(f"UI W1 apply note: {exc}")
    finally:
      done.set()
  ui_runnable = _Runnable(run_on_ui)
  keep_refs.append(ui_runnable)
  activity.runOnUiThread(ui_runnable)
  done.wait(2.5)
def _extract_session_webview(session, ListCls, WebViewCls):
  if session is None:
    return None
  tabs_field = session.getClass().getDeclaredField("tabs")
  tabs_field.setAccessible(True)
  tabs = tabs_field.get(session)
  cur_field = session.getClass().getDeclaredField("currentTab")
  cur_field.setAccessible(True)
  cur_idx = int(cur_field.getInt(session))
  if tabs is not None and ListCls.isInstance(tabs) and tabs.size() > 0:
    safe_idx = cur_idx if 0 <= cur_idx < tabs.size() else (tabs.size() - 1)
    wv = tabs.get(safe_idx)
    if wv is not None and WebViewCls.isInstance(wv):
      return wv
  return None
def _resolve_slot_webview(activity, slot, total_slots):
  Class = jclass("java.lang.Class")
  Modifier = jclass("java.lang.reflect.Modifier")
  View = jclass("android.view.View")
  ViewGroupCls = Class.forName("android.view.ViewGroup")
  WebViewCls = Class.forName("android.webkit.WebView")
  MapCls = Class.forName("java.util.Map")
  ListCls = Class.forName("java.util.List")
  pid = slot["profile_id"]
  win_idx = int(slot["window"]) - 1
  try:
    sessions_field = activity.getClass().getDeclaredField("profileSessions")
    sessions_field.setAccessible(True)
    sessions = sessions_field.get(activity)
    if sessions is not None and MapCls.isInstance(sessions) and sessions.containsKey(pid):
      wv = _extract_session_webview(sessions.get(pid), ListCls, WebViewCls)
      if wv is not None:
        return wv
  except Exception:
    pass
  try:
    for field in activity.getClass().getDeclaredFields():
      if Modifier.isStatic(field.getModifiers()):
        continue
      try:
        field.setAccessible(True)
        val = field.get(activity)
        if val is not None and MapCls.isInstance(val) and val.containsKey(pid):
          wv = _extract_session_webview(val.get(pid), ListCls, WebViewCls)
          if wv is not None:
            return wv
      except Exception:
        pass
  except Exception:
    pass
  root = activity.getWindow().getDecorView()
  found = []
  def walk(v):
    if v is None:
      return
    if WebViewCls.isInstance(v):
      found.append(v)
      return
    if ViewGroupCls.isInstance(v):
      count = v.getChildCount()
      for i in range(count):
        walk(v.getChildAt(i))
  walk(root)
  if not found:
    return None
  visible_wvs = []
  for wv in found:
    try:
      if wv.getVisibility() == View.VISIBLE and wv.isShown() and wv.getWidth() > 0 and wv.getHeight() > 0:
        visible_wvs.append(wv)
    except Exception:
      pass
  if total_slots > 1 and len(visible_wvs) == total_slots and 0 <= win_idx < len(visible_wvs):
    def pos_key(wv):
      loc = jarray("int")(2)
      wv.getLocationOnScreen(loc)
      return (loc[1] // 40, loc[0] // 40)
    ordered = sorted(visible_wvs, key=pos_key)
    return ordered[win_idx]
  return visible_wvs[0] if visible_wvs else found[0]
def _get_slot_webview_state(activity, slot, total_slots, timeout=2.0):
  done = threading.Event()
  box = {"state": None}
  keep_refs = []
  profile_id = slot["profile_id"]
  def run_on_ui():
    info = {
      "found": False,
      "url": "",
      "progress": 0,
      "attached": False,
      "shown": False,
      "width": 0,
      "height": 0,
      "diagnostic": "",
      "dashboard_over": False,
      "split": False,
      "is_active": False,
    }
    try:
      Class = jclass("java.lang.Class")
      ScrollViewCls = Class.forName("android.widget.ScrollView")
      cls = activity.getClass()
      try:
        split_m = cls.getDeclaredMethod("splitWorkspaceEnabled")
        split_m.setAccessible(True)
        info["split"] = _as_bool(split_m.invoke(activity))
      except Exception:
        pass
      try:
        active_f = cls.getDeclaredField("activeProfileId")
        active_f.setAccessible(True)
        info["is_active"] = str(active_f.get(activity) or "") == str(profile_id)
      except Exception:
        pass
      wv = _resolve_slot_webview(activity, slot, total_slots)
      if wv is not None:
        info["found"] = True
        try:
          info["url"] = str(wv.getUrl() or "")
        except Exception:
          pass
        try:
          info["progress"] = int(wv.getProgress())
        except Exception:
          pass
        try:
          info["attached"] = wv.getParent() is not None
        except Exception:
          pass
        try:
          info["shown"] = bool(wv.isShown())
        except Exception:
          pass
        try:
          info["width"] = int(wv.getWidth())
          info["height"] = int(wv.getHeight())
        except Exception:
          pass
        if not info["split"] and info["is_active"]:
          try:
            content_f = cls.getDeclaredField("content")
            content_f.setAccessible(True)
            content = content_f.get(activity)
            if content is not None:
              idx = int(content.indexOfChild(wv))
              if idx < 0:
                info["attached"] = False
              else:
                count = int(content.getChildCount())
                for i in range(idx + 1, count):
                  if ScrollViewCls.isInstance(content.getChildAt(i)):
                    info["dashboard_over"] = True
                    break
          except Exception:
            pass
        try:
          diag_f = cls.getDeclaredField("browserLoadDiagnostics")
          diag_f.setAccessible(True)
          diag_map = diag_f.get(activity)
          if diag_map is not None:
            val = diag_map.get(wv)
            if val is not None:
              info["diagnostic"] = str(val)
        except Exception:
          pass
    except Exception as exc:
      info["error"] = str(exc)
    finally:
      box["state"] = info
      done.set()
  ui_runnable = _Runnable(run_on_ui)
  keep_refs.append(ui_runnable)
  activity.runOnUiThread(ui_runnable)
  done.wait(timeout)
  return box["state"] or {"found": False, "url": "", "progress": 0}
def _ensure_slot_webview_visible(activity, slot, total_slots, force=False, timeout=2.0):
  done = threading.Event()
  box = {"action": "none"}
  keep_refs = []
  profile_id = slot["profile_id"]
  def run_on_ui():
    try:
      Class = jclass("java.lang.Class")
      StringCls = Class.forName("java.lang.String")
      ScrollViewCls = Class.forName("android.widget.ScrollView")
      cls = activity.getClass()
      is_split = False
      try:
        split_m = cls.getDeclaredMethod("splitWorkspaceEnabled")
        split_m.setAccessible(True)
        is_split = _as_bool(split_m.invoke(activity))
      except Exception:
        pass
      if is_split:
        try:
          m_refresh = cls.getDeclaredMethod(
            "refreshSplitWindowContentForProfile", StringCls
          )
          m_refresh.setAccessible(True)
          m_refresh.invoke(activity, str(profile_id))
          box["action"] = "refreshed_split"
        except Exception as exc:
          box["error"] = str(exc)
        return
      active_id = ""
      try:
        active_f = cls.getDeclaredField("activeProfileId")
        active_f.setAccessible(True)
        active_id = str(active_f.get(activity) or "")
      except Exception:
        pass
      if active_id and active_id != str(profile_id):
        box["action"] = "background_profile"
        return
      wv = _resolve_slot_webview(activity, slot, total_slots)
      if wv is None:
        box["action"] = "no_webview"
        return
      wv_url = ""
      try:
        wv_url = str(wv.getUrl() or "")
      except Exception:
        pass
      if not force and _is_blank_url(wv_url):
        box["action"] = "still_blank"
        return
      needs_attach = force
      if not needs_attach:
        try:
          content_f = cls.getDeclaredField("content")
          content_f.setAccessible(True)
          content = content_f.get(activity)
          if content is not None:
            idx = int(content.indexOfChild(wv))
            if idx < 0:
              needs_attach = True
            else:
              count = int(content.getChildCount())
              for i in range(idx + 1, count):
                if ScrollViewCls.isInstance(content.getChildAt(i)):
                  needs_attach = True
                  break
        except Exception:
          needs_attach = wv.getParent() is None
      if not needs_attach:
        try:
          if not wv.isShown() or int(wv.getWidth()) <= 0 or int(wv.getHeight()) <= 0:
            needs_attach = True
        except Exception:
          pass
      if needs_attach:
        m_show = cls.getDeclaredMethod("showBrowserWebView")
        m_show.setAccessible(True)
        m_show.invoke(activity)
        box["action"] = "attached_webview"
      else:
        box["action"] = "already_visible"
    except Exception as exc:
      box["error"] = str(exc)
    finally:
      done.set()
  ui_runnable = _Runnable(run_on_ui)
  keep_refs.append(ui_runnable)
  activity.runOnUiThread(ui_runnable)
  done.wait(timeout)
  return box
def _fallback_direct_load_slot(activity, slot, total_slots, url, timeout=2.0):
  done = threading.Event()
  box = {"ok": False}
  keep_refs = []
  def run_on_ui():
    try:
      Class = jclass("java.lang.Class")
      WebViewCls = Class.forName("android.webkit.WebView")
      StringCls = Class.forName("java.lang.String")
      cls = activity.getClass()
      try:
        unlocked_f = cls.getDeclaredField("subscriptionUnlocked")
        unlocked_f.setAccessible(True)
        if not _as_bool(unlocked_f.get(activity)):
          box["error"] = "subscription_locked"
          return
      except Exception:
        pass
      wv = _resolve_slot_webview(activity, slot, total_slots)
      if wv is None:
        box["error"] = "no_webview"
        return
      try:
        load_m = cls.getDeclaredMethod("loadUrl", WebViewCls, StringCls)
        load_m.setAccessible(True)
        load_m.invoke(activity, wv, str(url))
      except Exception:
        wv.loadUrl(str(url))
      box["ok"] = True
    except Exception as exc:
      box["error"] = str(exc)
    finally:
      done.set()
  ui_runnable = _Runnable(run_on_ui)
  keep_refs.append(ui_runnable)
  activity.runOnUiThread(ui_runnable)
  done.wait(timeout)
  return box
def _load_link_in_slot(activity, slot, total_slots, link, stop_event):
  pid = slot["profile_id"]
  label = slot["label"]
  p = nexa.profile(pid)
  nav_result = p.open_url(link)
  print(f"[{label}] Loaded request -> {link} | result={nav_result}")
  deadline = time.monotonic() + float(LOAD_START_WAIT_SECONDS)
  started = False
  last_diag = ""
  while time.monotonic() < deadline and not stop_event.is_set():
    st = _get_slot_webview_state(activity, slot, total_slots)
    cur_url = st.get("url", "")
    progress = int(st.get("progress", 0) or 0)
    diag = str(st.get("diagnostic") or "")
    if diag and diag != last_diag:
      print(f"[{label}] Load status: {diag}")
      last_diag = diag
    if not _is_blank_url(cur_url) or progress > 0:
      started = True
      attach_res = _ensure_slot_webview_visible(
        activity, slot, total_slots, force=True
      )
      if attach_res.get("action") in ("attached_webview", "refreshed_split"):
        print(f"[{label}] WebView updated: {attach_res.get('action')}")
      break
    time.sleep(0.25)
  if not started and not stop_event.is_set():
    if str(nav_result).strip() == "{}":
      print(
        f"[{label}] Warning: open_url returned {{}}. Check subscription/bridge access lock."
      )
    print(f"[{label}] Page still blank; retrying load once...")
    fb = _fallback_direct_load_slot(activity, slot, total_slots, link)
    if fb.get("ok"):
      time.sleep(0.4)
      _ensure_slot_webview_visible(activity, slot, total_slots, force=True)
    else:
      print(f"[{label}] Retry note: {fb.get('error', 'unknown')}")
def _eval_js_for_slot(activity, slot, total_slots, js_body, timeout=JS_EVAL_TIMEOUT_SECONDS):
  done = threading.Event()
  box = {"result": None, "error": None}
  keep_refs = []
  def run_on_ui():
    try:
      target_wv = _resolve_slot_webview(activity, slot, total_slots)
      if target_wv is None:
        box["error"] = f"WebView not found for {slot['label']}"
        done.set()
        return
      def on_value(raw):
        try:
          if raw is None:
            box["result"] = None
          else:
            text = str(raw)
            if text == "null" or text == "undefined":
              box["result"] = None
            else:
              parsed = json.loads(text)
              if isinstance(parsed, str):
                try:
                  parsed = json.loads(parsed)
                except Exception:
                  pass
              box["result"] = parsed
        except Exception as exc:
          box["error"] = f"JS result parse error: {exc}"
        finally:
          done.set()
      cb = _ValueCallback(on_value)
      keep_refs.append(cb)
      wrapped = (
        "(function(){try{return JSON.stringify((function(){"
        + js_body
        + "})());}catch(e){return JSON.stringify({error:String(e)});}})();"
      )
      target_wv.evaluateJavascript(wrapped, cb)
    except Exception as exc:
      box["error"] = str(exc)
      done.set()
  ui_runnable = _Runnable(run_on_ui)
  keep_refs.append(ui_runnable)
  activity.runOnUiThread(ui_runnable)
  deadline = time.monotonic() + timeout
  while not done.is_set() and time.monotonic() < deadline:
    done.wait(0.1)
  if not done.is_set():
    return {"error": "JS evaluation timeout"}
  if box["error"]:
    return {"error": box["error"]}
  return box["result"]
def _native_tap_slot_css_coords(activity, slot, total_slots, coords, hold_ms=55, timeout=2.0):
  if activity is None or not isinstance(coords, dict):
    return {"ok": False, "error": "missing_activity_or_coords"}
  done = threading.Event()
  box = {"ok": False, "error": None, "vx": None, "vy": None, "down": False, "up": False}
  keep_refs = []
  def run_on_ui():
    ev_down = None
    try:
      wv = _resolve_slot_webview(activity, slot, total_slots)
      if wv is None:
        box["error"] = f"WebView not found for {slot['label']}"
        done.set()
        return
      wv_w, wv_h = int(wv.getWidth()), int(wv.getHeight())
      if wv_w <= 0 or wv_h <= 0 or not bool(wv.isShown()):
        box["error"] = f"WebView not visible ({wv_w}x{wv_h})"
        done.set()
        return
      vv_w = float(coords.get("vvWidth") or coords.get("innerWidth") or 0.0)
      vv_h = float(coords.get("vvHeight") or coords.get("innerHeight") or 0.0)
      if vv_w <= 0.0 or vv_h <= 0.0:
        box["error"] = f"Invalid viewport ({vv_w}x{vv_h})"
        done.set()
        return
      raw_x, raw_y = coords.get("visX"), coords.get("visY")
      vis_x = float(raw_x if raw_x is not None else coords.get("clientX", -1.0))
      vis_y = float(raw_y if raw_y is not None else coords.get("clientY", -1.0))
      vx, vy = vis_x * (float(wv_w) / vv_w), vis_y * (float(wv_h) / vv_h)
      if vx < 1.0 or vx > (wv_w - 1.0) or vy < 1.0 or vy > (wv_h - 1.0):
        box["error"] = f"Coords out of bounds ({vx:.1f},{vy:.1f} in {wv_w}x{wv_h})"
        done.set()
        return
      box["vx"], box["vy"] = round(vx, 1), round(vy, 1)
      MotionEvent = jclass("android.view.MotionEvent")
      SystemClock = jclass("android.os.SystemClock")
      down_t = int(SystemClock.uptimeMillis())
      ev_down = MotionEvent.obtain(down_t, down_t, MotionEvent.ACTION_DOWN, float(vx), float(vy), 0)
      try:
        ev_down.setSource(0x00001002)
      except Exception:
        pass
      try:
        box["down"] = bool(wv.dispatchTouchEvent(ev_down))
      finally:
        try:
          ev_down.recycle()
        except Exception:
          pass
        ev_down = None
      def send_up():
        ev_up = None
        try:
          up_t = int(SystemClock.uptimeMillis())
          if up_t <= down_t:
            up_t = down_t + max(20, int(hold_ms))
          ev_up = MotionEvent.obtain(down_t, up_t, MotionEvent.ACTION_UP, float(vx), float(vy), 0)
          try:
            ev_up.setSource(0x00001002)
          except Exception:
            pass
          box["up"] = bool(wv.dispatchTouchEvent(ev_up))
          box["ok"] = True
        except Exception as exc_up:
          box["error"] = f"ACTION_UP error: {exc_up}"
        finally:
          if ev_up is not None:
            try:
              ev_up.recycle()
            except Exception:
              pass
          done.set()
      up_r = _Runnable(send_up)
      keep_refs.append(up_r)
      try:
        posted = bool(wv.postDelayed(up_r, max(20, int(hold_ms))))
      except Exception:
        posted = False
      if not posted:
        send_up()
    except Exception as exc:
      if ev_down is not None:
        try:
          ev_down.recycle()
        except Exception:
          pass
      box["error"] = str(exc)
      done.set()
  ui_r = _Runnable(run_on_ui)
  keep_refs.append(ui_r)
  activity.runOnUiThread(ui_r)
  if not done.wait(timeout):
    return {"ok": False, "error": "native_tap_timeout"}
  return box
def _ordered_cookie_pairs(lang_code):
  base = (lang_code or "en").replace("-", "_").split("_")[0].lower()
  ordered = []
  seen = set()
  for pair in COOKIE_WORD_PAIRS.get(base, []):
    if pair not in seen:
      ordered.append([pair[0], pair[1]])
      seen.add(pair)
  for pairs in COOKIE_WORD_PAIRS.values():
    for pair in pairs:
      if pair not in seen:
        ordered.append([pair[0], pair[1]])
        seen.add(pair)
  return ordered
def _ordered_locale_entries(word_map, lang_code):
  base = (lang_code or "en").replace("-", "_").lower()
  base_short = base.split("_")[0]
  ordered = []
  seen = set()
  for k, words in word_map.items():
    kl = k.lower()
    if kl == base or kl == base_short or kl.split("_")[0] == base_short:
      for w in words:
        item = (k, w)
        if item not in seen:
          ordered.append([k, w])
          seen.add(item)
  for k, words in word_map.items():
    for w in words:
      item = (k, w)
      if item not in seen:
        ordered.append([k, w])
        seen.add(item)
  return ordered
def _ordered_loading_hints(lang_code):
  base = (lang_code or "en").replace("-", "_").split("_")[0].lower()
  ordered = []
  seen = set()
  for phrase in LOADING_TEXT_HINTS.get(base, []):
    p = str(phrase).strip().lower()
    if p and p not in seen:
      ordered.append(p)
      seen.add(p)
  for phrases in LOADING_TEXT_HINTS.values():
    for phrase in phrases:
      p = str(phrase).strip().lower()
      if p and p not in seen:
        ordered.append(p)
        seen.add(p)
  return ordered
_JS_COMMON_HELPERS = r"""
const clickableSelector = 'button, [role="button"], input[type="button"], input[type="submit"], a, div[tabindex], span[tabindex]';
const strongTags = { BUTTON: 1, A: 1, INPUT: 1 };
const skipInputTypes = {
hidden: 1, submit: 1, button: 1, checkbox: 1,
radio: 1, file: 1, image: 1, reset: 1, range: 1, color: 1
};
const noBoundaryRe = /[\u3040-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF\u0E00-\u0E7F]/;
let unicodeWordCharRe = null;
let hasUnicodeProp = false;
try {
unicodeWordCharRe = new RegExp('[\\p{L}\\p{N}\\p{M}_]', 'u');
hasUnicodeProp = unicodeWordCharRe.test('a') && unicodeWordCharRe.test('\u0985') && !unicodeWordCharRe.test(' ');
} catch (e) {
unicodeWordCharRe = null;
hasUnicodeProp = false;
}
function isWordChar(ch) {
if (!ch) return false;
if (hasUnicodeProp) {
return unicodeWordCharRe.test(ch);
}
const code = ch.charCodeAt(0);
if (code < 128) return /[A-Za-z0-9_]/.test(ch);
if (code >= 0x2000 && code <= 0x206F) return false;
if (code === 0x00A0 || code === 0x00AB || code === 0x00BB || code === 0x00A1 || code === 0x00BF || code === 0x060C || code === 0x061B || code === 0x061F || code === 0x0964 || code === 0x0965 || (code >= 0x3000 && code <= 0x303F) || (code >= 0xFF01 && code <= 0xFF0F) || (code >= 0xFF1A && code <= 0xFF20)) {
return false;
}
return true;
}
function containsWholePhrase(haystack, needle) {
if (!haystack || !needle) return false;
if (noBoundaryRe.test(needle)) {
return haystack.indexOf(needle) !== -1;
}
let fromIdx = 0;
while (fromIdx <= haystack.length - needle.length) {
const idx = haystack.indexOf(needle, fromIdx);
if (idx === -1) return false;
const prevCh = idx > 0 ? haystack.charAt(idx - 1) : '';
const nextIdx = idx + needle.length;
const nextCh = nextIdx < haystack.length ? haystack.charAt(nextIdx) : '';
if (!isWordChar(prevCh) && !isWordChar(nextCh)) {
return true;
}
fromIdx = idx + 1;
}
return false;
}
function norm(raw) {
let s = raw == null ? '' : String(raw);
if (typeof s.normalize === 'function') s = s.normalize('NFC');
return s.replace(/[\u064B-\u065F\u0670\u06D6-\u06ED]/g, '').replace(/[\u2018\u2019\u02BC\u0060\u00B4]/g, "'").replace(/[\u200B-\u200D\uFEFF]/g, '').replace(/\u00A0/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase();
}
function fold(raw) {
let s = norm(raw).replace(/[\u0640\u0591-\u05C7]/g, '').replace(/\u0131/g, 'i').replace(/i\u0307/g, 'i').replace(/\u0130/g, 'i').replace(/\u00f8/g, 'o').replace(/\u00df/g, 'ss').replace(/[\u0623\u0625\u0622\u0671]/g, '\u0627').replace(/[\u0649\u06cc\u0626]/g, '\u064a').replace(/\u06a9/g, '\u0643').replace(/\u0629/g, '\u0647').replace(/\u0624/g, '\u0648');
if (typeof s.normalize === 'function') s = s.normalize('NFD').replace(/[\u0300-\u036F]/g, '').normalize('NFC');
return s.replace(/\u03c2/g, '\u03c3');
}
function stripBtnDecor(s) {
return String(s || '').replace(/^[\s\u2026.,:;!?\u061f\u2190-\u2199\u2039\u203a\u00ab\u00bb<>]+|[\s\u2026.,:;!?\u061f\u2190-\u2199\u2039\u203a\u00ab\u00bb<>]+$/g, '').trim();
}
function stripRetryIdioms(f) {
return String(f || '').replace(/\u0645\u0631\u0647\s+\u0627\u062e\u0631\u064a/g, ' ').replace(/\u0628\u0627\u0631\s+\u062f\u064a\u06af\u0631/g, ' ');
}
function listVisibleButtons(docs, maxCnt) {
const out = [], seen = {};
for (let d = 0; d < docs.length && out.length < (maxCnt || 8); d++) {
const nodes = docs[d].querySelectorAll(clickableSelector);
for (let i = 0; i < nodes.length && out.length < (maxCnt || 8); i++) {
if (!isVisible(nodes[i], true)) continue;
const t = getLabel(nodes[i]).slice(0, 32);
if (t && !seen[t]) { seen[t] = 1; out.push(t); }
}
}
return out;
}
function collectDocs(rootDoc) {
const docs = [rootDoc];
for (let i = 0; i < docs.length; i++) {
let frames = [];
try { frames = docs[i].querySelectorAll('iframe, frame'); } catch (e) {}
for (let j = 0; j < frames.length; j++) {
try {
const child = frames[j].contentDocument;
if (child && docs.indexOf(child) === -1) {
docs.push(child);
}
} catch (e) {}
}
}
return docs;
}
function isVisible(el, allowDisabled) {
if (!el) return false;
if (!allowDisabled) {
if (el.disabled) return false;
const ariaDisabled = String(el.getAttribute('aria-disabled') || '').toLowerCase();
if (ariaDisabled === 'true') return false;
}
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
const style = win.getComputedStyle(el);
if (!style || style.display === 'none' || style.visibility === 'hidden' || style.visibility === 'collapse') {
return false;
}
if ((!allowDisabled && style.pointerEvents === 'none') || parseFloat(style.opacity || '1') === 0) {
return false;
}
const r = el.getBoundingClientRect();
return r.width > 10 && r.height > 10 && r.height <= 160;
}
function isInputVisible(el) {
if (!el || el.disabled || el.readOnly) return false;
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
const style = win.getComputedStyle(el);
if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {
return false;
}
const r = el.getBoundingClientRect();
return r.width > 10 && r.height > 10;
}
function getLabel(el) {
return (el.innerText || el.textContent || el.value || (el.getAttribute && (el.getAttribute('aria-label') || el.getAttribute('title'))) || '').replace(/\s+/g, ' ').trim();
}
function getInputValue(el) {
return el.isContentEditable
? String(el.innerText || el.textContent || '')
: String(el.value || '');
}
function setNativeValue(el, val) {
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
try {
el.scrollIntoView({ block: 'center', inline: 'center' });
} catch (e) {
try { el.scrollIntoView(true); } catch (e2) {}
}
try { el.focus(); } catch (e) {}
if (el.isContentEditable) {
el.innerText = val;
} else {
const proto = (el.tagName || '').toUpperCase() === 'TEXTAREA'
? win.HTMLTextAreaElement.prototype
: win.HTMLInputElement.prototype;
const desc = Object.getOwnPropertyDescriptor(proto, 'value');
if (desc && desc.set) {
desc.set.call(el, val);
} else {
el.value = val;
}
}
el.dispatchEvent(new win.Event('input', { bubbles: true }));
el.dispatchEvent(new win.Event('change', { bubbles: true }));
try { el.blur(); } catch (e) {}
}
function fireRealClick(el) {
try {
el.scrollIntoView({ block: 'center', inline: 'center' });
} catch (e) {
try { el.scrollIntoView(true); } catch (e2) {}
}
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
const r = el.getBoundingClientRect();
const cx = r.left + r.width / 2;
const cy = r.top + r.height / 2;
const topEl = doc.elementFromPoint(cx, cy) || el;
const targets = (topEl !== el && el.contains(topEl)) ? [topEl, el] : [el];
for (let i = 0; i < targets.length; i++) {
const t = targets[i];
try {
t.dispatchEvent(new win.PointerEvent('pointerdown', {
bubbles: true, cancelable: true, view: win,
clientX: cx, clientY: cy, pointerType: 'touch'
}));
} catch (e) {}
try {
t.dispatchEvent(new win.MouseEvent('mousedown', {
bubbles: true, cancelable: true, view: win,
clientX: cx, clientY: cy
}));
} catch (e) {}
try {
t.dispatchEvent(new win.PointerEvent('pointerup', {
bubbles: true, cancelable: true, view: win,
clientX: cx, clientY: cy, pointerType: 'touch'
}));
} catch (e) {}
try {
t.dispatchEvent(new win.MouseEvent('mouseup', {
bubbles: true, cancelable: true, view: win,
clientX: cx, clientY: cy
}));
} catch (e) {}
try {
t.click();
} catch (e) {}
}
try {
if (typeof el.focus === 'function') el.focus();
} catch (e) {}
}
function findCookieButton(docs, cookiePairs) {
for (let p = 0; p < cookiePairs.length; p++) {
const w1 = norm(cookiePairs[p][0]);
const w2 = norm(cookiePairs[p][1]);
let best = null;
let bestLen = 99999;
for (let d = 0; d < docs.length; d++) {
const candidates = docs[d].querySelectorAll(clickableSelector);
for (let i = 0; i < candidates.length; i++) {
const el = candidates[i];
if (!isVisible(el, false)) continue;
const raw = getLabel(el);
if (!raw || raw.length > 90) continue;
const low = norm(raw);
if (low.indexOf(w1) !== -1 && low.indexOf(w2) !== -1) {
if (raw.length < bestLen) {
best = el;
bestLen = raw.length;
}
}
}
}
if (best) {
const target = best.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || best;
return {
el: target,
text: getLabel(target) || getLabel(best),
pair: cookiePairs[p],
tag: target.tagName
};
}
}
return null;
}
function collectEditableInputs(docs) {
const list = [];
for (let d = 0; d < docs.length; d++) {
const inputs = docs[d].querySelectorAll(
'input, textarea, [contenteditable="true"], [contenteditable=""]'
);
for (let i = 0; i < inputs.length; i++) {
const inp = inputs[i];
if (!isInputVisible(inp)) continue;
if ((inp.tagName || '').toUpperCase() === 'INPUT') {
const tp = (inp.getAttribute('type') || 'text').toLowerCase();
if (skipInputTypes[tp]) continue;
}
list.push(inp);
}
}
return list;
}
function findContinueButton(docs, continueEntries, allowDisabled) {
for (let c = 0; c < continueEntries.length; c++) {
const lang = continueEntries[c][0], word = norm(continueEntries[c][1]), fWord = fold(continueEntries[c][1]);
if (!word) continue;
let best = null, bestIsStrong = false, bestArea = Infinity;
for (let d = 0; d < docs.length; d++) {
const candidates = docs[d].querySelectorAll(clickableSelector);
for (let i = 0; i < candidates.length; i++) {
const el = candidates[i];
if (!isVisible(el, allowDisabled)) continue;
const raw = getLabel(el);
if (!raw || raw.length > 50) continue;
const nRaw = stripBtnDecor(norm(raw)), fRaw = stripBtnDecor(fold(raw));
if (nRaw !== word && fRaw !== fWord) continue;
const isStrong = Boolean(strongTags[(el.tagName || '').toUpperCase()] || (el.getAttribute('role') || '').toLowerCase() === 'button');
const r = el.getBoundingClientRect(), area = r.width * r.height;
if (!best || (isStrong && !bestIsStrong) || (isStrong === bestIsStrong && area < bestArea)) { best = el; bestIsStrong = isStrong; bestArea = area; }
}
}
if (best) {
const target = best.closest('button, [role="button"], input[type="submit"], input[type="button"], a') || best;
if (!isVisible(target, allowDisabled)) continue;
return { el: target, lang: lang, text: getLabel(target) || getLabel(best), tag: target.tagName };
}
}
return null;
}
function findBranch1Button(docs, branchEntries) {
for (let b = 0; b < branchEntries.length; b++) {
const lang = branchEntries[b][0], rawWord = branchEntries[b][1], word = norm(rawWord), fWord = fold(rawWord);
if (!word) continue;
let best = null, bestLen = Infinity, bestIsStrong = false, bestArea = Infinity;
for (let d = 0; d < docs.length; d++) {
const candidates = docs[d].querySelectorAll(clickableSelector);
for (let i = 0; i < candidates.length; i++) {
const el = candidates[i];
if (!isVisible(el, false)) continue;
const raw = getLabel(el);
if (!raw || raw.length > 90) continue;
const low = norm(raw), fClean = stripRetryIdioms(fold(raw));
if (!containsWholePhrase(stripRetryIdioms(low), word) && !containsWholePhrase(fClean, fWord)) continue;
const isStrong = Boolean(strongTags[(el.tagName || '').toUpperCase()] || (el.getAttribute('role') || '').toLowerCase() === 'button');
const r = el.getBoundingClientRect(), area = r.width * r.height;
if (!best || low.length < bestLen || (low.length === bestLen && isStrong && !bestIsStrong) || (low.length === bestLen && isStrong === bestIsStrong && area < bestArea)) {
best = el; bestLen = low.length; bestIsStrong = isStrong; bestArea = area;
}
}
}
if (best) {
const target = best.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || best;
if (!isVisible(target, false)) continue;
return { el: target, lang: lang, word: rawWord, text: getLabel(target) || getLabel(best), tag: target.tagName };
}
}
return null;
}
function pickBestInputAboveContinue(inputs, continueInfo) {
if (!inputs.length) return null;
if (!continueInfo || !continueInfo.el) return inputs[0];
const btnRect = continueInfo.el.getBoundingClientRect();
let bestInput = null;
let bestDist = Infinity;
for (let i = 0; i < inputs.length; i++) {
const inp = inputs[i];
if (inp.ownerDocument !== continueInfo.el.ownerDocument) continue;
const r = inp.getBoundingClientRect();
if (r.bottom <= btnRect.top + 35) {
const dist = Math.abs(btnRect.top - r.bottom);
if (dist < bestDist) {
bestDist = dist;
bestInput = inp;
}
}
}
return bestInput || inputs[0];
}
function isRadioVisualVisible(el) {
if (!el) return false;
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
const style = win.getComputedStyle(el);
if (!style || style.display === 'none' || style.visibility === 'hidden' || style.visibility === 'collapse') {
return false;
}
if (parseFloat(style.opacity || '1') === 0) {
return false;
}
const r = el.getBoundingClientRect();
return r.width > 10 && r.height > 10 && r.height <= 260;
}
function isRadioDisabled(ctrl, clickEl) {
if (!ctrl) return true;
if (ctrl.disabled) return true;
if (String(ctrl.getAttribute('aria-disabled') || '').toLowerCase() === 'true') return true;
if (clickEl && clickEl !== ctrl) {
if (clickEl.disabled) return true;
if (String(clickEl.getAttribute('aria-disabled') || '').toLowerCase() === 'true') return true;
}
return false;
}
function getRadioSelectionState(ctrl, clickEl) {
if (!ctrl) return { known: false, selected: false };
if ((ctrl.tagName || '').toUpperCase() === 'INPUT' && (ctrl.getAttribute('type') || '').toLowerCase() === 'radio') {
return { known: true, selected: Boolean(ctrl.checked) };
}
const ctrlAria = ctrl.getAttribute ? ctrl.getAttribute('aria-checked') : null;
if (ctrlAria !== null && ctrlAria !== '') {
return { known: true, selected: String(ctrlAria).toLowerCase() === 'true' };
}
if (clickEl && clickEl !== ctrl && clickEl.getAttribute) {
const clickAria = clickEl.getAttribute('aria-checked');
if (clickAria !== null && clickAria !== '') {
return { known: true, selected: String(clickAria).toLowerCase() === 'true' };
}
}
if (clickEl && clickEl.querySelector) {
const subInput = clickEl.querySelector('input[type="radio"]');
if (subInput) {
return { known: true, selected: Boolean(subInput.checked) };
}
const subAria = clickEl.querySelector('[aria-checked]');
if (subAria) {
const sv = subAria.getAttribute('aria-checked');
if (sv !== null && sv !== '') {
return { known: true, selected: String(sv).toLowerCase() === 'true' };
}
}
}
return { known: false, selected: false };
}
function findRadioVisualTarget(el, kind) {
const doc = el.ownerDocument || document;
if (kind === 'native') {
const wrapLabel = el.closest ? el.closest('label') : null;
if (wrapLabel && isRadioVisualVisible(wrapLabel)) {
return wrapLabel;
}
const elId = el.getAttribute ? el.getAttribute('id') : '';
if (elId && doc.querySelectorAll) {
const labels = doc.querySelectorAll('label[for]');
for (let i = 0; i < labels.length; i++) {
if (labels[i].getAttribute('for') === elId && isRadioVisualVisible(labels[i])) {
return labels[i];
}
}
}
const roleAncestor = el.closest ? el.closest('[role="radio"]') : null;
if (roleAncestor && isRadioVisualVisible(roleAncestor)) {
return roleAncestor;
}
let cur = el.parentElement;
let bestParent = null;
for (let depth = 0; depth < 4 && cur; depth++) {
const radiosInside = cur.querySelectorAll ? cur.querySelectorAll('input[type="radio"]') : [];
if (radiosInside.length > 1) break;
if (isRadioVisualVisible(cur)) {
bestParent = cur;
const r = cur.getBoundingClientRect();
if (r.width >= 120 && r.height >= 32) {
return cur;
}
}
cur = cur.parentElement;
}
if (bestParent) return bestParent;
if (isRadioVisualVisible(el)) return el;
return null;
}
if (isRadioVisualVisible(el)) {
return el;
}
let cur = el.parentElement;
for (let depth = 0; depth < 2 && cur; depth++) {
const matches = cur.querySelectorAll ? cur.querySelectorAll(kind === 'role' ? '[role="radio"]' : '[aria-checked]') : [];
if (matches.length > 1) break;
if (isRadioVisualVisible(cur)) return cur;
cur = cur.parentElement;
}
return null;
}
function collectRadioOptions(docs, continueInfo) {
const searchDocs = [];
if (continueInfo && continueInfo.el && continueInfo.el.ownerDocument) {
searchDocs.push(continueInfo.el.ownerDocument);
for (let i = 0; i < docs.length; i++) {
if (docs[i] !== continueInfo.el.ownerDocument) {
searchDocs.push(docs[i]);
}
}
} else {
for (let i = 0; i < docs.length; i++) searchDocs.push(docs[i]);
}
function gatherFromDoc(doc, selector, kind) {
const raw = doc.querySelectorAll(selector);
const items = [];
for (let i = 0; i < raw.length; i++) {
const ctrl = raw[i];
if (kind === 'aria') {
const role = String(ctrl.getAttribute('role') || '').toLowerCase();
if (role === 'checkbox' || role === 'switch' || role === 'menuitemcheckbox' || role === 'treeitem') {
continue;
}
const tag = (ctrl.tagName || '').toUpperCase();
if (tag === 'INPUT') {
const tp = String(ctrl.getAttribute('type') || '').toLowerCase();
if (tp === 'checkbox') continue;
}
}
if (kind === 'role' || kind === 'aria') {
const childSel = kind === 'role' ? '[role="radio"]' : '[aria-checked]';
const nested = ctrl.querySelectorAll ? ctrl.querySelectorAll(childSel) : [];
if (nested.length > 0) {
if (nested.length > 1) continue;
}
const parentMatch = ctrl.parentElement && ctrl.parentElement.closest ? ctrl.parentElement.closest(childSel) : null;
if (parentMatch) {
const pNested = parentMatch.querySelectorAll ? parentMatch.querySelectorAll(childSel) : [];
if (pNested.length === 1 && isRadioVisualVisible(parentMatch)) {
continue;
}
}
}
const clickEl = findRadioVisualTarget(ctrl, kind);
if (!clickEl) continue;
if (isRadioDisabled(ctrl, clickEl)) continue;
const r = clickEl.getBoundingClientRect();
items.push({
ctrl: ctrl,
clickEl: clickEl,
rect: r,
centerY: r.top + r.height / 2,
centerX: r.left + r.width / 2,
kind: kind,
label: (getLabel(clickEl) || getLabel(ctrl)).slice(0, 80)
});
}
let filtered = items;
if (continueInfo && continueInfo.el && continueInfo.el.ownerDocument === doc) {
const btnTop = continueInfo.el.getBoundingClientRect().top;
const above = items.filter(function (it) {
return it.rect.bottom <= btnTop + 45;
});
if (above.length >= 2) {
filtered = above;
}
}
const deduped = [];
for (let i = 0; i < filtered.length; i++) {
const cur = filtered[i];
let dup = false;
for (let j = 0; j < deduped.length; j++) {
const prev = deduped[j];
if (Math.abs(cur.centerY - prev.centerY) <= 12 && Math.abs(cur.centerX - prev.centerX) <= 120) {
dup = true;
break;
}
}
if (!dup) deduped.push(cur);
}
deduped.sort(function (a, b) {
if (Math.abs(a.centerY - b.centerY) > 6) {
return a.centerY - b.centerY;
}
return a.rect.left - b.rect.left;
});
return deduped;
}
const passes = [
{ sel: 'input[type="radio"]', kind: 'native' },
{ sel: '[role="radio"]', kind: 'role' },
{ sel: '[aria-checked]', kind: 'aria' }
];
for (let p = 0; p < passes.length; p++) {
for (let d = 0; d < searchDocs.length; d++) {
const found = gatherFromDoc(searchDocs[d], passes[p].sel, passes[p].kind);
if (found.length >= 2) {
return found;
}
}
}
return [];
}
function selectRadioOption(opt) {
const doc = opt.clickEl.ownerDocument || document;
const win = doc.defaultView || window;
fireRealClick(opt.clickEl);
let state = getRadioSelectionState(opt.ctrl, opt.clickEl);
if (state.known && !state.selected && opt.ctrl && opt.ctrl !== opt.clickEl) {
fireRealClick(opt.ctrl);
state = getRadioSelectionState(opt.ctrl, opt.clickEl);
}
if (
state.known &&
!state.selected &&
opt.ctrl &&
(opt.ctrl.tagName || '').toUpperCase() === 'INPUT' &&
(opt.ctrl.getAttribute('type') || '').toLowerCase() === 'radio'
) {
try {
const desc = Object.getOwnPropertyDescriptor(win.HTMLInputElement.prototype, 'checked');
if (desc && desc.set) {
desc.set.call(opt.ctrl, true);
} else {
opt.ctrl.checked = true;
}
opt.ctrl.dispatchEvent(new win.Event('input', { bubbles: true }));
opt.ctrl.dispatchEvent(new win.Event('change', { bubbles: true }));
} catch (e) {}
state = getRadioSelectionState(opt.ctrl, opt.clickEl);
}
return state;
}
function detectLoadingIndicator(allDocs) {
const busySel = '[aria-busy="true"], [role="progressbar"], progress, [data-loading="true"], [class*="spinner"], [class*="loader"], [class*="loading"], [class*="preloader"], [class*="throbber"], [id*="spinner"], [id*="loader"], [id*="loading"]';
const tokenRe = /(?:^|[\s_-])(spinner|loader|loading|preloader|progressbar|throbber)(?:$|[\s_-])/i;
const inactiveRe = /(?:^|[\s_-])(hidden|loaded|complete|done|inactive|finished|not-loading|sr-only|visually-hidden)(?:$|[\s_-])/i;
for (let d = 0; d < allDocs.length; d++) {
let nodes = [];
try { nodes = allDocs[d].querySelectorAll(busySel); } catch (e) {}
for (let i = 0; i < nodes.length; i++) {
const el = nodes[i];
if (!el) continue;
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
const style = win.getComputedStyle(el);
if (!style || style.display === 'none' || style.visibility === 'hidden' || style.visibility === 'collapse') {
continue;
}
if (parseFloat(style.opacity || '1') === 0) continue;
const r = el.getBoundingClientRect();
if (r.width < 6 || r.height < 6) continue;
const attrBusy = String((el.getAttribute && el.getAttribute('aria-busy')) || '').toLowerCase() === 'true';
if (attrBusy) return 'aria_busy';
const dataLoading = String((el.getAttribute && el.getAttribute('data-loading')) || '').toLowerCase() === 'true';
if (dataLoading) return 'data_loading';
const role = String((el.getAttribute && el.getAttribute('role')) || '').toLowerCase();
if (role === 'progressbar' || (el.tagName || '').toUpperCase() === 'PROGRESS') return 'progressbar';
const rawCls = el.className && typeof el.className === 'object' && typeof el.className.baseVal === 'string'
? el.className.baseVal
: String(el.className || '');
const rawId = String(el.id || '');
const combined = rawCls + ' ' + rawId;
if (tokenRe.test(combined) && !inactiveRe.test(combined)) {
return 'spinner';
}
}
}
return '';
}
function isElementTopmost(el) {
const doc = el.ownerDocument || document;
if (typeof doc.elementFromPoint !== 'function') return true;
try {
const r = el.getBoundingClientRect();
const cx = r.left + r.width / 2;
const cy = r.top + r.height / 2;
const win = doc.defaultView || window;
if (cx < 0 || cy < 0) return false;
if (win && win.innerWidth && cx > win.innerWidth) return false;
if (win && win.innerHeight && cy > win.innerHeight) return false;
const topEl = doc.elementFromPoint(cx, cy);
if (!topEl) return false;
return (
topEl === el ||
Boolean(el.contains && el.contains(topEl)) ||
Boolean(topEl.contains && topEl.contains(el))
);
} catch (e) {
return true;
}
}
function getModalRank(el) {
if (!el) return 0;
try {
if (el.closest && el.closest('[role="dialog"], [role="alertdialog"], [aria-modal="true"], dialog')) {
return 2;
}
} catch (e) {}
const doc = el.ownerDocument || document;
const win = doc.defaultView || window;
let cur = el;
for (let depth = 0; depth < 8 && cur && cur !== doc.body && cur !== doc.documentElement; depth++) {
try {
const st = win.getComputedStyle(cur);
if (st && st.position === 'fixed') {
return 1;
}
} catch (e) {}
cur = cur.parentElement;
}
return 0;
}
function matchesCookiePair(lowText, cookiePairs) {
if (!lowText || !cookiePairs) return false;
for (let p = 0; p < cookiePairs.length; p++) {
const w1 = norm(cookiePairs[p][0]);
const w2 = norm(cookiePairs[p][1]);
if (w1 && w2 && lowText.indexOf(w1) !== -1 && lowText.indexOf(w2) !== -1) {
return true;
}
}
return false;
}
function matchesContinueExact(lowText, continueEntries) {
if (!lowText || !continueEntries) return false;
const nClean = stripBtnDecor(lowText), fClean = stripBtnDecor(fold(lowText));
for (let c = 0; c < continueEntries.length; c++) {
const w = norm(continueEntries[c][1]), fw = fold(continueEntries[c][1]);
if (w && (nClean === w || fClean === fw)) return true;
}
return false;
}
function matchesAnyPhrase(lowText, entries, isBranch) {
if (!lowText || !entries) return false;
const nT = isBranch ? stripRetryIdioms(lowText) : lowText;
const fT = isBranch ? stripRetryIdioms(fold(lowText)) : fold(lowText);
for (let i = 0; i < entries.length; i++) {
const w = norm(entries[i][1]), fw = fold(entries[i][1]);
if (w && (containsWholePhrase(nT, w) || containsWholePhrase(fT, fw))) return true;
}
return false;
}
function isBetterPopupButton(cand, best) {
if (!best) return true;
if (cand.topmost !== best.topmost) return cand.topmost;
if (cand.modalRank !== best.modalRank) return cand.modalRank > best.modalRank;
if (cand.isExact !== best.isExact) return cand.isExact;
if (cand.isStrong !== best.isStrong) return cand.isStrong;
if (cand.len !== best.len) return cand.len < best.len;
if (cand.area !== best.area) return cand.area < best.area;
return cand.entryIdx < best.entryIdx;
}
function findTryButton(docs, tryEntries, branchEntries, continueEntries, cookiePairs) {
let best = null;
for (let d = 0; d < docs.length; d++) {
const candidates = docs[d].querySelectorAll(clickableSelector);
for (let i = 0; i < candidates.length; i++) {
const el = candidates[i];
if (!isVisible(el, false)) continue;
const raw = getLabel(el);
if (!raw || raw.length > 65) continue;
const low = norm(raw), fLow = fold(raw);
if (!low || matchesCookiePair(low, cookiePairs) || matchesContinueExact(low, continueEntries) || matchesAnyPhrase(low, branchEntries, true)) continue;
const target = el.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || el;
if (!isVisible(target, false)) continue;
const tRaw = getLabel(target) || raw, tLow = norm(tRaw), ftLow = fold(tRaw);
if (!tLow || tLow.length > 65 || matchesCookiePair(tLow, cookiePairs) || matchesContinueExact(tLow, continueEntries) || matchesAnyPhrase(tLow, branchEntries, true)) continue;
for (let t = 0; t < tryEntries.length; t++) {
const lang = tryEntries[t][0], rawWord = tryEntries[t][1], word = norm(rawWord), fWord = fold(rawWord);
if (!word) continue;
if (noBoundaryRe.test(word) && word.length === 1 && tLow.length > 6) continue;
if (!containsWholePhrase(low, word) && !containsWholePhrase(fLow, fWord) && !containsWholePhrase(tLow, word) && !containsWholePhrase(ftLow, fWord)) continue;
const r = target.getBoundingClientRect();
const cand = {
el: target, lang: lang, word: rawWord, text: tRaw, tag: target.tagName,
topmost: isElementTopmost(target), modalRank: getModalRank(target),
isExact: (low === word || tLow === word || fLow === fWord || ftLow === fWord),
isStrong: Boolean(strongTags[(target.tagName || '').toUpperCase()] || (target.getAttribute('role') || '').toLowerCase() === 'button'),
len: tLow.length, area: r.width * r.height, entryIdx: t
};
if (isBetterPopupButton(cand, best)) best = cand;
break;
}
}
}
if (!best) {
for (let d = 0; d < docs.length; d++) {
const nodes = docs[d].querySelectorAll('div, span, p, li');
for (let i = 0; i < nodes.length; i++) {
const el = nodes[i];
if (el.children && el.children.length > 0) continue;
if (!isVisible(el, false)) continue;
const mRank = getModalRank(el);
if (mRank < 1) continue;
const raw = getLabel(el);
if (!raw || raw.length > 40) continue;
const nClean = stripBtnDecor(norm(raw)), fClean = stripBtnDecor(fold(raw));
if (!nClean || matchesCookiePair(nClean, cookiePairs) || matchesContinueExact(nClean, continueEntries) || matchesAnyPhrase(nClean, branchEntries, true)) continue;
for (let t = 0; t < tryEntries.length; t++) {
const lang = tryEntries[t][0], rawWord = tryEntries[t][1], word = norm(rawWord), fWord = fold(rawWord);
if (!word || (nClean !== word && fClean !== fWord)) continue;
const r = el.getBoundingClientRect();
const cand = { el: el, lang: lang, word: rawWord, text: raw, tag: el.tagName, topmost: isElementTopmost(el), modalRank: mRank, isExact: true, isStrong: false, len: nClean.length, area: r.width * r.height, entryIdx: t };
if (isBetterPopupButton(cand, best)) best = cand;
break;
}
}
}
}
return best;
}
function findReceiveButton(docs, receiveEntries, continueEntries, cookiePairs) {
let best = null;
for (let d = 0; d < docs.length; d++) {
const candidates = docs[d].querySelectorAll(clickableSelector);
for (let i = 0; i < candidates.length; i++) {
const el = candidates[i];
if (!isVisible(el, false)) continue;
const raw = getLabel(el);
if (!raw || raw.length > 90) continue;
const low = norm(raw), fLow = fold(raw);
if (!low || matchesCookiePair(low, cookiePairs) || matchesContinueExact(low, continueEntries)) continue;
const target = el.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || el;
if (!isVisible(target, false)) continue;
const tRaw = getLabel(target) || raw, tLow = norm(tRaw), ftLow = fold(tRaw);
if (!tLow || tLow.length > 90 || matchesCookiePair(tLow, cookiePairs) || matchesContinueExact(tLow, continueEntries)) continue;
for (let k = 0; k < receiveEntries.length; k++) {
const lang = receiveEntries[k][0], rawWord = receiveEntries[k][1], word = norm(rawWord), fWord = fold(rawWord);
if (!word) continue;
if (!containsWholePhrase(low, word) && !containsWholePhrase(fLow, fWord) && !containsWholePhrase(tLow, word) && !containsWholePhrase(ftLow, fWord)) continue;
const r = target.getBoundingClientRect();
const cand = {
el: target, lang: lang, word: rawWord, text: tRaw, tag: target.tagName,
topmost: isElementTopmost(target), modalRank: 0,
isExact: (low === word || tLow === word || fLow === fWord || ftLow === fWord),
isStrong: Boolean(strongTags[(target.tagName || '').toUpperCase()] || (target.getAttribute('role') || '').toLowerCase() === 'button'),
len: tLow.length, area: r.width * r.height, entryIdx: k
};
if (isBetterPopupButton(cand, best)) best = cand;
break;
}
}
}
return best;
}
function scrollInstantIntoView(el) {
if (!el || typeof el.scrollIntoView !== 'function') return;
try { el.scrollIntoView({ behavior: 'instant', block: 'center', inline: 'center' }); }
catch (e) { try { el.scrollIntoView({ block: 'center', inline: 'center' }); } catch (e2) { try { el.scrollIntoView(true); } catch (e3) {} } }
}
function getViewportCoords(el, xRatio) {
if (!el) return null;
let win = (el.ownerDocument || document).defaultView || window;
const r = el.getBoundingClientRect();
const xr = (typeof xRatio === 'number' && isFinite(xRatio) && xRatio > 0 && xRatio < 1) ? xRatio : 0.5;
let cx = r.left + r.width * xr, cy = r.top + r.height / 2;
for (let g = 0; win && win !== window && g < 10; g++) {
let fe = null;
try { fe = win.frameElement; } catch (e) { return null; }
if (!fe) return null;
const fr = fe.getBoundingClientRect();
const pWin = (fe.ownerDocument || document).defaultView || window;
let bl = 0, bt = 0, br = 0, bb = 0, pl = 0, pt = 0, pr = 0, pb = 0;
try {
const s = pWin.getComputedStyle(fe);
if (s) {
bl = +s.borderLeftWidth || 0; bt = +s.borderTopWidth || 0;
br = +s.borderRightWidth || 0; bb = +s.borderBottomWidth || 0;
pl = +s.paddingLeft || 0; pt = +s.paddingTop || 0;
pr = +s.paddingRight || 0; pb = +s.paddingBottom || 0;
}
} catch (e) {}
const cw = Math.max(0, fr.width - bl - br - pl - pr);
const ch = Math.max(0, fr.height - bt - bb - pt - pb);
cx = fr.left + bl + pl + cx * (win.innerWidth > 0 && cw > 0 ? cw / win.innerWidth : 1);
cy = fr.top + bt + pt + cy * (win.innerHeight > 0 && ch > 0 ? ch / win.innerHeight : 1);
win = pWin;
}
const vv = window.visualViewport;
const vvW = vv ? (+vv.width || +window.innerWidth || 0) : (+window.innerWidth || 0);
const vvH = vv ? (+vv.height || +window.innerHeight || 0) : (+window.innerHeight || 0);
const visX = cx - (vv ? (+vv.offsetLeft || 0) : 0);
const visY = cy - (vv ? (+vv.offsetTop || 0) : 0);
return {
clientX: cx, clientY: cy, visX: visX, visY: visY,
vvWidth: vvW, vvHeight: vvH,
innerWidth: +window.innerWidth || 0, innerHeight: +window.innerHeight || 0,
inView: (visX >= 2 && visX <= vvW - 2 && visY >= 2 && visY <= vvH - 2)
};
}
function fireSingleClick(el) {
if (!el) return { clicked: false, targetTag: '' };
const pre = getViewportCoords(el);
if (!pre || !pre.inView) scrollInstantIntoView(el);
const doc = el.ownerDocument || document, win = doc.defaultView || window;
const r = el.getBoundingClientRect();
const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
const topEl = typeof doc.elementFromPoint === 'function' ? doc.elementFromPoint(cx, cy) : null;
const t = (topEl && el.contains && el.contains(topEl)) ? topEl : el;
const emitTouch = function (type, end) {
if (typeof win.Touch !== 'function' || typeof win.TouchEvent !== 'function') return false;
try {
const to = new win.Touch({
identifier: Date.now() & 0x7fffffff, target: t,
clientX: cx, clientY: cy,
pageX: cx + (+win.scrollX || 0), pageY: cy + (+win.scrollY || 0),
screenX: cx, screenY: cy, radiusX: 4, radiusY: 4, force: end ? 0 : 1
});
const ev = new win.TouchEvent(type, {
bubbles: true, cancelable: true, view: win,
touches: end ? [] : [to], targetTouches: end ? [] : [to], changedTouches: [to]
});
return !t.dispatchEvent(ev);
} catch (e) { return false; }
};
try { if (typeof win.PointerEvent === 'function') t.dispatchEvent(new win.PointerEvent('pointerdown', { bubbles: true, cancelable: true, view: win, clientX: cx, clientY: cy, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1 })); } catch (e) {}
let tc = emitTouch('touchstart', false);
try { if (typeof win.PointerEvent === 'function') t.dispatchEvent(new win.PointerEvent('pointerup', { bubbles: true, cancelable: true, view: win, clientX: cx, clientY: cy, pointerType: 'touch', isPrimary: true, button: 0, buttons: 0 })); } catch (e) {}
if (emitTouch('touchend', true)) tc = true;
if (!tc) {
try { t.dispatchEvent(new win.MouseEvent('mousedown', { bubbles: true, cancelable: true, view: win, clientX: cx, clientY: cy, button: 0, buttons: 1 })); } catch (e) {}
try { t.dispatchEvent(new win.MouseEvent('mouseup', { bubbles: true, cancelable: true, view: win, clientX: cx, clientY: cy, button: 0, buttons: 0 })); } catch (e) {}
try {
if (typeof t.click === 'function') t.click();
else if (typeof el.click === 'function') el.click();
else t.dispatchEvent(new win.MouseEvent('click', { bubbles: true, cancelable: true, view: win, clientX: cx, clientY: cy, button: 0, detail: 1 }));
} catch (e) {}
}
try { if (el.isConnected !== false && typeof el.focus === 'function') el.focus(); } catch (e) {}
return { clicked: true, targetTag: String(t.tagName || ''), touchCancelled: tc };
}
function detectBranch11Form(docs, continueEntries, branchEntries) {
const contAny = findContinueButton(docs, continueEntries, true);
const inputs = collectEditableInputs(docs);
const b1 = findBranch1Button(docs, branchEntries);
if (!b1) return { found: false, hasAnother: false, inputs: inputs, contAny: contAny, b1: null };
const distinct = Boolean(contAny && b1.el !== contAny.el && (!b1.el.contains || !b1.el.contains(contAny.el)) && (!contAny.el.contains || !contAny.el.contains(b1.el)));
if (distinct && inputs.length > 0) {
const cDoc = contAny.el.ownerDocument, bTop = contAny.el.getBoundingClientRect().top;
let paired = false;
for (let i = 0; i < inputs.length; i++) {
if (inputs[i].ownerDocument === cDoc && inputs[i].getBoundingClientRect().bottom <= bTop + 45) { paired = true; break; }
}
if (!paired) {
for (let i = 0; i < inputs.length; i++) { if (inputs[i].ownerDocument === cDoc) { paired = true; break; } }
}
if (paired) return { found: true, hasAnother: true, inputs: inputs, contAny: contAny, b1: b1 };
}
return { found: false, hasAnother: true, inputs: inputs, contAny: contAny, b1: b1 };
}
function hasBranch3PageKeywords(docs, branch3Entries) {
if (!branch3Entries || !branch3Entries.length) return false;
let combined = '';
for (let d = 0; d < docs.length; d++) {
const doc = docs[d];
const bTxt = doc.body ? (doc.body.innerText || doc.body.textContent || '') : '';
if (bTxt) combined += ' ' + bTxt;
const heads = doc.querySelectorAll ? doc.querySelectorAll('h1, h2, h3, h4, [role="heading"], header, title') : [];
for (let i = 0; i < heads.length; i++) {
const hTxt = getLabel(heads[i]);
if (hTxt) combined += ' ' + hTxt;
}
}
const nAll = norm(combined), fAll = fold(combined);
if (!nAll && !fAll) return false;
for (let i = 0; i < branch3Entries.length; i++) {
const w = norm(branch3Entries[i][1]), fw = fold(branch3Entries[i][1]);
if ((w && nAll.indexOf(w) !== -1) || (fw && fAll.indexOf(fw) !== -1)) return true;
}
return false;
}
function hasFormControlsForBranch3(docs, continueEntries) {
if (collectEditableInputs(docs).length > 0) return true;
if (findContinueButton(docs, continueEntries, true)) return true;
for (let d = 0; d < docs.length; d++) {
const nodes = docs[d].querySelectorAll('input[type="radio"], [role="radio"], [aria-checked="true"], [aria-checked="false"], input[type="checkbox"], select');
for (let i = 0; i < nodes.length; i++) {
const el = nodes[i], doc = el.ownerDocument || document, win = doc.defaultView || window;
const st = win.getComputedStyle(el);
if (!st || st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') === 0) continue;
const r = el.getBoundingClientRect();
if (r.width >= 6 && r.height >= 6) return true;
}
}
return false;
}
function hasTrailingChevron(el, r, doc, win) {
const isRtl = String(win.getComputedStyle(el).direction || doc.dir || '').toLowerCase() === 'rtl';
const inZone = function (cr) {
if (!cr || cr.width < 5 || cr.width > 38 || cr.height < 5 || cr.height > 38) return false;
if (Math.abs((cr.top + cr.height / 2) - (r.top + r.height / 2)) > r.height * 0.44) return false;
return isRtl
? (cr.right <= r.right - r.width * 0.55 && cr.left <= r.left + Math.min(68, r.width * 0.30))
: (cr.left >= r.left + r.width * 0.55 && cr.right >= r.right - Math.min(68, r.width * 0.30));
};
const isIconStyle = function (st) {
if (!st) return false;
if (st.backgroundImage && st.backgroundImage !== 'none') return true;
const mk = st.maskImage || st.webkitMaskImage || 'none';
if (mk && mk !== 'none') return true;
const tf = String(st.transform || '');
const bR = parseFloat(st.borderRightWidth || '0') > 0, bL = parseFloat(st.borderLeftWidth || '0') > 0;
const bT = parseFloat(st.borderTopWidth || '0') > 0, bB = parseFloat(st.borderBottomWidth || '0') > 0;
if ((bR && bT) || (bR && bB) || (bL && bT) || (bL && bB)) {
if (tf && tf !== 'none') return true;
}
return false;
};
const hasPseudoIcon = function (node) {
for (let k = 0; k < 2; k++) {
const ps = win.getComputedStyle(node, k === 0 ? '::after' : '::before');
if (!ps) continue;
const pc = String(ps.content || 'none').trim();
const emptyPc = (!pc || pc === 'none' || pc === 'normal' || pc === '""' || pc === "''" || pc === '" "');
if (!emptyPc || isIconStyle(ps)) return true;
}
return false;
};
const svgs = el.querySelectorAll('svg, img');
for (let i = 0; i < svgs.length; i++) {
const st = win.getComputedStyle(svgs[i]);
if (!st || st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') === 0) continue;
if (inZone(svgs[i].getBoundingClientRect())) return true;
}
const minis = el.querySelectorAll('i, span, div');
for (let i = 0; i < minis.length; i++) {
const m = minis[i], st = win.getComputedStyle(m);
if (!st || st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') === 0) continue;
if (!inZone(m.getBoundingClientRect())) continue;
const mt = String(m.innerText || m.textContent || '').replace(/\s+/g, '');
if (/^[>\u203a\u00bb\u276f\u2192<\u2039\u00ab\u276e\u2190]$/.test(mt)) return true;
if (isIconStyle(st) || hasPseudoIcon(m)) return true;
}
const rawTxt = getLabel(el);
if (isRtl ? /^[<\u2039\u00ab\u276e\u2190]/.test(rawTxt) : /[>\u203a\u00bb\u276f\u2192]$/.test(rawTxt)) return true;
return hasPseudoIcon(el);
}
function isCardContainerStyled(node, win) {
let cur = node;
for (let k = 0; k < 3 && cur && cur.tagName && cur.tagName !== 'BODY'; k++) {
const st = win.getComputedStyle(cur);
if (st) {
const rad = parseFloat(st.borderTopLeftRadius || '0') || parseFloat(st.borderRadius || '0');
const bw = parseFloat(st.borderTopWidth || '0') || parseFloat(st.borderLeftWidth || '0');
if (rad >= 4 || bw >= 1) return true;
}
cur = cur.parentElement;
}
return false;
}
function findBranch3Rows(docs, continueEntries, branchEntries, tryEntries, cookiePairs, minRows, maxRows, branch3Entries) {
if (!hasBranch3PageKeywords(docs, branch3Entries)) return null;
const lo = Math.max(2, +minRows || 2), hi = Math.max(lo, +maxRows || 5);
const rowSel1 = 'button, [role="button"], [role="link"], [role="listitem"], [role="menuitem"], [onclick], a[href], a, [tabindex], li';
const pickGroup = function (passIdx) {
let bestGrp = null;
for (let d = 0; d < docs.length; d++) {
const doc = docs[d], win = doc.defaultView || window;
const vw = +win.innerWidth || 360, vh = +win.innerHeight || 640;
const minW = Math.max(120, vw * 0.40);
const rawNodes = doc.querySelectorAll(passIdx === 0 ? rowSel1 : 'div');
const cands = [];
for (let i = 0; i < rawNodes.length; i++) {
const el = rawNodes[i];
if (el.disabled || String(el.getAttribute('aria-disabled') || '').toLowerCase() === 'true') continue;
if (el.closest && el.closest('header, nav, footer, [role="dialog"], [role="alertdialog"], [aria-modal="true"], dialog')) continue;
const st = win.getComputedStyle(el);
if (!st || st.display === 'none' || st.visibility === 'hidden' || st.visibility === 'collapse' || st.pointerEvents === 'none' || parseFloat(st.opacity || '1') === 0) continue;
if (passIdx === 1 && st.cursor !== 'pointer' && !isCardContainerStyled(el.parentElement, win)) continue;
const r = el.getBoundingClientRect();
if (r.width < minW || r.height < 30 || r.height > 160) continue;
const raw = getLabel(el);
if (!raw || raw.length > 220) continue;
const low = norm(raw);
if (!low || matchesCookiePair(low, cookiePairs) || matchesContinueExact(low, continueEntries) || matchesAnyPhrase(low, branchEntries, true) || matchesAnyPhrase(low, tryEntries, false)) continue;
const hasChev = hasTrailingChevron(el, r, doc, win);
if (passIdx < 2 && !hasChev) continue;
if (passIdx === 2 && el.children && el.children.length > 8) continue;
if (passIdx === 2 && !hasChev && st.cursor !== 'pointer' && !isCardContainerStyled(el, win) && !isCardContainerStyled(el.parentElement, win)) continue;
const isStrong = Boolean(strongTags[(el.tagName || '').toUpperCase()] || /^(button|link|menuitem)$/.test(String(el.getAttribute('role') || '').toLowerCase()) || (el.hasAttribute && el.hasAttribute('onclick')));
cands.push({ el: el, r: r, cy: r.top + r.height / 2, raw: raw, isStrong: isStrong, isPtr: st.cursor === 'pointer', hasChev: hasChev });
}
const deduped = [];
for (let i = 0; i < cands.length; i++) {
const c = cands[i];
let merged = false;
for (let j = 0; j < deduped.length; j++) {
const p = deduped[j];
if (p.el.contains(c.el) || c.el.contains(p.el)) {
if (Math.abs(p.cy - c.cy) <= 16 && Math.abs(p.r.height - c.r.height) <= 36) {
if ((c.isStrong && !p.isStrong) || (c.isStrong === p.isStrong && c.r.width > p.r.width)) deduped[j] = c;
merged = true; break;
}
}
}
if (!merged) deduped.push(c);
}
for (let depth = 0; depth <= 3; depth++) {
const groups = [];
const findAnc = function (el) {
let cur = el.parentElement;
for (let k = 0; k < depth && cur; k++) cur = cur.parentElement;
return (cur && cur !== doc.body && cur !== doc.documentElement) ? cur : null;
};
for (let i = 0; i < deduped.length; i++) {
const anc = findAnc(deduped[i].el);
if (!anc) continue;
let g = null;
for (let j = 0; j < groups.length; j++) { if (groups[j].anc === anc) { g = groups[j]; break; } }
if (!g) { g = { anc: anc, items: [] }; groups.push(g); }
g.items.push(deduped[i]);
}
for (let j = 0; j < groups.length; j++) {
const items = groups[j].items, anc = groups[j].anc;
if (items.length < lo || items.length > hi) continue;
items.sort(function (a, b) { return a.cy - b.cy; });
let aligned = true;
const f = items[0];
for (let k = 1; k < items.length; k++) {
const cur = items[k], prev = items[k - 1], gap = cur.r.top - prev.r.bottom;
if (Math.abs(cur.r.left - f.r.left) > 30 || Math.abs(cur.r.width - f.r.width) > 40 || gap < -6 || gap > 40 || cur.cy <= prev.cy + 16) { aligned = false; break; }
}
if (!aligned) continue;
const bot = items[items.length - 1];
if (passIdx < 2 && (!isElementTopmost(bot.el) || !isElementTopmost(f.el))) continue;
const styled = isCardContainerStyled(anc, win);
const midDist = Math.abs(((f.r.top + bot.r.bottom) / 2) - vh / 2);
let clickEl = bot.el;
const innerBtn = bot.el.querySelector && bot.el.querySelector('a[href], button, [role="button"], [role="link"]');
if (innerBtn && innerBtn !== bot.el) {
const ir = innerBtn.getBoundingClientRect();
if (ir.width >= bot.r.width * 0.5 && ir.height >= 26) clickEl = innerBtn;
}
const score = (styled ? 1000 : 0) + (passIdx === 0 ? 300 : (passIdx === 1 ? 150 : 0)) - depth * 20 - midDist * 0.1;
if (!bestGrp || score > bestGrp.score) {
bestGrp = { total: items.length, clickEl: clickEl, bottomText: bot.raw.slice(0, 80), bottomTag: String(clickEl.tagName || ''), styledCard: styled, pass: passIdx, score: score };
}
}
if (bestGrp) return bestGrp;
}
}
return bestGrp;
};
return pickGroup(0) || pickGroup(1) || pickGroup(2);
}"""
def _parse_json_maybe(raw):
  val = raw
  for _ in range(2):
    if isinstance(val, dict) or isinstance(val, list) or val is None or isinstance(val, bool):
      return val
    text = str(val).strip()
    if not text or text.lower() in ("null", "undefined", "none"):
      return None
    try:
      val = json.loads(text)
    except Exception:
      return raw
  return val
def _unwrap_extension_reply(raw, ext_id, op_name):
  parsed = _parse_json_maybe(raw)
  if isinstance(parsed, dict):
    keys = set(parsed.keys())
    if keys == {"ok", "value"}:
      if parsed.get("ok") and isinstance(parsed.get("value"), dict):
        return True, parsed["value"]
      if not parsed.get("ok"):
        return False, f"Extension '{ext_id}.{op_name}' failed."
    if keys == {"ok", "error"} and not parsed.get("ok"):
      return False, str(parsed.get("error") or f"Extension '{ext_id}.{op_name}' failed.")
    return True, parsed
  if parsed is None:
    return False, f"Extension '{ext_id}.{op_name}' returned empty response."
  return False, f"Extension '{ext_id}.{op_name}' returned unexpected data: {str(parsed)[:180]}"
def _get_extension_handle(ext_id, profile_id):
  ext_api = getattr(nexa, "extensions", None)
  if ext_api is None or not callable(getattr(ext_api, "get", None)):
    return None, "nexa.extensions API is unavailable in this NexaBrowser build."
  try:
    return ext_api.get(str(ext_id), str(profile_id)), ""
  except Exception as exc:
    return None, f"nexa.extensions.get('{ext_id}', '{profile_id}') failed: {exc}"
def _call_extension_action(ext_id, profile_id, action, params=None):
  handle, err = _get_extension_handle(ext_id, profile_id)
  if handle is None:
    return False, err
  payload = params if isinstance(params, dict) else {}
  try:
    raw = handle.call(str(action), **payload)
  except Exception as exc:
    return False, f"Extension '{ext_id}.{action}' error: {exc}"
  return _unwrap_extension_reply(raw, ext_id, action)
def _check_extension_native_ready(ext_id, profile_id):
  handle, err = _get_extension_handle(ext_id, profile_id)
  if handle is None:
    return False, err
  if not callable(getattr(handle, "status", None)):
    return False, f"Extension handle for '{ext_id}' does not expose status()."
  try:
    raw = handle.status()
  except Exception as exc:
    return False, f"Extension '{ext_id}' native status error: {exc}"
  ok, info = _unwrap_extension_reply(raw, ext_id, "status")
  if not ok:
    return False, info
  if not bool(info.get("enabled", False)):
    return False, f"Extension '{ext_id}' is disabled. Enable it in Extensions manager."
  requested = info.get("permissions") if isinstance(info.get("permissions"), list) else []
  missing_core = []
  for perm in ("network", "page_capture", "shared_config"):
    if perm in requested and not bool(info.get(f"{perm}_approved", False)):
      missing_core.append(perm)
  if missing_core:
    return (
      False,
      f"Extension '{ext_id}' missing approved permission(s): {', '.join(missing_core)}. "
      "Approve in Extensions -> More -> Permissions.",
    )
  return True, info
def _is_permanent_ext_error(msg):
  low = str(msg or "").lower()
  markers = (
    "api key",
    "not set",
    "permission",
    "not approved",
    "shared_config",
    "model id is empty",
    "unsupported provider",
    "not installed",
    "not found",
    "bridge unavailable",
    "maximum 12 live",
    "reload or disable unused extensions",
    "extension disabled",
    "is disabled",
    "invalid extension id",
    "access locked",
    "extension runtime unavailable",
  )
  return any(m in low for m in markers)
def _clear_extension_result(slot):
  label = slot["label"]
  pid = slot["profile_id"]
  ok_clr, clr_res = _call_extension_action(EXT_ID, pid, "clear", {"clearImage": True})
  if ok_clr:
    return True, ""
  err_txt = str(clr_res)
  print(f"[{label}] Note: extension clear warning before re-scan: {err_txt}")
  return False, err_txt
def _get_safe_current_profile_id():
  try:
    cur = nexa.profiles.current
    if isinstance(cur, dict):
      pid = str(cur.get("id") or "").strip()
      if pid:
        return pid
  except Exception:
    pass
  return "profile_1"
def _reset_extension_instances(ext_id, profile_id=None):
  if not EXT_RESET_INSTANCES_ON_START:
    return False
  target_pid = str(profile_id or _get_safe_current_profile_id()).strip() or "profile_1"
  handle, err = _get_extension_handle(ext_id, target_pid)
  if handle is None:
    print(f"[Extension Reset] Warning: {err}")
    return False
  if not callable(getattr(handle, "status", None)):
    print(f"[Extension Reset] Warning: '{ext_id}' handle does not expose status().")
    return False
  try:
    raw_st = handle.status()
  except Exception as exc:
    print(f"[Extension Reset] Skipping reset: could not read '{ext_id}' status ({exc}).")
    return False
  ok_st, st_info = _unwrap_extension_reply(raw_st, ext_id, "status")
  if not ok_st:
    print(f"[Extension Reset] Skipping reset: {st_info}")
    return False
  if not bool(st_info.get("enabled", False)):
    print(f"[Extension Reset] '{ext_id}' is currently disabled; leaving it disabled.")
    return False
  has_disable = callable(getattr(handle, "disable", None))
  has_enable = callable(getattr(handle, "enable", None))
  has_reload = callable(getattr(handle, "reload", None))
  if has_disable and has_enable:
    disable_ok = False
    try:
      raw_dis = handle.disable()
      ok_dis, dis_info = _unwrap_extension_reply(raw_dis, ext_id, "disable")
      if ok_dis:
        disable_ok = True
      else:
        print(f"[Extension Reset] Disable note for '{ext_id}': {dis_info}")
    except Exception as exc:
      print(f"[Extension Reset] Disable warning for '{ext_id}': {exc}")
    finally:
      need_restore = disable_ok
      if not need_restore:
        try:
          raw_chk = handle.status()
          ok_chk, chk_info = _unwrap_extension_reply(raw_chk, ext_id, "status")
          if ok_chk and not bool(chk_info.get("enabled", True)):
            need_restore = True
        except Exception:
          need_restore = True
      if need_restore:
        restored = False
        last_en_err = ""
        for attempt in range(1, 4):
          try:
            raw_en = handle.enable()
            ok_en, en_info = _unwrap_extension_reply(raw_en, ext_id, "enable")
            if ok_en:
              restored = True
              break
            last_en_err = str(en_info)
          except Exception as exc:
            last_en_err = str(exc)
          if attempt < 3:
            time.sleep(0.25)
        if restored:
          try:
            raw_post = handle.status()
            ok_post, post_info = _unwrap_extension_reply(raw_post, ext_id, "status")
            if ok_post and not bool(post_info.get("enabled", False)):
              restored = False
              last_en_err = "status still reports enabled=False"
          except Exception as exc:
            last_en_err = f"post-enable status check warning: {exc}"
        if restored and disable_ok:
          print(
            f"[Extension Reset] Cleared stale live instances for '{ext_id}' "
            "(disable -> enable, approvals preserved)."
          )
          return True
        if restored:
          print(f"[Extension Reset] Re-enabled '{ext_id}' safely after disable error.")
        else:
          print(
            f"[Extension Reset] WARNING: Failed to re-enable '{ext_id}' "
            f"({last_en_err}). Re-enable it manually in Extensions manager."
          )
          return False
    if not disable_ok and has_reload:
      try:
        raw_rl = handle.reload()
        ok_rl, rl_info = _unwrap_extension_reply(raw_rl, ext_id, "reload")
        if ok_rl:
          print(f"[Extension Reset] Reloaded '{ext_id}' (fallback).")
          return True
        print(f"[Extension Reset] Fallback reload warning: {rl_info}")
      except Exception as exc:
        print(f"[Extension Reset] Fallback reload warning: {exc}")
    return False
  if has_reload:
    try:
      raw_rl = handle.reload()
      ok_rl, rl_info = _unwrap_extension_reply(raw_rl, ext_id, "reload")
      if ok_rl:
        print(f"[Extension Reset] Reloaded '{ext_id}' to clear stale instances.")
        return True
      print(f"[Extension Reset] Reload warning: {rl_info}")
    except Exception as exc:
      print(f"[Extension Reset] Reload warning: {exc}")
  else:
    print(f"[Extension Reset] '{ext_id}' handle has no disable/enable or reload methods.")
  return False
def _scan_code_via_extension(slot, stop_event, ext_deadline):
  label = slot["label"]
  pid = slot["profile_id"]
  _sleep_interruptible(EXT_INITIAL_DELAY_SECONDS, stop_event)
  if stop_event.is_set():
    return None, "Stopped"
  ok_native, native_info = _check_extension_native_ready(EXT_ID, pid)
  if not ok_native:
    return None, str(native_info)
  requested_perms = (
    native_info.get("permissions")
    if isinstance(native_info.get("permissions"), list)
    else []
  )
  if "clipboard" in requested_perms and not bool(native_info.get("clipboard_approved", False)):
    print(
      f"[{label}] Note: clipboard permission is not approved for {EXT_ID}; "
      "continuing safely (silent mode reads 'code' directly)."
    )
  ok_cfg = False
  cfg_res = None
  for cfg_try in range(2):
    ok_cfg, cfg_res = _call_extension_action(EXT_ID, pid, "get_config")
    if ok_cfg or _is_permanent_ext_error(cfg_res):
      break
    if cfg_try == 0 and not stop_event.is_set():
      _sleep_interruptible(0.5, stop_event)
  if not ok_cfg:
    if _is_permanent_ext_error(cfg_res):
      return None, str(cfg_res)
    ok_st, st_res = _call_extension_action(EXT_ID, pid, "status")
    if not ok_st:
      return None, str(st_res)
    cfg_res = st_res
  prompt_mode = str(cfg_res.get("promptMode") or "6char").strip().lower()
  provider = str(cfg_res.get("provider") or "gemini").strip()
  model = str(cfg_res.get("model") or "").strip()
  route = str(cfg_res.get("route") or "direct").strip().lower()
  has_key = bool(cfg_res.get("hasKey", False))
  capture_mode = str(cfg_res.get("captureMode") or "dom_first").strip()
  if not has_key:
    return (
      None,
      f"No API key configured for '{provider}' in {EXT_ID} Settings.",
    )
  if (
    route == "direct"
    and "direct_network" in requested_perms
    and not bool(native_info.get("direct_network_approved", False))
  ):
    return (
      None,
      f"Extension '{EXT_ID}' is set to route='direct', but direct_network permission "
      "is not approved. Approve it in Extensions -> More -> Permissions.",
    )
  print(
    f"[{label}] Extension ready: {EXT_ID} | provider={provider} | "
    f"model={model or 'default'} | route={route} | capture={capture_mode} | mode={prompt_mode}"
  )
  busy_deadline = time.monotonic() + float(EXT_BUSY_WAIT_SECONDS)
  if ext_deadline is not None and ext_deadline < busy_deadline:
    busy_deadline = ext_deadline
  while not stop_event.is_set() and time.monotonic() < busy_deadline:
    ok_st, st_res = _call_extension_action(EXT_ID, pid, "status")
    if not ok_st:
      if _is_permanent_ext_error(st_res):
        return None, str(st_res)
      break
    if not bool(st_res.get("busy", False)):
      break
    _sleep_interruptible(0.4, stop_event)
  last_err = "No code returned"
  last_non_exact_code = ""
  max_attempts = max(1, int(EXT_MAX_SCAN_ATTEMPTS))
  for attempt in range(1, max_attempts + 1):
    if stop_event.is_set():
      return None, "Stopped"
    if ext_deadline is not None and time.monotonic() >= ext_deadline:
      return None, "Branch 1.1 extension scan timed out."
    print(f"[{label}] Silent scan via {EXT_ID} (attempt {attempt}/{max_attempts})...")
    ok_scan, scan_res = _call_extension_action(EXT_ID, pid, "start")
    if not ok_scan:
      last_err = str(scan_res)
      print(f"[{label}] Extension scan transport warning: {last_err}")
      if _is_permanent_ext_error(last_err):
        if "maximum 12 live" in last_err.lower():
          last_err = (
            f"{last_err} | Tip: Disable/reload unused custom extensions or "
            "restart NexaBrowser to free live WebView slots."
          )
        return None, last_err
      if attempt < max_attempts:
        _sleep_interruptible(EXT_RETRY_DELAY_SECONDS, stop_event)
      continue
    code = str(scan_res.get("code") or "").strip()
    scan_ok = bool(scan_res.get("ok", False))
    exact = bool(scan_res.get("exact", False))
    scan_err = str(scan_res.get("error") or "").strip()
    src_tag = str(scan_res.get("source") or "").strip()
    if scan_ok and not code:
      ok_gr, gr_res = _call_extension_action(EXT_ID, pid, "get_result")
      if ok_gr:
        code = str(gr_res.get("code") or "").strip()
        exact = bool(gr_res.get("exact", exact))
        if not src_tag:
          src_tag = str(gr_res.get("source") or "").strip()
    if not scan_ok:
      last_err = scan_err or "Extension scan failed"
      print(f"[{label}] Scan attempt {attempt} failed: {last_err}")
      if _is_permanent_ext_error(last_err):
        return None, last_err
      if attempt < max_attempts:
        _sleep_interruptible(EXT_RETRY_DELAY_SECONDS, stop_event)
      continue
    if not code:
      last_err = "Extension returned empty code"
      print(f"[{label}] Scan attempt {attempt}: {last_err}")
      if attempt < max_attempts:
        _sleep_interruptible(EXT_RETRY_DELAY_SECONDS, stop_event)
      continue
    is_valid_exact = exact if prompt_mode != "any" else (len(code) > 0)
    if is_valid_exact or not EXT_REQUIRE_EXACT:
      extra = f" | src={src_tag}" if src_tag else ""
      exact_txt = "exact" if is_valid_exact else f"non-exact len={len(code)}"
      print(f"[{label}] Scanned code from {EXT_ID}: '{code}' ({exact_txt}{extra})")
      return code, ""
    last_non_exact_code = code
    last_err = f"Expected exact 6-char code, got '{code}' (len={len(code)})"
    print(f"[{label}] Scan attempt {attempt}: {last_err}")
    if attempt < max_attempts:
      _sleep_interruptible(EXT_RETRY_DELAY_SECONDS, stop_event)
  if last_non_exact_code and EXT_REQUIRE_EXACT:
    return None, f"{last_err}. Set EXT_REQUIRE_EXACT = False if partial text is acceptable."
  return None, last_err
def _build_js(body, lang_code, extra=None):
  pairs_json = json.dumps(_ordered_cookie_pairs(lang_code), ensure_ascii=True)
  continue_json = json.dumps(_ordered_locale_entries(CONTINUE_LABELS, lang_code), ensure_ascii=True)
  branch1_json = json.dumps(_ordered_locale_entries(BRANCH_1_WORDS, lang_code), ensure_ascii=True)
  try_json = json.dumps(_ordered_locale_entries(TRY_WORDS, lang_code), ensure_ascii=True)
  branch3_json = json.dumps(_ordered_locale_entries(BRANCH_3_WORDS, lang_code), ensure_ascii=True)
  receive_json = json.dumps(_ordered_locale_entries(RECEIVE_WORDS, lang_code), ensure_ascii=True)
  loading_json = json.dumps(_ordered_loading_hints(lang_code), ensure_ascii=True)
  out = (
    body.replace("__COMMON_HELPERS__", _JS_COMMON_HELPERS)
    .replace("__COOKIE_PAIRS__", pairs_json)
    .replace("__CONTINUE_ENTRIES__", continue_json)
    .replace("__BRANCH1_ENTRIES__", branch1_json)
    .replace("__TRY_ENTRIES__", try_json)
    .replace("__BRANCH3_ENTRIES__", branch3_json)
    .replace("__RECEIVE_ENTRIES__", receive_json)
    .replace("__LOADING_HINTS__", loading_json)
  )
  if extra:
    for k, v in extra.items():
      out = out.replace(k, v)
  return out
def _build_cookie_click_js(lang_code):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
fireRealClick(cookieHit.el);
return { action: 'clicked_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
return { action: 'cookie_gone' };
"""
    return _build_js(body, lang_code)
def _build_manual_step_js(lang_code, click_continue=False):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const minDigits = __MIN_DIGITS__;
const doClick = __DO_CLICK__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const inputs = collectEditableInputs(docs);
let maxDigits = 0;
for (let i = 0; i < inputs.length; i++) {
const matches = getInputValue(inputs[i]).match(/[0-9]/g);
const count = matches ? matches.length : 0;
if (count > maxDigits) maxDigits = count;
}
if (maxDigits < minDigits) {
return { action: 'waiting', digits: maxDigits, readyState: document.readyState };
}
const cont = findContinueButton(docs, continueEntries, false);
if (cont) {
if (doClick) {
fireRealClick(cont.el);
return { action: 'clicked_continue', digits: maxDigits, lang: cont.lang, text: cont.text, tag: cont.tag };
}
return { action: 'found_continue', digits: maxDigits, lang: cont.lang, text: cont.text, tag: cont.tag };
}
return { action: 'digits_waiting_continue', digits: maxDigits, readyState: document.readyState };
"""
    return _build_js(
        body,
        lang_code,
        {"__MIN_DIGITS__": str(int(MIN_DIGITS)), "__DO_CLICK__": "true" if click_continue else "false"},
    )
def _build_number_probe_js(lang_code):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const inputs = collectEditableInputs(docs);
const contAny = findContinueButton(docs, continueEntries, true);
if (inputs.length > 0 && contAny) {
return { action: 'ready_to_fill', lang: contAny.lang, continueLabel: contAny.text, inputCount: inputs.length };
}
return { action: 'waiting', inputCount: inputs.length, hasContinue: Boolean(contAny), readyState: document.readyState };
"""
    return _build_js(body, lang_code)
def _build_number_fill_js(lang_code, number_value):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const fillVal = __FILL_VALUE__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const inputs = collectEditableInputs(docs);
const contAny = findContinueButton(docs, continueEntries, true);
const targetInput = pickBestInputAboveContinue(inputs, contAny);
if (!targetInput) {
return { action: 'fill_waiting_input', readyState: document.readyState };
}
setNativeValue(targetInput, fillVal);
const valueNow = getInputValue(targetInput).trim();
return {
action: 'filled_number',
filled: valueNow.length > 0,
inputValue: valueNow,
continueLabel: contAny ? contAny.text : ''
};
"""
    return _build_js(body, lang_code, {"__FILL_VALUE__": json.dumps(str(number_value), ensure_ascii=True)})
def _build_number_submit_js(lang_code, click_continue=False):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const doClick = __DO_CLICK__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const inputs = collectEditableInputs(docs);
const contAny = findContinueButton(docs, continueEntries, true);
const targetInput = pickBestInputAboveContinue(inputs, contAny);
if (!targetInput) {
return { action: 'submit_waiting_input', readyState: document.readyState };
}
const curVal = getInputValue(targetInput).trim();
if (!curVal) {
return { action: 'needs_refill' };
}
const contEnabled = findContinueButton(docs, continueEntries, false);
if (contEnabled) {
if (doClick) {
fireRealClick(contEnabled.el);
return {
action: 'clicked_continue',
lang: contEnabled.lang,
text: contEnabled.text,
tag: contEnabled.el.tagName,
inputValue: curVal
};
}
return {
action: 'found_continue',
lang: contEnabled.lang,
text: contEnabled.text,
tag: contEnabled.tag,
inputValue: curVal
};
}
return { action: contAny ? 'continue_disabled' : 'waiting_continue', inputValue: curVal, readyState: document.readyState };
"""
    return _build_js(body, lang_code, {"__DO_CLICK__": "true" if click_continue else "false"})
def _build_cookie_probe_js(lang_code):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
return { action: 'no_cookie' };
"""
    return _build_js(body, lang_code)
def _build_branch1_js(lang_code, click_branch=False, mode="auto", scroll_if_needed=True, x_ratio=0.5):
  body = r"""
const cookiePairs = __COOKIE_PAIRS__, continueEntries = __CONTINUE_ENTRIES__;
const branchEntries = __BRANCH1_ENTRIES__, tryEntries = __TRY_ENTRIES__, branch3Entries = __BRANCH3_ENTRIES__;
const doClick = __DO_CLICK__, mode = __B_MODE__;
const minRows = __B3_MIN__, maxRows = __B3_MAX__;
const scrollIfNeeded = __B3_SCROLL__, baseXRatio = __B3_XR__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
if (mode !== 'after_branch_3') {
const tryHit = findTryButton(docs, tryEntries, branchEntries, continueEntries, cookiePairs);
if (tryHit) return { action: 'found_branch_2', lang: tryHit.lang, word: tryHit.word, text: tryHit.text, tag: tryHit.tag, modalRank: tryHit.modalRank, topmost: tryHit.topmost };
}
const b1 = findBranch1Button(docs, branchEntries);
if (b1) {
if (doClick) {
fireRealClick(b1.el);
return { action: 'clicked_branch_1', lang: b1.lang, word: b1.word, text: b1.text, tag: b1.tag };
}
return { action: 'found_branch_1', lang: b1.lang, word: b1.word, text: b1.text, tag: b1.tag };
}
const curUrl = String(location.href || '');
const rawBody = document.body ? (document.body.innerText || '') : '';
const normBody = norm(rawBody), pageSig = normBody.slice(0, 160);
const sampleText = rawBody.replace(/\s+/g, ' ').trim().slice(0, 100);
if (mode === 'after_branch_3') {
return { action: 'waiting_branch', readyState: document.readyState, url: curUrl, sig: pageSig, btns: listVisibleButtons(docs, 8), sampleText: sampleText };
}
const loaderKind = detectLoadingIndicator(docs);
if (document.readyState !== 'complete' || normBody.length === 0 || loaderKind) {
const reason = document.readyState !== 'complete' ? ('readyState=' + document.readyState) : (normBody.length === 0 ? 'empty_body' : loaderKind);
return { action: 'loading', reason: reason, readyState: document.readyState, url: curUrl, sig: pageSig };
}
const b3 = findBranch3Rows(docs, continueEntries, branchEntries, tryEntries, cookiePairs, minRows, maxRows, branch3Entries);
if (b3) {
if (mode === 'branch_3_coords') {
const elDoc = b3.clickEl.ownerDocument || document, elWin = elDoc.defaultView || window;
const isRtl = String(elWin.getComputedStyle(b3.clickEl).direction || elDoc.dir || '').toLowerCase() === 'rtl';
const xr = (isRtl && baseXRatio !== 0.5) ? (1 - baseXRatio) : baseXRatio;
let coords = getViewportCoords(b3.clickEl, xr), scrolled = false;
if (coords && !coords.inView && scrollIfNeeded) {
scrollInstantIntoView(b3.clickEl);
scrolled = true;
coords = getViewportCoords(b3.clickEl, xr);
}
return { action: 'branch_3_coords', total: b3.total, text: b3.bottomText, tag: b3.bottomTag, styledCard: b3.styledCard, pass: b3.pass, scrolled: scrolled, coords: coords, xRatio: xr, url: curUrl, sig: pageSig };
}
if (mode === 'click_branch_3') {
fireRealClick(b3.clickEl);
return { action: 'clicked_branch_3', total: b3.total, text: b3.bottomText, tag: b3.bottomTag, method: 'js_real', styledCard: b3.styledCard, pass: b3.pass, url: curUrl, sig: pageSig };
}
return { action: 'found_branch_3', total: b3.total, text: b3.bottomText, tag: b3.bottomTag, styledCard: b3.styledCard, pass: b3.pass, url: curUrl, sig: pageSig };
}
const hasB3Kw = hasBranch3PageKeywords(docs, branch3Entries);
return { action: 'waiting_branch', readyState: document.readyState, url: curUrl, sig: pageSig, hasB3Kw: hasB3Kw, btns: listVisibleButtons(docs, 8), sampleText: sampleText };
"""
  return _build_js(body, lang_code, {
    "__DO_CLICK__": "true" if click_branch else "false",
    "__B_MODE__": json.dumps(str(mode)),
    "__B3_MIN__": str(int(BRANCH_3_MIN_ROWS)),
    "__B3_MAX__": str(int(BRANCH_3_MAX_ROWS)),
    "__B3_SCROLL__": "true" if scroll_if_needed else "false",
    "__B3_XR__": str(float(x_ratio)),
  })
def _build_post_radio_probe_js(lang_code, prev_url="", prev_sig=""):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const branchEntries = __BRANCH1_ENTRIES__;
const loadingHints = __LOADING_HINTS__;
const prevUrl = __PREV_URL__;
const prevSig = __PREV_SIG__;
__COMMON_HELPERS__
const docs = collectDocs(document);
function countVisibleButtons(allDocs) {
let count = 0;
const btnSel = 'button, [role="button"], input[type="button"], input[type="submit"], a[href]';
for (let d = 0; d < allDocs.length; d++) {
let nodes = [];
try { nodes = allDocs[d].querySelectorAll(btnSel); } catch (e) {}
for (let i = 0; i < nodes.length; i++) {
const el = nodes[i];
if (!isVisible(el, false)) continue;
const lbl = getLabel(el);
if (lbl && lbl.length > 0) {
count++;
if (count >= 20) return count;
}
}
}
return count;
}
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const b11 = detectBranch11Form(docs, continueEntries, branchEntries);
const contAny = b11.contAny, inputs = b11.inputs, b1 = b11.b1;
if (b11.found) {
return {
action: 'found_branch_1_1', lang: b1.lang, word: b1.word, text: b1.text,
continueText: contAny.text, continueLang: contAny.lang,
inputCount: inputs.length, tag: b1.tag
};
}
if (b11.hasAnother) {
return {
action: 'another_waiting_form', lang: b1.lang, word: b1.word, text: b1.text,
inputCount: inputs.length, hasContinue: Boolean(contAny), readyState: document.readyState
};
}
const curUrl = String(location.href || '');
const rawBody = document.body ? (document.body.innerText || '') : '';
const sampleText = rawBody.replace(/\s+/g, ' ').trim().slice(0, 120);
const normBody = norm(rawBody);
const curSig = normBody.slice(0, 160);
const radios = collectRadioOptions(docs, contAny);
if (radios.length >= 2 && prevUrl && curUrl === prevUrl && (!prevSig || curSig === prevSig)) {
return { action: 'still_radio_page', url: curUrl, radios: radios.length };
}
if (document.readyState !== 'complete') {
return {
action: 'loading',
reason: 'readyState=' + document.readyState,
url: curUrl,
textLen: normBody.length,
sampleText: sampleText
};
}
if (normBody.length === 0) {
return {
action: 'loading',
reason: 'empty_body',
url: curUrl,
textLen: 0,
sampleText: ''
};
}
if (inputs.length === 0 && !contAny) {
const isErrorText = /\b(fail|failed|error|retry|try again|unavailable|timeout|timed out)\b/i.test(normBody);
if (!isErrorText && normBody.length <= 80) {
for (let h = 0; h < loadingHints.length; h++) {
const hint = loadingHints[h];
if (hint && normBody.indexOf(hint) !== -1) {
return {
action: 'loading',
reason: 'loading_text',
matchedHint: hint,
url: curUrl,
textLen: normBody.length,
sampleText: sampleText
};
}
}
}
const loaderKind = detectLoadingIndicator(docs);
if (loaderKind) {
return {
action: 'loading',
reason: loaderKind,
url: curUrl,
textLen: normBody.length,
sampleText: sampleText
};
}
}
const visibleButtons = countVisibleButtons(docs);
return {
action: 'other_page',
url: curUrl,
inputs: inputs.length,
hasContinue: Boolean(contAny),
continueText: contAny ? contAny.text : '',
buttons: visibleButtons,
radios: radios.length,
sampleText: sampleText
};
"""
    return _build_js(
        body,
        lang_code,
        {
            "__LOADING_HINTS__": json.dumps(_ordered_loading_hints(lang_code), ensure_ascii=True),
            "__PREV_URL__": json.dumps(str(prev_url or ""), ensure_ascii=True),
            "__PREV_SIG__": json.dumps(str(prev_sig or ""), ensure_ascii=True),
        },
    )
def _build_branch_1_1_fill_js(lang_code, code_value):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const fillVal = __FILL_VALUE__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const inputs = collectEditableInputs(docs);
const contAny = findContinueButton(docs, continueEntries, true);
const targetInput = pickBestInputAboveContinue(inputs, contAny);
if (!targetInput) {
return { action: 'fill_waiting_input', readyState: document.readyState };
}
setNativeValue(targetInput, fillVal);
const valueNow = getInputValue(targetInput).trim();
return {
action: 'filled_code',
filled: valueNow.length > 0,
inputValue: valueNow,
continueLabel: contAny ? contAny.text : ''
};
"""
    return _build_js(body, lang_code, {"__FILL_VALUE__": json.dumps(str(code_value), ensure_ascii=True)})
def _build_branch_1_1_submit_js(lang_code, click_continue=False):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const doClick = __DO_CLICK__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const inputs = collectEditableInputs(docs);
const contAny = findContinueButton(docs, continueEntries, true);
const targetInput = pickBestInputAboveContinue(inputs, contAny);
if (!targetInput) {
return { action: 'submit_waiting_input', readyState: document.readyState };
}
const curVal = getInputValue(targetInput).trim();
if (!curVal) {
return { action: 'needs_refill' };
}
const contEnabled = findContinueButton(docs, continueEntries, false);
if (contEnabled) {
if (doClick) {
fireRealClick(contEnabled.el);
return {
action: 'clicked_continue',
lang: contEnabled.lang,
text: contEnabled.text,
tag: contEnabled.tag,
inputValue: curVal
};
}
return {
action: 'found_continue',
lang: contEnabled.lang,
text: contEnabled.text,
tag: contEnabled.tag,
inputValue: curVal
};
}
return {
action: contAny ? 'continue_disabled' : 'waiting_continue',
inputValue: curVal,
readyState: document.readyState
};
"""
    return _build_js(body, lang_code, {"__DO_CLICK__": "true" if click_continue else "false"})
def _build_branch_1_1_result_probe_js(lang_code, click_try=False):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const branchEntries = __BRANCH1_ENTRIES__;
const tryEntries = __TRY_ENTRIES__;
const receiveEntries = __RECEIVE_ENTRIES__;
const loadingHints = __LOADING_HINTS__;
const doClickTry = __DO_CLICK__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const tryHit = findTryButton(docs, tryEntries, branchEntries, continueEntries, cookiePairs);
if (tryHit) {
if (doClickTry) {
const cm = fireSingleClick(tryHit.el);
return {
action: 'clicked_try', lang: tryHit.lang, word: tryHit.word, text: tryHit.text,
tag: tryHit.tag, targetTag: cm.targetTag, touchCancelled: cm.touchCancelled,
modalRank: tryHit.modalRank, topmost: tryHit.topmost
};
}
return {
action: 'found_try',
lang: tryHit.lang,
word: tryHit.word,
text: tryHit.text,
tag: tryHit.tag,
modalRank: tryHit.modalRank,
topmost: tryHit.topmost
};
}
if (doClickTry) {
return { action: 'try_gone' };
}
const curUrl = String(location.href || '');
const rawBody = document.body ? (document.body.innerText || '') : '';
const sampleText = rawBody.replace(/\s+/g, ' ').trim().slice(0, 120);
const normBody = norm(rawBody);
if (document.readyState !== 'complete') {
return { action: 'loading', reason: 'readyState=' + document.readyState, url: curUrl, sampleText: sampleText };
}
if (normBody.length === 0) {
return { action: 'loading', reason: 'empty_body', url: curUrl, sampleText: '' };
}
const loaderKind = detectLoadingIndicator(docs);
if (loaderKind) {
return { action: 'loading', reason: loaderKind, url: curUrl, sampleText: sampleText };
}
const recvHit = findReceiveButton(docs, receiveEntries, continueEntries, cookiePairs);
if (recvHit) {
return {
action: 'found_receive',
lang: recvHit.lang,
word: recvHit.word,
text: recvHit.text,
tag: recvHit.tag,
url: curUrl
};
}
const inputs = collectEditableInputs(docs);
const contAny = findContinueButton(docs, continueEntries, true);
const b1 = findBranch1Button(docs, branchEntries);
if (inputs.length === 0 && !contAny) {
const isErrorText = /\b(fail|failed|error|retry|try again|unavailable|timeout|timed out)\b/i.test(normBody);
if (!isErrorText && normBody.length <= 80) {
for (let h = 0; h < loadingHints.length; h++) {
const hint = loadingHints[h];
if (hint && normBody.indexOf(hint) !== -1) {
return {
action: 'loading',
reason: 'loading_text',
matchedHint: hint,
url: curUrl,
sampleText: sampleText
};
}
}
}
}
return {
action: 'waiting_result',
url: curUrl,
inputs: inputs.length,
hasContinue: Boolean(contAny),
hasAnother: Boolean(b1),
btns: listVisibleButtons(docs, 8),
sampleText: sampleText
};
"""
    return _build_js(body, lang_code, {"__DO_CLICK__": "true" if click_try else "false"})
def _build_branch_1_1_try_action_js(lang_code, mode="state", scroll_if_needed=True):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__, continueEntries = __CONTINUE_ENTRIES__;
const branchEntries = __BRANCH1_ENTRIES__, tryEntries = __TRY_ENTRIES__;
const mode = __TRY_MODE__, scrollIfNeeded = __SCROLL_IF_NEEDED__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
const tryHit = findTryButton(docs, tryEntries, branchEntries, continueEntries, cookiePairs);
if (tryHit) {
if (mode === 'click_js') {
const cm = fireSingleClick(tryHit.el);
return { action: 'clicked_try', lang: tryHit.lang, word: tryHit.word, text: tryHit.text, tag: tryHit.tag, targetTag: cm.targetTag, touchCancelled: cm.touchCancelled };
}
if (mode === 'coords') {
let coords = getViewportCoords(tryHit.el), scrolled = false;
if (coords && !coords.inView && scrollIfNeeded) { scrollInstantIntoView(tryHit.el); scrolled = true; coords = getViewportCoords(tryHit.el); }
return { action: 'try_coords', lang: tryHit.lang, word: tryHit.word, text: tryHit.text, tag: tryHit.tag, scrolled: scrolled, coords: coords };
}
return { action: 'try_still_open', lang: tryHit.lang, word: tryHit.word, text: tryHit.text, tag: tryHit.tag };
}
if (mode === 'state') {
if (document.readyState !== 'complete') return { action: 'loading', reason: 'readyState=' + document.readyState };
const rawBody = document.body ? (document.body.innerText || '') : '';
if (norm(rawBody).length === 0) return { action: 'loading', reason: 'empty_body' };
const loaderKind = detectLoadingIndicator(docs);
if (loaderKind) return { action: 'loading', reason: loaderKind };
}
return { action: 'try_gone' };
"""
    return _build_js(body, lang_code, {"__TRY_MODE__": json.dumps(str(mode)), "__SCROLL_IF_NEEDED__": "true" if scroll_if_needed else "false"})
def _build_branch_1_1_post_try_js(lang_code):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__, continueEntries = __CONTINUE_ENTRIES__;
const branchEntries = __BRANCH1_ENTRIES__, tryEntries = __TRY_ENTRIES__;
const receiveEntries = __RECEIVE_ENTRIES__, loadingHints = __LOADING_HINTS__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
const tryHit = findTryButton(docs, tryEntries, branchEntries, continueEntries, cookiePairs);
if (tryHit) return { action: 'try_still_open', text: tryHit.text, lang: tryHit.lang, word: tryHit.word };
const curUrl = String(location.href || '');
const rawBody = document.body ? (document.body.innerText || '') : '';
const sampleText = rawBody.replace(/\s+/g, ' ').trim().slice(0, 120);
const normBody = norm(rawBody);
if (document.readyState !== 'complete') return { action: 'loading', reason: 'readyState=' + document.readyState, url: curUrl, sampleText: sampleText };
if (normBody.length === 0) return { action: 'loading', reason: 'empty_body', url: curUrl, sampleText: '' };
const loaderKind = detectLoadingIndicator(docs);
if (loaderKind) return { action: 'loading', reason: loaderKind, url: curUrl, sampleText: sampleText };
const b11 = detectBranch11Form(docs, continueEntries, branchEntries);
if (b11.found) {
return { action: 'found_branch_1_1', lang: b11.b1.lang, word: b11.b1.word, text: b11.b1.text, continueText: b11.contAny.text, inputCount: b11.inputs.length, url: curUrl };
}
if (b11.hasAnother) {
return { action: 'another_waiting_form', lang: b11.b1.lang, word: b11.b1.word, text: b11.b1.text, inputCount: b11.inputs.length, hasContinue: Boolean(b11.contAny), hasAnother: true, btns: listVisibleButtons(docs, 8), url: curUrl, sampleText: sampleText };
}
const recvHit = findReceiveButton(docs, receiveEntries, continueEntries, cookiePairs);
if (recvHit) return { action: 'found_receive', lang: recvHit.lang, word: recvHit.word, text: recvHit.text, tag: recvHit.tag, url: curUrl };
if (b11.inputs.length === 0 && !b11.contAny) {
const isErrorText = /\b(fail|failed|error|retry|try again|unavailable|timeout|timed out)\b/i.test(normBody);
if (!isErrorText && normBody.length <= 80) {
for (let h = 0; h < loadingHints.length; h++) {
if (loadingHints[h] && normBody.indexOf(loadingHints[h]) !== -1) {
return { action: 'loading', reason: 'loading_text', url: curUrl, sampleText: sampleText };
}
}
}
}
return { action: 'waiting_form', url: curUrl, inputs: b11.inputs.length, hasContinue: Boolean(b11.contAny), hasAnother: false, btns: listVisibleButtons(docs, 8), sampleText: sampleText };
"""
    return _build_js(body, lang_code)
def _build_radio_js(lang_code, mode="probe"):
    body = r"""
const cookiePairs = __COOKIE_PAIRS__;
const continueEntries = __CONTINUE_ENTRIES__;
const mode = __RADIO_MODE__;
__COMMON_HELPERS__
const docs = collectDocs(document);
const cookieHit = findCookieButton(docs, cookiePairs);
if (cookieHit) {
return { action: 'found_cookie', text: cookieHit.text, pair: cookieHit.pair, tag: cookieHit.tag };
}
const contAny = findContinueButton(docs, continueEntries, true);
const radios = collectRadioOptions(docs, contAny);
const total = radios.length;
if (total < 2) {
return { action: 'waiting_radio', count: total, hasContinue: Boolean(contAny), readyState: document.readyState };
}
const targetIdx = total - 2;
const targetPos = targetIdx + 1;
const targetOpt = radios[targetIdx];
const selState = getRadioSelectionState(targetOpt.ctrl, targetOpt.clickEl);
if (mode === 'probe') {
if (!contAny) {
return { action: 'waiting_radio_continue', count: total, readyState: document.readyState };
}
return {
action: 'found_radio_page',
total: total,
targetPos: targetPos,
alreadySelected: Boolean(selState.known && selState.selected),
stateKnown: Boolean(selState.known),
radioKind: targetOpt.kind,
radioLabel: targetOpt.label,
continueLabel: contAny.text,
continueLang: contAny.lang
};
}
if (mode === 'select') {
if (selState.known && selState.selected) {
return {
action: 'radio_selected',
alreadySelected: true,
stateKnown: true,
total: total,
targetPos: targetPos,
radioKind: targetOpt.kind,
radioLabel: targetOpt.label
};
}
const after = selectRadioOption(targetOpt);
return {
action: (!after.known || after.selected) ? 'radio_selected' : 'radio_not_selected',
alreadySelected: false,
stateKnown: Boolean(after.known),
selected: Boolean(after.selected),
total: total,
targetPos: targetPos,
radioKind: targetOpt.kind,
radioLabel: targetOpt.label
};
}
if (selState.known && !selState.selected) {
return {
action: 'radio_unselected',
total: total,
targetPos: targetPos
};
}
const contEnabled = findContinueButton(docs, continueEntries, false);
if (contEnabled) {
if (mode === 'submit_click') {
const pageUrlBefore = String(location.href || '');
const rawBefore = document.body ? (document.body.innerText || '') : '';
const pageSigBefore = norm(rawBefore).slice(0, 160);
fireRealClick(contEnabled.el);
return {
action: 'clicked_continue',
total: total,
targetPos: targetPos,
lang: contEnabled.lang,
text: contEnabled.text,
tag: contEnabled.tag,
pageUrl: pageUrlBefore,
pageSig: pageSigBefore
};
}
return {
action: 'found_continue',
total: total,
targetPos: targetPos,
lang: contEnabled.lang,
text: contEnabled.text,
tag: contEnabled.tag
};
}
return {
action: contAny ? 'continue_disabled' : 'waiting_continue',
total: total,
targetPos: targetPos,
readyState: document.readyState
};
"""
    return _build_js(body, lang_code, {"__RADIO_MODE__": json.dumps(str(mode))})
def _maintain_slot_webview_visibility(activity, slot, total_slots, tracker):
  now = time.monotonic()
  if now - tracker["last_attach_check"] < ATTACH_RETRY_SECONDS:
    return
  tracker["last_attach_check"] = now
  st = _get_slot_webview_state(activity, slot, total_slots)
  diag = str(st.get("diagnostic") or "")
  if diag and diag != tracker["last_diag"] and ("error" in diag.lower() or "http status" in diag.lower()):
    print(f"[{slot['label']}] WebView load diagnostic: {diag}")
    tracker["last_diag"] = diag
  if st.get("found") and not _is_blank_url(st.get("url", "")):
    if (not st.get("attached")) or st.get("dashboard_over") or (not st.get("shown")) or st.get("width", 0) <= 0:
      attach_res = _ensure_slot_webview_visible(
        activity, slot, total_slots, force=False
      )
      if attach_res.get("action") in ("attached_webview", "refreshed_split"):
        print(f"[{slot['label']}] Re-attached hidden WebView: {attach_res.get('action')}")
def _handle_cookie_click(slot, total_slots, cookie_click_js, info, wt_min, wt_max, stop_event):
  label = slot["label"]
  btn_text = info.get("text", "Cookie")
  _wait_random_wt(wt_min, wt_max, label, f"Cookie '{btn_text}'", stop_event)
  if stop_event.is_set():
    return False
  activity = _find_main_activity()
  if activity is None:
    return False
  click_res = _eval_js_for_slot(activity, slot, total_slots, cookie_click_js)
  if isinstance(click_res, dict) and click_res.get("action") == "clicked_cookie":
    print(
      f"[{label}] Clicked cookie button: '{click_res.get('text')}' "
      f"| pair={click_res.get('pair')} | tag={click_res.get('tag')}"
    )
    _sleep_interruptible(COOKIE_COOLDOWN_SECONDS, stop_event)
    return True
  return False
def _bound_deadline(target_dl, global_deadline):
  return global_deadline if (global_deadline is not None and global_deadline < target_dl) else target_dl
def _pick_try_click_method(reclick_num):
  if reclick_num <= 0:
    return "js"
  if reclick_num in (1, 2):
    return "native"
  if reclick_num == 3:
    return "js"
  return "native" if (reclick_num % 2 == 0) else "js"
def _click_and_dismiss_try_popup(
  slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
  scan_num, max_total_scans, budget
):
  label = slot["label"]
  cookie_js = _build_cookie_click_js(lang_code)
  state_js = _build_branch_1_1_try_action_js(lang_code, mode="state")
  click_js = _build_branch_1_1_try_action_js(lang_code, mode="click_js")
  coords_js = _build_branch_1_1_try_action_js(lang_code, mode="coords", scroll_if_needed=True)
  coords_ns_js = _build_branch_1_1_try_action_js(lang_code, mode="coords", scroll_if_needed=False)
  max_re = max(0, int(budget.get("max", BRANCH_1_1_TRY_MAX_RECLICKS)))
  last_txt, last_lang = "TRY", ""
  while not stop_event.is_set():
    if global_deadline is not None and time.monotonic() >= global_deadline:
      return "stopped"
    is_init = not bool(budget.get("initial_done", False))
    if not is_init:
      if int(budget.get("used", 0)) >= max_re:
        print(f"[{label}] WARNING: TRY popup '{last_txt}' stayed open after 1 + {max_re} re-click(s) (scan {scan_num}/{max_total_scans}). Stopping.")
        return "try_stuck"
      lo, hi = int(BRANCH_1_1_TRY_RECLICK_MIN_MS), int(BRANCH_1_1_TRY_RECLICK_MAX_MS)
      if lo > hi:
        lo, hi = hi, lo
      gap_ms = random.randint(max(0, lo), max(0, hi))
      next_num = int(budget.get("used", 0)) + 1
      print(f"[{label}] TRY popup '{last_txt}' still open -> waiting {gap_ms}ms before re-click {next_num}/{max_re}...")
      _sleep_interruptible(gap_ms / 1000.0, stop_event)
      if stop_event.is_set():
        return "stopped"
      act = _find_main_activity()
      if act is None:
        return "stopped"
      _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
      pre = _eval_js_for_slot(act, slot, total_slots, state_js)
      if isinstance(pre, dict):
        pa = pre.get("action")
        if pa == "found_cookie":
          _handle_cookie_click(slot, total_slots, cookie_js, pre, wt_min, wt_max, stop_event)
          continue
        if pa == "try_gone":
          return "dismissed"
        if pa == "loading":
          l_end = _bound_deadline(time.monotonic() + float(BRANCH_1_1_POPUP_CLOSE_TIMEOUT_SECONDS), global_deadline)
          while not stop_event.is_set() and time.monotonic() < l_end:
            _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
            act = _find_main_activity()
            if act is None:
              return "stopped"
            st = _eval_js_for_slot(act, slot, total_slots, state_js)
            if isinstance(st, dict) and st.get("action") == "try_gone":
              return "dismissed"
            if isinstance(st, dict) and st.get("action") == "try_still_open":
              break
            if isinstance(st, dict) and st.get("action") == "found_cookie":
              _handle_cookie_click(slot, total_slots, cookie_js, st, wt_min, wt_max, stop_event)
              l_end = _bound_deadline(time.monotonic() + float(BRANCH_1_1_POPUP_CLOSE_TIMEOUT_SECONDS), global_deadline)
          continue
        if pa == "try_still_open":
          last_txt, last_lang = str(pre.get("text") or last_txt), str(pre.get("lang") or last_lang)
    rc_num = 0 if is_init else (int(budget.get("used", 0)) + 1)
    method = _pick_try_click_method(rc_num)
    act = _find_main_activity()
    if act is None:
      return "stopped"
    _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
    clicked = False
    if method == "native":
      cr = _eval_js_for_slot(act, slot, total_slots, coords_js)
      if isinstance(cr, dict) and cr.get("action") == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_js, cr, wt_min, wt_max, stop_event)
        continue
      if isinstance(cr, dict) and cr.get("action") == "try_gone":
        return "try_vanished" if is_init else "dismissed"
      coords = cr.get("coords") if isinstance(cr, dict) else None
      if isinstance(cr, dict) and cr.get("action") == "try_coords":
        last_txt, last_lang = str(cr.get("text") or last_txt), str(cr.get("lang") or last_lang)
        if cr.get("scrolled") or (isinstance(coords, dict) and not coords.get("inView", True)):
          _sleep_interruptible(0.15, stop_event)
          act = _find_main_activity()
          if act is None:
            return "stopped"
          cr2 = _eval_js_for_slot(act, slot, total_slots, coords_ns_js)
          if isinstance(cr2, dict) and cr2.get("action") == "try_gone":
            return "try_vanished" if is_init else "dismissed"
          if isinstance(cr2, dict) and cr2.get("action") == "try_coords":
            coords = cr2.get("coords")
      tap = _native_tap_slot_css_coords(act, slot, total_slots, coords)
      if tap.get("ok"):
        budget["initial_done" if is_init else "used"] = True if is_init else rc_num
        tag = "initial" if is_init else f"re-click {rc_num}/{max_re}"
        print(f"[{label}] Tapped TRY [{last_lang}] '{last_txt}' (native_tap, {tag}, x={tap.get('vx')}, y={tap.get('vy')})")
        clicked = True
      else:
        print(f"[{label}] Native tap unavailable ({tap.get('error', 'err')}); falling back to js_single...")
        method = "js"
    if not clicked and method == "js":
      act = _find_main_activity()
      if act is None:
        return "stopped"
      cr = _eval_js_for_slot(act, slot, total_slots, click_js)
      if isinstance(cr, dict) and cr.get("action") == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_js, cr, wt_min, wt_max, stop_event)
        continue
      if isinstance(cr, dict) and cr.get("action") == "try_gone":
        return "try_vanished" if is_init else "dismissed"
      if isinstance(cr, dict) and cr.get("action") == "clicked_try":
        last_txt, last_lang = str(cr.get("text") or last_txt), str(cr.get("lang") or last_lang)
        budget["initial_done" if is_init else "used"] = True if is_init else rc_num
        tag = "initial" if is_init else f"re-click {rc_num}/{max_re}"
        print(f"[{label}] Clicked TRY [{last_lang}] '{last_txt}' (js_single, {tag}, target={cr.get('targetTag')})")
        clicked = True
      else:
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
    _sleep_interruptible(BRANCH_1_1_AFTER_TRY_SETTLE_SECONDS, stop_event)
    v_end = _bound_deadline(time.monotonic() + float(BRANCH_1_1_TRY_VERIFY_POLL_SECONDS), global_deadline)
    l_end = _bound_deadline(time.monotonic() + float(BRANCH_1_1_POPUP_CLOSE_TIMEOUT_SECONDS), global_deadline)
    saw_load = False
    while not stop_event.is_set():
      now = time.monotonic()
      if (not saw_load and now >= v_end) or now >= l_end:
        break
      act = _find_main_activity()
      if act is None:
        return "stopped"
      _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
      sr = _eval_js_for_slot(act, slot, total_slots, state_js)
      if not isinstance(sr, dict):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      sa = sr.get("action")
      if sa == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_js, sr, wt_min, wt_max, stop_event)
        v_end = _bound_deadline(time.monotonic() + float(BRANCH_1_1_TRY_VERIFY_POLL_SECONDS), global_deadline)
        l_end = _bound_deadline(time.monotonic() + float(BRANCH_1_1_POPUP_CLOSE_TIMEOUT_SECONDS), global_deadline)
        continue
      if sa == "try_gone":
        print(f"[{label}] TRY popup '{last_txt}' closed (initial + {int(budget.get('used', 0))} re-click(s)).")
        return "dismissed"
      if sa == "loading":
        saw_load = True
      elif sa == "try_still_open":
        saw_load = False
        last_txt = str(sr.get("text") or last_txt)
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return "stopped"
def _wait_branch_1_1_after_try(
  slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
  scan_num, max_total_scans, budget=None
):
  label = slot["label"]
  if budget is None:
    budget = {"used": 0, "max": max(0, int(BRANCH_1_1_TRY_MAX_RECLICKS)), "initial_done": True}
  cookie_js = _build_cookie_click_js(lang_code)
  post_try_js = _build_branch_1_1_post_try_js(lang_code)
  t_sec = float(BRANCH_1_1_POST_TRY_FORM_TIMEOUT_SECONDS)
  g_sec = float(BRANCH_1_1_POST_TRY_HARD_LOADING_GRACE_SECONDS)
  wait_dl = None
  hard_dl = _bound_deadline(time.monotonic() + t_sec + g_sec, global_deadline)
  last_info, last_err, last_note = None, None, None
  print(f"[{label}] After TRY closed: waiting for another + Continue + input before scan {scan_num + 1}/{max_total_scans} (or receive; timeout={t_sec}s)...")
  while not stop_event.is_set():
    now = time.monotonic()
    if (wait_dl is not None and now >= wait_dl) or now >= hard_dl:
      info = f" | url={last_info.get('url', '')} | inputs={last_info.get('inputs', last_info.get('inputCount', 0))} | cont={last_info.get('hasContinue', False)} | another={last_info.get('hasAnother', False)} | btns={last_info.get('btns', [])} | text='{str(last_info.get('sampleText') or '')[:80]}'" if last_info else f" (last={last_note or 'unknown'})"
      print(f"[{label}] WARNING: After TRY closed, neither (another+Continue+input) nor receive appeared within {t_sec}s. Stopping (no scan).{info}")
      return "post_try_timeout"
    act = _find_main_activity()
    if act is None:
      return "stopped"
    _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
    res = _eval_js_for_slot(act, slot, total_slots, post_try_js)
    if not isinstance(res, dict):
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if "error" in res and "action" not in res:
      if str(res["error"]) != last_err:
        print(f"[{label}] Post-TRY warning: {res['error']}")
        last_err = str(res["error"])
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    action = res.get("action")
    if action == "found_cookie":
      if _handle_cookie_click(slot, total_slots, cookie_js, res, wt_min, wt_max, stop_event):
        wait_dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
        hard_dl = _bound_deadline(time.monotonic() + t_sec + g_sec, global_deadline)
      last_err = None
      continue
    if action == "try_still_open":
      d_res = _click_and_dismiss_try_popup(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker, scan_num, max_total_scans, budget)
      if d_res in ("dismissed", "try_vanished"):
        wait_dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
        hard_dl = _bound_deadline(time.monotonic() + t_sec + g_sec, global_deadline)
        last_note = None
        continue
      return d_res
    if action == "loading":
      if last_note != "loading":
        print(f"[{label}] Waiting for refreshed challenge after TRY ({res.get('reason', 'loading')})...")
        last_note = "loading"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if action == "found_branch_1_1":
      print(f"[{label}] Branch 1.1 ready for scan {scan_num + 1}/{max_total_scans}: input({res.get('inputCount')}) + Continue '{res.get('continueText')}' + [{res.get('lang')}] '{res.get('text')}'.")
      return "ready_for_rescan"
    if action == "found_receive":
      print(f"[{label}] Branch 1.1 completed after TRY close: detected clickable receive button [{res.get('lang')}] '{res.get('text')}' (no click).")
      return "receive_found"
    if action in ("another_waiting_form", "waiting_form"):
      last_info = res
      if wait_dl is None:
        wait_dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
      if last_note != action:
        print(f"[{label}] Post-TRY waiting for full Branch 1.1 form ({action})...")
        last_note = action
    _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return "stopped"
def _wait_branch_1_1_result(
  slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
  scan_num, max_total_scans
):
  label = slot["label"]
  cookie_js = _build_cookie_click_js(lang_code)
  result_probe_js = _build_branch_1_1_result_probe_js(lang_code, click_try=False)
  _sleep_interruptible(BRANCH_1_1_RESULT_INITIAL_DELAY_SECONDS, stop_event)
  t_sec = float(BRANCH_1_1_RESULT_TIMEOUT_SECONDS)
  g_sec = float(BRANCH_1_1_RESULT_HARD_LOADING_GRACE_SECONDS)
  wait_dl = None
  hard_dl = _bound_deadline(time.monotonic() + t_sec + g_sec, global_deadline)
  last_info, last_err, last_note = None, None, None
  print(f"[{label}] Checking Branch 1.1 result (scan {scan_num}/{max_total_scans}): TRY vs receive (timeout={t_sec}s)...")
  while not stop_event.is_set():
    now = time.monotonic()
    if (wait_dl is not None and now >= wait_dl) or now >= hard_dl:
      info = f" | url={last_info.get('url', '')} | inputs={last_info.get('inputs', 0)} | cont={last_info.get('hasContinue', False)} | another={last_info.get('hasAnother', False)} | btns={last_info.get('btns', [])} | text='{str(last_info.get('sampleText') or '')[:80]}'" if last_info else f" (last={last_note or 'unknown'})"
      print(f"[{label}] WARNING: Neither TRY nor receive appeared within {t_sec}s (scan {scan_num}/{max_total_scans}). Stopping.{info}")
      return "result_timeout", None
    act = _find_main_activity()
    if act is None:
      return "stopped", None
    _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
    res = _eval_js_for_slot(act, slot, total_slots, result_probe_js)
    if not isinstance(res, dict):
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if "error" in res and "action" not in res:
      if str(res["error"]) != last_err:
        print(f"[{label}] Branch 1.1 result check warning: {res['error']}")
        last_err = str(res["error"])
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    action = res.get("action")
    if action == "found_cookie":
      if _handle_cookie_click(slot, total_slots, cookie_js, res, wt_min, wt_max, stop_event):
        wait_dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
        hard_dl = _bound_deadline(time.monotonic() + t_sec + g_sec, global_deadline)
      last_err = None
      continue
    if action == "found_try":
      t_text, t_lang, t_word = str(res.get("text") or "TRY"), str(res.get("lang") or ""), str(res.get("word") or "")
      if scan_num >= max_total_scans:
        print(f"[{label}] WARNING: TRY popup [{t_lang}] '{t_text}' (matched='{t_word}') appeared after final scan ({scan_num}/{max_total_scans}). Stopping.")
        return "try_limit_reached", None
      print(f"[{label}] Branch 1.1 TRY popup detected: [{t_lang}] '{t_text}' (modal={res.get('modalRank', 0)}, top={res.get('topmost', True)})")
      _wait_random_wt(wt_min, wt_max, label, f"TRY popup '{t_text}'", stop_event)
      if stop_event.is_set():
        return "stopped", None
      budget = {"used": 0, "max": max(0, int(BRANCH_1_1_TRY_MAX_RECLICKS)), "initial_done": False}
      d_res = _click_and_dismiss_try_popup(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker, scan_num, max_total_scans, budget)
      if d_res == "dismissed":
        return "retry_try", budget
      if d_res == "try_vanished":
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      return d_res, budget
    if action == "loading":
      if last_note != "loading":
        print(f"[{label}] Waiting for Branch 1.1 result to finish loading ({res.get('reason', 'loading')})...")
        last_note = "loading"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if action == "found_receive":
      print(f"[{label}] Branch 1.1 completed: detected clickable receive button [{res.get('lang')}] '{res.get('text')}' (scan {scan_num}/{max_total_scans}, no click).")
      return "receive_found", None
    if action == "waiting_result":
      last_info = res
      if wait_dl is None:
        wait_dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
      last_note = "waiting_result"
    _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return "stopped", None
def _run_branch_1_1_phase(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker):
  label = slot["label"]
  cookie_click_js = _build_cookie_click_js(lang_code)
  submit_probe_js = _build_branch_1_1_submit_js(lang_code, click_continue=False)
  submit_click_js = _build_branch_1_1_submit_js(lang_code, click_continue=True)
  max_total_scans = max(1, int(BRANCH_1_1_MAX_TOTAL_SCANS))
  for scan_num in range(1, max_total_scans + 1):
    if stop_event.is_set():
      return False
    cycle_deadline = time.monotonic() + float(BRANCH_1_1_TIMEOUT_SECONDS)
    if global_deadline is not None and global_deadline < cycle_deadline:
      cycle_deadline = global_deadline
    activity = _find_main_activity()
    if activity is not None:
      _maintain_slot_webview_visibility(activity, slot, total_slots, tracker)
    if activity is not None:
      pre = _eval_js_for_slot(activity, slot, total_slots, _build_cookie_probe_js(lang_code))
      if isinstance(pre, dict) and pre.get("action") == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_click_js, pre, wt_min, wt_max, stop_event)
    if scan_num > 1:
      print(f"[{label}] Branch 1.1 retry cycle {scan_num}/{max_total_scans}: clearing previous scan cache...")
      ok_clr, clr_err = _clear_extension_result(slot)
      if not ok_clr and _is_permanent_ext_error(clr_err):
        print(f"[{label}] Branch 1.1 stopped: {clr_err}")
        return False
    code, err = _scan_code_via_extension(slot, stop_event, cycle_deadline)
    if not code:
      print(f"[{label}] Branch 1.1 stopped (scan {scan_num}/{max_total_scans}): {err}")
      return False
    fill_js = _build_branch_1_1_fill_js(lang_code, code)
    code_filled = False
    refill_attempts = 0
    continue_clicked = False
    last_error = None
    last_notice = None
    while not stop_event.is_set():
      if time.monotonic() >= cycle_deadline:
        print(
          f"[{label}] Branch 1.1 timed out waiting for field/Continue "
          f"(scan {scan_num}/{max_total_scans}). Stopping."
        )
        return False
      activity = _find_main_activity()
      if activity is None:
        print(f"[{label}] MainActivity became unavailable; stopping.")
        return False
      _maintain_slot_webview_visibility(activity, slot, total_slots, tracker)
      if not code_filled:
        result = _eval_js_for_slot(activity, slot, total_slots, fill_js)
        if not isinstance(result, dict):
          _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
          continue
        if "error" in result and "action" not in result:
          err_txt = str(result.get("error"))
          if err_txt != last_error:
            print(f"[{label}] Branch 1.1 fill warning: {err_txt}")
            last_error = err_txt
          _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
          continue
        action = result.get("action")
        if action == "found_cookie":
          _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event)
          last_error = None
          continue
        if action == "filled_code" and result.get("filled"):
          val_now = str(result.get("inputValue") or "").strip()
          if val_now != code:
            print(
              f"[{label}] Branch 1.1 filled field (scan {scan_num}/{max_total_scans}): "
              f"'{val_now}' (scanned='{code}')"
            )
          else:
            print(
              f"[{label}] Branch 1.1 filled field above Continue "
              f"(scan {scan_num}/{max_total_scans}): '{val_now}'"
            )
          code_filled = True
          last_notice = None
          low_ms = int(BRANCH_1_1_AFTER_FILL_MIN_MS)
          high_ms = int(BRANCH_1_1_AFTER_FILL_MAX_MS)
          if low_ms > high_ms:
            low_ms, high_ms = high_ms, low_ms
          fill_delay_ms = random.randint(max(0, low_ms), max(0, high_ms))
          print(
            f"[{label}] Branch 1.1 waiting {fill_delay_ms}ms after filling code "
            f"(scan {scan_num}/{max_total_scans}) before clicking Continue..."
          )
          _sleep_interruptible(fill_delay_ms / 1000.0, stop_event)
          continue
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      result = _eval_js_for_slot(activity, slot, total_slots, submit_probe_js)
      if not isinstance(result, dict):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      if "error" in result and "action" not in result:
        err_txt = str(result.get("error"))
        if err_txt != last_error:
          print(f"[{label}] Branch 1.1 Continue check warning: {err_txt}")
          last_error = err_txt
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      action = result.get("action")
      if action == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event)
        continue
      if action == "needs_refill":
        if refill_attempts < MAX_REFILL_ATTEMPTS:
          refill_attempts += 1
          print(
            f"[{label}] Branch 1.1 input cleared; re-filling same code "
            f"(attempt {refill_attempts}/{MAX_REFILL_ATTEMPTS})..."
          )
          code_filled = False
          continue
        print(f"[{label}] Branch 1.1 error: input stayed empty after re-fill attempts.")
        return False
      if action == "found_continue":
        if stop_event.is_set():
          return False
        activity = _find_main_activity()
        if activity is None:
          print(f"[{label}] MainActivity became unavailable; stopping.")
          return False
        click_res = _eval_js_for_slot(activity, slot, total_slots, submit_click_js)
        if isinstance(click_res, dict) and click_res.get("action") == "found_cookie":
          _handle_cookie_click(slot, total_slots, cookie_click_js, click_res, wt_min, wt_max, stop_event)
          continue
        if isinstance(click_res, dict) and click_res.get("action") == "needs_refill":
          if refill_attempts < MAX_REFILL_ATTEMPTS:
            refill_attempts += 1
            code_filled = False
            continue
          print(f"[{label}] Branch 1.1 error: input cleared before Continue click.")
          return False
        if isinstance(click_res, dict) and click_res.get("action") == "clicked_continue":
          print(
            f"[{label}] Branch 1.1 (scan {scan_num}/{max_total_scans}): "
            f"Entered '{click_res.get('inputValue')}' -> "
            f"Clicked Continue [{click_res.get('lang')}] '{click_res.get('text')}' "
            f"| tag={click_res.get('tag')}"
          )
          continue_clicked = True
          break
      if action == "continue_disabled" and last_notice != "disabled":
        print(
          f"[{label}] Branch 1.1 Continue button is disabled; waiting for it to enable..."
        )
        last_notice = "disabled"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
    if not continue_clicked:
      return False
    outcome, budget = _wait_branch_1_1_result(
      slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
      scan_num=scan_num, max_total_scans=max_total_scans
    )
    if outcome == "receive_found":
      return True
    if outcome == "retry_try":
      post_out = _wait_branch_1_1_after_try(
        slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
        scan_num=scan_num, max_total_scans=max_total_scans, budget=budget
      )
      if post_out == "ready_for_rescan":
        continue
      if post_out == "receive_found":
        return True
      return False
    return False
  return False
def _clear_profile_data_and_close_tabs(slot):
  pid, label = slot["profile_id"], slot["label"]
  p = nexa.profile(pid)
  cleared = False
  try:
    cleared = bool(p.clear_data())
    print(f"[{label}] Cleared profile data for '{pid}' (ok={cleared}).")
  except Exception as exc:
    print(f"[{label}] Profile clear_data warning for '{pid}': {exc}")
  closed = 0
  try:
    prev_cnt = int(p.tab_count)
    cur_cnt = prev_cnt
    for _ in range(min(20, max(0, prev_cnt))):
      p.close_tab(index=-1)
      closed += 1
      time.sleep(0.15)
      cur_cnt = int(p.tab_count)
      if cur_cnt <= 0 or cur_cnt >= prev_cnt:
        break
      prev_cnt = cur_cnt
    print(f"[{label}] Closed tab step done for '{pid}' (calls={closed}, remaining={cur_cnt}).")
  except Exception as exc:
    print(f"[{label}] Profile close_tab note for '{pid}': {exc}")
  return cleared
def _reset_and_reload_slot_after_branch_2(slot, total_slots, url, res_cfg, stop_event, tracker, proxy_gate=None, split_proxy_on=False, user_agent="", ua_name="Aura Custom UA"):
  pid, label = slot["profile_id"], slot["label"]
  _sleep_interruptible(BRANCH_2_POST_CLEAR_DELAY_SECONDS, stop_event)
  if stop_event.is_set():
    return False
  act = _find_main_activity()
  if act is None:
    print(f"[{label}] MainActivity unavailable during Branch 2 reload; stopping.")
    return False
  if total_slots == 1:
    if split_proxy_on and proxy_gate is not None:
      try:
        nexa.proxy.disable(pid)
        proxy_gate.reset()
        print(f"[{label}] [Split Proxy] Disabled for Branch 2 restart (Direct until Radio page).")
      except Exception as exc:
        print(f"[{label}] [Split Proxy] Branch 2 disable warning: {exc}")
    _select_and_apply_w1_on_display(act, pid, window_index=0)
  if isinstance(res_cfg, dict):
    try:
      nexa.resolution.apply(
        int(res_cfg.get("res_width", DEFAULT_RESOLUTION_WIDTH)),
        int(res_cfg.get("res_height", DEFAULT_RESOLUTION_HEIGHT)),
        dpr=float(res_cfg.get("res_dpr", DEFAULT_RESOLUTION_DPR)),
        zoom=int(res_cfg.get("res_zoom", DEFAULT_RESOLUTION_ZOOM)),
        profile_id=pid,
      )
    except Exception as exc:
      print(f"[{label}] Resolution re-apply note after Branch 2: {exc}")
  if str(user_agent or "").strip():
    _apply_user_agent_to_slots([slot], user_agent, ua_name=ua_name)
  tracker["last_attach_check"] = 0.0
  tracker["last_diag"] = ""
  _load_link_in_slot(act, slot, total_slots, url, stop_event)
  return not stop_event.is_set()
def _wait_after_branch_3_for_branch_1(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker):
  label = slot["label"]
  cookie_js = _build_cookie_click_js(lang_code)
  probe_js = _build_branch1_js(lang_code, click_branch=False, mode="after_branch_3")
  click_js = _build_branch1_js(lang_code, click_branch=True, mode="after_branch_3")
  _sleep_interruptible(BRANCH_INITIAL_DELAY_SECONDS, stop_event)
  t_sec = float(BRANCH_3_AFTER_ROW_TIMEOUT_SECONDS)
  dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
  last_err, last_info = None, None
  print(f"[{label}] After Branch 3 row click: scanning ONLY for Branch 1 ('another') for up to {t_sec}s...")
  while not stop_event.is_set():
    if time.monotonic() >= dl:
      info = f" | url={last_info.get('url', '')} | btns={last_info.get('btns', [])} | text='{str(last_info.get('sampleText') or '')[:80]}'" if last_info else ""
      print(f"[{label}] WARNING: Branch 1 ('another') did not appear within {t_sec}s after Branch 3 bottom row click. Stopping slot.{info}")
      return None
    act = _find_main_activity()
    if act is None:
      print(f"[{label}] MainActivity became unavailable; stopping.")
      return None
    _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
    res = _eval_js_for_slot(act, slot, total_slots, probe_js)
    if not isinstance(res, dict):
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if "error" in res and "action" not in res:
      if str(res["error"]) != last_err:
        print(f"[{label}] Post-Branch-3 check warning: {res['error']}")
        last_err = str(res["error"])
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    action = res.get("action")
    if action == "waiting_branch":
      last_info = res
    elif action == "found_cookie":
      if _handle_cookie_click(slot, total_slots, cookie_js, res, wt_min, wt_max, stop_event):
        dl = _bound_deadline(time.monotonic() + t_sec, global_deadline)
      last_err = None
      continue
    elif action == "found_branch_1":
      b_text = res.get("text", "")
      print(f"[{label}] Branch 1 selected (from Branch 3): [{res.get('lang')}] '{b_text}' (matched='{res.get('word')}')")
      _wait_random_wt(wt_min, wt_max, label, f"Branch 1 '{b_text}'", stop_event)
      if stop_event.is_set():
        return None
      act = _find_main_activity()
      if act is None:
        print(f"[{label}] MainActivity became unavailable; stopping.")
        return None
      cr = _eval_js_for_slot(act, slot, total_slots, click_js)
      if isinstance(cr, dict) and cr.get("action") == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_js, cr, wt_min, wt_max, stop_event)
        continue
      if isinstance(cr, dict) and cr.get("action") == "clicked_branch_1":
        print(f"[{label}] Clicked Branch 1 [{cr.get('lang')}] '{cr.get('text')}' | tag={cr.get('tag')}")
        return "branch_1"
    _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return None
def _click_and_verify_branch_3(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker, init_url="", init_sig=""):
  label = slot["label"]
  cookie_js = _build_cookie_click_js(lang_code)
  probe_js = _build_branch1_js(lang_code, mode="auto")
  c_mid_js = _build_branch1_js(lang_code, mode="branch_3_coords", scroll_if_needed=True, x_ratio=0.5)
  c_mid_ns = _build_branch1_js(lang_code, mode="branch_3_coords", scroll_if_needed=False, x_ratio=0.5)
  c_lft_js = _build_branch1_js(lang_code, mode="branch_3_coords", scroll_if_needed=True, x_ratio=0.35)
  c_lft_ns = _build_branch1_js(lang_code, mode="branch_3_coords", scroll_if_needed=False, x_ratio=0.35)
  js_clk = _build_branch1_js(lang_code, mode="click_branch_3")
  max_att = max(1, int(BRANCH_3_CLICK_MAX_ATTEMPTS))
  base_url, base_sig = str(init_url or ""), str(init_sig or "")
  for att in range(1, max_att + 1):
    if stop_event.is_set():
      return None
    if global_deadline is not None and time.monotonic() >= global_deadline:
      print(f"[{label}] Global timeout reached before Branch 3 click attempt {att}/{max_att}.")
      return None
    if att == 1:
      method, c_js, c_ns_js = "native", c_mid_js, c_mid_ns
    elif att == 2:
      method, c_js, c_ns_js = "native", c_lft_js, c_lft_ns
    else:
      method, c_js, c_ns_js = "js_real", None, None
    act = _find_main_activity()
    if act is None:
      print(f"[{label}] MainActivity became unavailable; stopping.")
      return None
    _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
    did_click = False
    if method == "native":
      cr = _eval_js_for_slot(act, slot, total_slots, c_js)
      if not isinstance(cr, dict) or ("error" in cr and "action" not in cr):
        print(f"[{label}] Branch 3 coords warning (attempt {att}/{max_att}): {cr}; falling back to js_real...")
        method = "js_real"
      else:
        ca = cr.get("action")
        if ca == "found_cookie":
          _handle_cookie_click(slot, total_slots, cookie_js, cr, wt_min, wt_max, stop_event)
          return "retry_outer"
        if ca == "found_branch_2":
          print(f"[{label}] Branch 2 selected before Branch 3 tap: [{cr.get('lang')}] '{cr.get('text')}' — NOT clicking 'Try'.")
          return "branch_2"
        if ca == "found_branch_1":
          print(f"[{label}] Branch 1 ('another') appeared before Branch 3 tap; switching to Branch 1.")
          return "retry_outer"
        if ca == "branch_3_coords":
          base_url = base_url or str(cr.get("url") or "")
          base_sig = base_sig or str(cr.get("sig") or "")
          coords = cr.get("coords")
          total_r, r_txt, xr = int(cr.get("total", 0) or 0), str(cr.get("text") or ""), cr.get("xRatio", 0.5)
          if cr.get("scrolled") or (isinstance(coords, dict) and not coords.get("inView", True)):
            _sleep_interruptible(0.15, stop_event)
            if stop_event.is_set():
              return None
            act = _find_main_activity()
            if act is None:
              return None
            cr2 = _eval_js_for_slot(act, slot, total_slots, c_ns_js)
            if not isinstance(cr2, dict) or ("error" in cr2 and "action" not in cr2):
              print(f"[{label}] Branch 3 re-read coords warning: {cr2}")
            else:
              ca2 = cr2.get("action")
              if ca2 == "found_cookie":
                _handle_cookie_click(slot, total_slots, cookie_js, cr2, wt_min, wt_max, stop_event)
                return "retry_outer"
              if ca2 == "found_branch_2":
                print(f"[{label}] Branch 2 selected after scroll: [{cr2.get('lang')}] '{cr2.get('text')}' — NOT clicking 'Try'.")
                return "branch_2"
              if ca2 == "found_branch_1":
                print(f"[{label}] Branch 1 ('another') appeared after scroll; switching to Branch 1.")
                return "retry_outer"
              if ca2 == "branch_3_coords":
                coords = cr2.get("coords")
                xr = cr2.get("xRatio", xr)
                base_url = base_url or str(cr2.get("url") or "")
                base_sig = base_sig or str(cr2.get("sig") or "")
              else:
                print(f"[{label}] Branch 3 post-scroll state changed: action='{ca2}' | reason='{cr2.get('reason', '')}' | url={cr2.get('url', '')}")
                return "retry_outer"
          tap = _native_tap_slot_css_coords(act, slot, total_slots, coords)
          if tap.get("ok"):
            print(f"[{label}] Tapped Branch 3 bottom row #{total_r}/{total_r} '{r_txt}' (native_tap, attempt {att}/{max_att}, xr={xr}, x={tap.get('vx')}, y={tap.get('vy')}, down={tap.get('down')}, up={tap.get('up')})")
            did_click = True
          else:
            print(f"[{label}] Branch 3 native tap unavailable (attempt {att}/{max_att}, err={tap.get('error')}, x={tap.get('vx')}, y={tap.get('vy')}, down={tap.get('down')}, up={tap.get('up')}); falling back to js_real...")
            method = "js_real"
        else:
          print(f"[{label}] Branch 3 pre-tap state changed (attempt {att}/{max_att}): action='{ca}' | reason='{cr.get('reason', '')}' | url={cr.get('url', '')} | btns={cr.get('btns', [])}")
          return "retry_outer"
    if not did_click and method == "js_real":
      act = _find_main_activity()
      if act is None:
        return None
      cr = _eval_js_for_slot(act, slot, total_slots, js_clk)
      if not isinstance(cr, dict) or ("error" in cr and "action" not in cr):
        print(f"[{label}] Branch 3 js_real warning (attempt {att}/{max_att}): {cr}")
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      ca = cr.get("action")
      if ca == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_js, cr, wt_min, wt_max, stop_event)
        return "retry_outer"
      if ca == "found_branch_2":
        print(f"[{label}] Branch 2 selected before Branch 3 js_real: [{cr.get('lang')}] '{cr.get('text')}' — NOT clicking 'Try'.")
        return "branch_2"
      if ca == "found_branch_1":
        print(f"[{label}] Branch 1 ('another') appeared before Branch 3 js_real; switching to Branch 1.")
        return "retry_outer"
      if ca == "clicked_branch_3":
        base_url = base_url or str(cr.get("url") or "")
        base_sig = base_sig or str(cr.get("sig") or "")
        print(f"[{label}] Clicked Branch 3 bottom row #{cr.get('total')}/{cr.get('total')} '{cr.get('text')}' (js_real, attempt {att}/{max_att}, tag={cr.get('tag')})")
        did_click = True
      else:
        print(f"[{label}] Branch 3 js_real unexpected action='{ca}' (attempt {att}/{max_att}) | reason='{cr.get('reason', '')}' | url={cr.get('url', '')} | btns={cr.get('btns', [])}")
        return "retry_outer"
    if not did_click:
      continue
    _sleep_interruptible(0.4, stop_event)
    v_end = _bound_deadline(time.monotonic() + float(BRANCH_3_VERIFY_WAIT_SECONDS), global_deadline)
    l_end = _bound_deadline(time.monotonic() + float(BRANCH_3_VERIFY_LOADING_WAIT_SECONDS), global_deadline)
    saw_load = False
    while not stop_event.is_set():
      now = time.monotonic()
      if (not saw_load and now >= v_end) or now >= l_end:
        break
      act = _find_main_activity()
      if act is None:
        return None
      _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
      sr = _eval_js_for_slot(act, slot, total_slots, probe_js)
      if not isinstance(sr, dict):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      if "error" in sr and "action" not in sr:
        print(f"[{label}] Branch 3 verify warning: {sr.get('error')}")
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      sa = sr.get("action")
      cur_url, cur_sig = str(sr.get("url") or ""), str(sr.get("sig") or "")
      url_chg = bool(base_url and cur_url and cur_url != base_url)
      sig_chg = bool(base_sig and cur_sig and cur_sig != base_sig)
      if sa == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_js, sr, wt_min, wt_max, stop_event)
        v_end = _bound_deadline(time.monotonic() + float(BRANCH_3_VERIFY_WAIT_SECONDS), global_deadline)
        l_end = _bound_deadline(time.monotonic() + float(BRANCH_3_VERIFY_LOADING_WAIT_SECONDS), global_deadline)
        continue
      if sa == "found_branch_1":
        print(f"[{label}] Branch 3 click verified -> Branch 1 ('another') appeared (attempt {att}/{max_att}).")
        return "proceed_to_b1"
      if sa in ("waiting_branch", "found_branch_2"):
        print(f"[{label}] Branch 3 click verified (rows closed; url_changed={url_chg}, sig_changed={sig_chg}, attempt {att}/{max_att}).")
        return "proceed_to_b1"
      if sa == "loading":
        if not saw_load:
          print(f"[{label}] Branch 3 click triggered loading ({sr.get('reason', 'loading')})...")
          saw_load = True
      elif sa == "found_branch_3":
        if url_chg:
          print(f"[{label}] Branch 3 click navigated to new URL -> checking for 'another'...")
          return "proceed_to_b1"
        saw_load = False
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
    if saw_load:
      print(f"[{label}] Branch 3 still loading after {BRANCH_3_VERIFY_LOADING_WAIT_SECONDS}s -> handing off to 'another' scan...")
      return "proceed_to_b1"
    if att < max_att:
      print(f"[{label}] Branch 3 rows still visible after attempt {att}/{max_att} (url unchanged); retrying...")
  print(f"[{label}] WARNING: Branch 3 rows still visible after {max_att} attempt(s); checking for delayed 'another'...")
  return "proceed_to_b1"
def _run_branch_1_phase(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker):
  label = slot["label"]
  cookie_click_js = _build_cookie_click_js(lang_code)
  probe_js = _build_branch1_js(lang_code, click_branch=False, mode="auto")
  click_b1_js = _build_branch1_js(lang_code, click_branch=True, mode="auto")
  _sleep_interruptible(BRANCH_INITIAL_DELAY_SECONDS, stop_event)
  dl = _bound_deadline(time.monotonic() + float(BRANCH_TIMEOUT_SECONDS), global_deadline)
  last_err, last_info, b3_seen_at = None, None, None
  print(f"[{label}] Scanning for Branch 1 ('another'), Branch 2 ('Try'), or Branch 3 (2-5 rows) for up to {BRANCH_TIMEOUT_SECONDS}s...")
  b3_miss = 0
  while not stop_event.is_set():
    if time.monotonic() >= dl:
      info = f" | url={last_info.get('url', '')} | btns={last_info.get('btns', [])} | text='{str(last_info.get('sampleText') or '')[:80]}'" if last_info else ""
      print(f"[{label}] WARNING: Branch 1 ('another'), Branch 2 ('Try'), or Branch 3 (rows) did not appear within {BRANCH_TIMEOUT_SECONDS}s. Stopping.{info}")
      return None
    act = _find_main_activity()
    if act is None:
      print(f"[{label}] MainActivity became unavailable; stopping.")
      return None
    _maintain_slot_webview_visibility(act, slot, total_slots, tracker)
    res = _eval_js_for_slot(act, slot, total_slots, probe_js)
    if not isinstance(res, dict):
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if "error" in res and "action" not in res:
      if str(res["error"]) != last_err:
        print(f"[{label}] Branch check warning: {res['error']}")
        last_err = str(res["error"])
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    action = res.get("action")
    if action != "found_branch_3":
      b3_seen_at = None
    if action == "waiting_branch":
      last_info = res
      if not res.get("hasB3Kw"):
        b3_miss += 1
        if b3_miss <= int(BRANCH_3_READ_RETRIES):
          print(f"[{label}] Branch 3 keyword read-retry {b3_miss}/{BRANCH_3_READ_RETRIES} (no Choose/your match yet)...")
    elif action == "found_cookie":
      if _handle_cookie_click(slot, total_slots, cookie_click_js, res, wt_min, wt_max, stop_event):
        dl = _bound_deadline(time.monotonic() + float(BRANCH_TIMEOUT_SECONDS), global_deadline)
      last_err = None
      continue
    elif action == "found_branch_2":
      print(f"[{label}] Branch 2 selected: [{res.get('lang')}] '{res.get('text')}' (matched='{res.get('word')}', modal={res.get('modalRank', 0)}, top={res.get('topmost', True)}) — NOT clicking 'Try'.")
      return "branch_2"
    elif action == "found_branch_1":
      b_text = res.get("text", "")
      print(f"[{label}] Branch 1 selected: [{res.get('lang')}] '{b_text}' (matched='{res.get('word')}')")
      _wait_random_wt(wt_min, wt_max, label, f"Branch 1 '{b_text}'", stop_event)
      if stop_event.is_set():
        return None
      act = _find_main_activity()
      if act is None:
        print(f"[{label}] MainActivity became unavailable; stopping.")
        return None
      click_res = _eval_js_for_slot(act, slot, total_slots, click_b1_js)
      if isinstance(click_res, dict) and click_res.get("action") == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_click_js, click_res, wt_min, wt_max, stop_event)
        continue
      if isinstance(click_res, dict) and click_res.get("action") == "found_branch_2":
        print(f"[{label}] Branch 2 selected before Branch 1 click: [{click_res.get('lang')}] '{click_res.get('text')}' (matched='{click_res.get('word')}') — NOT clicking 'Try'.")
        return "branch_2"
      if isinstance(click_res, dict) and click_res.get("action") == "clicked_branch_1":
        print(f"[{label}] Clicked Branch 1 [{click_res.get('lang')}] '{click_res.get('text')}' | tag={click_res.get('tag')}")
        return "branch_1"
    elif action == "found_branch_3":
      now = time.monotonic()
      if b3_seen_at is None:
        b3_seen_at = now
        _sleep_interruptible(min(float(BRANCH_3_SETTLE_SECONDS), POLL_INTERVAL_SECONDS), stop_event)
        continue
      if (now - b3_seen_at) < float(BRANCH_3_SETTLE_SECONDS):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      total_rows = int(res.get("total", 0) or 0)
      r_text = str(res.get("text") or "")
      print(f"[{label}] Branch 3 selected: {total_rows} row(s) card (styled={res.get('styledCard')}, pass={res.get('pass')}) -> bottom row #{total_rows}/{total_rows} '{r_text}'")
      _wait_random_wt(wt_min, wt_max, label, f"Branch 3 bottom row #{total_rows}/{total_rows} '{r_text}'", stop_event)
      if stop_event.is_set():
        return None
      b3_out = _click_and_verify_branch_3(
        slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
        init_url=str(res.get("url") or ""), init_sig=str(res.get("sig") or "")
      )
      if b3_out == "proceed_to_b1":
        return _wait_after_branch_3_for_branch_1(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker)
      if b3_out == "branch_2":
        return "branch_2"
      if b3_out == "retry_outer":
        b3_seen_at = None
        continue
      return None
    _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return None
def _run_post_radio_branch_phase(
  slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker,
  prev_radio_url="", prev_radio_sig=""
):
  label = slot["label"]
  cookie_click_js = _build_cookie_click_js(lang_code)
  probe_js = _build_post_radio_probe_js(lang_code, prev_url=prev_radio_url, prev_sig=prev_radio_sig)
  _sleep_interruptible(POST_RADIO_INITIAL_DELAY_SECONDS, stop_event)
  deadline = time.monotonic() + float(POST_RADIO_TIMEOUT_SECONDS)
  if global_deadline is not None and global_deadline < deadline:
    deadline = global_deadline
  other_page_first_seen = None
  other_page_kind = None
  controls_settle_reset_done = False
  last_other_info = None
  last_error = None
  last_notice = None
  print(
    f"[{label}] After Radio Continue: checking for Branch 1.1 "
    f"(input + Continue + 'another') vs Branch 1.2 (other page)..."
  )
  while not stop_event.is_set():
    if time.monotonic() >= deadline:
      if last_notice == "another_waiting":
        print(
          f"[{label}] 'another' appeared after Radio Continue, but input + Continue "
          f"did not finish rendering within {POST_RADIO_TIMEOUT_SECONDS}s. Stopping (did not click 'another')."
        )
      elif last_notice == "still_radio":
        print(
          f"[{label}] Page remained on the Radio screen after {POST_RADIO_TIMEOUT_SECONDS}s. Stopping."
        )
      elif last_notice == "loading":
        print(
          f"[{label}] Post-Radio page stayed in loading state after {POST_RADIO_TIMEOUT_SECONDS}s. Stopping."
        )
      else:
        print(
          f"[{label}] Post-Radio page did not settle within {POST_RADIO_TIMEOUT_SECONDS}s. Stopping."
        )
      return None
    activity = _find_main_activity()
    if activity is None:
      print(f"[{label}] MainActivity became unavailable; stopping.")
      return None
    _maintain_slot_webview_visibility(activity, slot, total_slots, tracker)
    result = _eval_js_for_slot(activity, slot, total_slots, probe_js)
    if not isinstance(result, dict):
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if "error" in result and "action" not in result:
      err = str(result.get("error"))
      if err != last_error:
        print(f"[{label}] Post-Radio check warning: {err}")
        last_error = err
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    action = result.get("action")
    if action == "found_cookie":
      clicked = _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event)
      if clicked:
        other_page_first_seen = None
        other_page_kind = None
        controls_settle_reset_done = False
        last_other_info = None
        deadline = time.monotonic() + float(POST_RADIO_TIMEOUT_SECONDS)
        if global_deadline is not None and global_deadline < deadline:
          deadline = global_deadline
      last_error = None
      continue
    if action == "found_branch_1_1":
      print(
        f"[{label}] Branch 1.1 selected: input({result.get('inputCount')}) + "
        f"Continue '{result.get('continueText')}' + [{result.get('lang')}] "
        f"'{result.get('text')}' (matched='{result.get('word')}') — "
        f"NOT clicking 'another'; starting silent {EXT_ID} scan..."
      )
      _run_branch_1_1_phase(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker)
      return "branch_1_1"
    if action == "another_waiting_form":
      other_page_first_seen = None
      other_page_kind = None
      last_other_info = None
      if last_notice != "another_waiting":
        print(
          f"[{label}] Detected '{result.get('text')}' after Radio Continue; "
          f"waiting for input + Continue (inputs={result.get('inputCount')}, "
          f"hasContinue={result.get('hasContinue')})..."
        )
        last_notice = "another_waiting"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if action == "still_radio_page":
      other_page_first_seen = None
      other_page_kind = None
      last_other_info = None
      if last_notice != "still_radio":
        print(f"[{label}] Waiting for navigation away from Radio page...")
        last_notice = "still_radio"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if action == "loading":
      other_page_first_seen = None
      other_page_kind = None
      last_other_info = None
      if last_notice != "loading":
        reason = str(result.get("reason") or "loading")
        sample = str(result.get("sampleText") or "").strip()[:50]
        detail = f"{reason}: '{sample}'" if sample and reason == "loading_text" else reason
        print(f"[{label}] Waiting for page to finish loading ({detail})...")
        last_notice = "loading"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if action == "other_page":
      last_other_info = result
      inputs_cnt = int(result.get("inputs", 0) or 0)
      has_cont = bool(result.get("hasContinue", False))
      btns_cnt = int(result.get("buttons", 0) or 0)
      has_controls = (inputs_cnt > 0) or has_cont or (btns_cnt > 0)
      cur_kind = "controls" if has_controls else "empty"
      settle_sec = float(
        BRANCH_1_2_SETTLE_SECONDS if has_controls else BRANCH_1_2_EMPTY_SETTLE_SECONDS
      )
      if other_page_first_seen is None:
        other_page_first_seen = time.monotonic()
        other_page_kind = cur_kind
        if has_controls:
          print(
            f"[{label}] Different page detected (no 'another'); waiting "
            f"{settle_sec}s for late Branch 1.1 elements..."
          )
        else:
          print(
            f"[{label}] Non-interactive page detected (no 'another', buttons=0); waiting "
            f"{settle_sec}s for late Branch 1.1 elements..."
          )
        last_notice = f"settle_{cur_kind}"
      elif other_page_kind == "empty" and cur_kind == "controls" and not controls_settle_reset_done:
        controls_settle_reset_done = True
        other_page_first_seen = time.monotonic()
        other_page_kind = cur_kind
        print(
          f"[{label}] Page controls appeared (no 'another' yet); waiting "
          f"{settle_sec}s for late Branch 1.1 elements..."
        )
        last_notice = "settle_controls"
      else:
        other_page_kind = cur_kind
      if (time.monotonic() - other_page_first_seen) >= settle_sec:
        snippet = str(last_other_info.get("sampleText") or "")[:90]
        print(
          f"[{label}] Branch 1.2 detected (non-'another' page after Radio Continue). "
          f"Stopping for now. | url={last_other_info.get('url', '')} | "
          f"inputs={inputs_cnt} | continue={has_cont} | buttons={btns_cnt} | "
          f"text='{snippet}'"
        )
        return "branch_1_2"
    _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return None
def _run_radio_continue_phase(slot, total_slots, lang_code, wt_min, wt_max, global_deadline, stop_event, tracker, proxy_gate=None):
  label = slot["label"]
  cookie_click_js = _build_cookie_click_js(lang_code)
  probe_js = _build_radio_js(lang_code, mode="probe")
  select_js = _build_radio_js(lang_code, mode="select")
  submit_probe_js = _build_radio_js(lang_code, mode="submit_probe")
  submit_click_js = _build_radio_js(lang_code, mode="submit_click")
  _sleep_interruptible(RADIO_INITIAL_DELAY_SECONDS, stop_event)
  radio_deadline = time.monotonic() + float(RADIO_TIMEOUT_SECONDS)
  if global_deadline is not None and global_deadline < radio_deadline:
    radio_deadline = global_deadline
  radio_selected = False
  select_retries = 0
  last_error = None
  last_notice = None
  print(
    f"[{label}] Scanning for radio options (2nd from bottom) + Continue "
    f"for up to {RADIO_TIMEOUT_SECONDS}s..."
  )
  while not stop_event.is_set():
    if time.monotonic() >= radio_deadline:
      print(f"[{label}] Radio/Continue page not completed within {RADIO_TIMEOUT_SECONDS}s. Stopping.")
      return False
    activity = _find_main_activity()
    if activity is None:
      print(f"[{label}] MainActivity became unavailable; stopping.")
      return False
    _maintain_slot_webview_visibility(activity, slot, total_slots, tracker)
    if not radio_selected:
      result = _eval_js_for_slot(activity, slot, total_slots, probe_js)
      if not isinstance(result, dict):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      if "error" in result and "action" not in result:
        err = str(result.get("error"))
        if err != last_error:
          print(f"[{label}] Radio check warning: {err}")
          last_error = err
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      action = result.get("action")
      if action == "found_cookie":
        clicked = _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event)
        if clicked:
          radio_deadline = time.monotonic() + float(RADIO_TIMEOUT_SECONDS)
          if global_deadline is not None and global_deadline < radio_deadline:
            radio_deadline = global_deadline
        last_error = None
        continue
      if action == "found_radio_page":
        if proxy_gate is not None and proxy_gate.enabled:
          gate_t0 = time.monotonic()
          proxy_gate.ensure_active(label, slot["profile_id"])
          if stop_event.is_set():
            return False
          if time.monotonic() - gate_t0 >= 0.5:
            radio_deadline = time.monotonic() + float(RADIO_TIMEOUT_SECONDS)
            if global_deadline is not None and global_deadline < radio_deadline:
              radio_deadline = global_deadline
        total = result.get("total", 0)
        target_pos = result.get("targetPos", 0)
        radio_kind = result.get("radioKind", "")
        if result.get("alreadySelected"):
          print(
            f"[{label}] Found {total} radio options -> 2nd from bottom "
            f"(#{target_pos}/{total}, {radio_kind}) is already selected."
          )
          radio_selected = True
          last_notice = None
          continue
        _wait_random_wt(
          wt_min, wt_max, label, f"Radio #{target_pos}/{total} (2nd from bottom)", stop_event
        )
        if stop_event.is_set():
          return False
        activity = _find_main_activity()
        if activity is None:
          print(f"[{label}] MainActivity became unavailable; stopping.")
          return False
        sel_res = _eval_js_for_slot(activity, slot, total_slots, select_js)
        if isinstance(sel_res, dict) and sel_res.get("action") == "found_cookie":
          _handle_cookie_click(slot, total_slots, cookie_click_js, sel_res, wt_min, wt_max, stop_event)
          continue
        if isinstance(sel_res, dict) and sel_res.get("action") == "radio_selected":
          note = "" if sel_res.get("stateKnown") else " (state attr not exposed)"
          print(
            f"[{label}] Selected radio #{sel_res.get('targetPos')}/{sel_res.get('total')} "
            f"(2nd from bottom, {sel_res.get('radioKind')}){note}"
          )
          radio_selected = True
          last_notice = None
          _sleep_interruptible(AFTER_RADIO_DELAY_SECONDS, stop_event)
          continue
        if isinstance(sel_res, dict) and sel_res.get("action") == "radio_not_selected":
          select_retries += 1
          print(
            f"[{label}] Radio click did not register checked state "
            f"(retry {select_retries}/{MAX_RADIO_SELECT_RETRIES})..."
          )
          if select_retries >= MAX_RADIO_SELECT_RETRIES:
            print(f"[{label}] Stopping: unable to confirm 2nd-from-bottom radio selection.")
            return False
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    result = _eval_js_for_slot(activity, slot, total_slots, submit_probe_js)
    if not isinstance(result, dict):
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    if "error" in result and "action" not in result:
      err = str(result.get("error"))
      if err != last_error:
        print(f"[{label}] Radio Continue check warning: {err}")
        last_error = err
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
      continue
    action = result.get("action")
    if action == "found_cookie":
      clicked = _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event)
      if clicked:
        radio_deadline = time.monotonic() + float(RADIO_TIMEOUT_SECONDS)
        if global_deadline is not None and global_deadline < radio_deadline:
          radio_deadline = global_deadline
      continue
    if action == "radio_unselected":
      select_retries += 1
      if select_retries <= MAX_RADIO_SELECT_RETRIES:
        print(
          f"[{label}] Radio selection cleared; re-selecting 2nd from bottom "
          f"(retry {select_retries}/{MAX_RADIO_SELECT_RETRIES})..."
        )
        radio_selected = False
        continue
      print(f"[{label}] Stopping: 2nd-from-bottom radio selection did not persist.")
      return False
    if action == "found_continue":
      if proxy_gate is not None and proxy_gate.enabled:
        proxy_gate.ensure_active(label, slot["profile_id"])
        if stop_event.is_set():
          return False
      c_text = result.get("text", "Continue")
      target_pos = result.get("targetPos", 0)
      total = result.get("total", 0)
      _wait_random_wt(
        wt_min, wt_max, label, f"Continue '{c_text}' (after radio #{target_pos}/{total})", stop_event
      )
      if stop_event.is_set():
        return False
      activity = _find_main_activity()
      if activity is None:
        print(f"[{label}] MainActivity became unavailable; stopping.")
        return False
      click_res = _eval_js_for_slot(activity, slot, total_slots, submit_click_js)
      if isinstance(click_res, dict) and click_res.get("action") == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_click_js, click_res, wt_min, wt_max, stop_event)
        continue
      if isinstance(click_res, dict) and click_res.get("action") == "radio_unselected":
        select_retries += 1
        if select_retries <= MAX_RADIO_SELECT_RETRIES:
          radio_selected = False
          continue
        print(f"[{label}] Stopping: radio unselected before Continue click.")
        return False
      if isinstance(click_res, dict) and click_res.get("action") == "clicked_continue":
        print(
          f"[{label}] Radio #{click_res.get('targetPos')}/{click_res.get('total')} -> "
          f"Clicked Continue [{click_res.get('lang')}] '{click_res.get('text')}' "
          f"| tag={click_res.get('tag')}"
        )
        return {
          "ok": True,
          "page_url": str(click_res.get("pageUrl") or ""),
          "page_sig": str(click_res.get("pageSig") or ""),
        }
    if action == "continue_disabled" and last_notice != "disabled":
      print(f"[{label}] Continue button is disabled on radio page; waiting for it to enable...")
      last_notice = "disabled"
    _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
  return False
def _run_manual_slot(slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, proxy_gate=None, url="", res_cfg=None, split_proxy_on=False, user_agent="", ua_name="Aura Custom UA"):
  label = slot["label"]
  cookie_click_js = _build_cookie_click_js(lang_code)
  probe_js = _build_manual_step_js(lang_code, click_continue=False)
  click_js = _build_manual_step_js(lang_code, click_continue=True)
  tracker = {"last_attach_check": 0.0, "last_diag": ""}
  attempt = 0
  while not stop_event.is_set():
    attempt += 1
    last_digits_notice, last_error, continue_clicked = None, None, False
    print(f"[{label}] [Attempt #{attempt}] Number OFF (Manual): watching for all-cookies button and {MIN_DIGITS}+ digit input...")
    while not stop_event.is_set():
      if deadline is not None and time.monotonic() >= deadline:
        print(f"[{label}] Timed out waiting for completion.")
        return
      activity = _find_main_activity()
      if activity is None:
        print(f"[{label}] MainActivity became unavailable; stopping.")
        return
      _maintain_slot_webview_visibility(activity, slot, total_slots, tracker)
      result = _eval_js_for_slot(activity, slot, total_slots, probe_js)
      if not isinstance(result, dict):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      if "error" in result and "action" not in result:
        err = str(result.get("error"))
        if err != last_error:
          print(f"[{label}] DOM check warning: {err}")
          last_error = err
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      action = result.get("action")
      if action == "found_cookie":
        _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event)
        last_error = None
        continue
      if action == "found_continue":
        c_text = result.get("text", "Continue")
        c_digits = result.get("digits", MIN_DIGITS)
        _wait_random_wt(wt_min, wt_max, label, f"Continue '{c_text}' ({c_digits} digits)", stop_event)
        if stop_event.is_set():
          return
        activity = _find_main_activity()
        if activity is None:
          print(f"[{label}] MainActivity became unavailable; stopping.")
          return
        click_res = _eval_js_for_slot(activity, slot, total_slots, click_js)
        if isinstance(click_res, dict) and click_res.get("action") == "found_cookie":
          _handle_cookie_click(slot, total_slots, cookie_click_js, click_res, wt_min, wt_max, stop_event)
          continue
        if isinstance(click_res, dict) and click_res.get("action") == "clicked_continue":
          print(f"[{label}] Detected {click_res.get('digits')} digits -> Clicked Continue [{click_res.get('lang')}] '{click_res.get('text')}' | tag={click_res.get('tag')}")
          continue_clicked = True
          break
      if action == "digits_waiting_continue":
        digits = result.get("digits")
        if digits != last_digits_notice:
          print(f"[{label}] Detected {digits} digits; waiting for enabled Continue button...")
          last_digits_notice = digits
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
    if not continue_clicked or stop_event.is_set():
      return
    branch = _run_branch_1_phase(slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, tracker)
    if branch == "branch_2" and not stop_event.is_set():
      _clear_profile_data_and_close_tabs(slot)
      if not url:
        print(f"[{label}] Branch 2 cleanup done (no reload URL set). Stopping slot.")
        return
      if deadline is not None and time.monotonic() >= deadline:
        print(f"[{label}] Timed out after Branch 2 cleanup.")
        return
      print(f"[{label}] Branch 2 loop: reloading link for manual input (next attempt #{attempt + 1})...")
      if not _reset_and_reload_slot_after_branch_2(slot, total_slots, url, res_cfg, stop_event, tracker, proxy_gate=proxy_gate, split_proxy_on=split_proxy_on, user_agent=user_agent, ua_name=ua_name):
        return
      continue
    if branch == "branch_1" and not stop_event.is_set():
      radio_res = _run_radio_continue_phase(slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, tracker, proxy_gate=proxy_gate)
      if isinstance(radio_res, dict) and radio_res.get("ok") and not stop_event.is_set():
        _run_post_radio_branch_phase(
          slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, tracker,
          prev_radio_url=radio_res.get("page_url", ""), prev_radio_sig=radio_res.get("page_sig", ""),
        )
    return
def _run_number_auto_slot(slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, proxy_gate=None, url="", res_cfg=None, split_proxy_on=False, user_agent="", ua_name="Aura Custom UA"):
  label = slot["label"]
  cookie_click_js = _build_cookie_click_js(lang_code)
  probe_js = _build_number_probe_js(lang_code)
  submit_probe_js = _build_number_submit_js(lang_code, click_continue=False)
  submit_click_js = _build_number_submit_js(lang_code, click_continue=True)
  tracker = {"last_attach_check": 0.0, "last_diag": ""}
  attempt = 0
  while not stop_event.is_set():
    attempt += 1
    fill_js, cookie_clicked, form_first_seen = None, False, None
    claimed_idx, claimed_number, number_filled = None, "", False
    refill_attempts, last_error, last_notice, continue_clicked = 0, None, None, False
    print(f"[{label}] [Attempt #{attempt}] Number ON (E-Voult Auto): watching for cookie banner and input field + Continue...")
    while not stop_event.is_set():
      if deadline is not None and time.monotonic() >= deadline:
        print(f"[{label}] Timed out waiting for completion.")
        return
      activity = _find_main_activity()
      if activity is None:
        print(f"[{label}] MainActivity became unavailable; stopping.")
        return
      _maintain_slot_webview_visibility(activity, slot, total_slots, tracker)
      if not claimed_number:
        result = _eval_js_for_slot(activity, slot, total_slots, probe_js)
        if not isinstance(result, dict):
          _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
          continue
        if "error" in result and "action" not in result:
          err = str(result.get("error"))
          if err != last_error:
            print(f"[{label}] DOM check warning: {err}")
            last_error = err
          _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
          continue
        action = result.get("action")
        if action == "found_cookie":
          if _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event):
            cookie_clicked, form_first_seen = True, None
          last_error = None
          continue
        if action == "ready_to_fill":
          can_proceed = False
          if cookie_clicked:
            can_proceed = True
          elif form_first_seen is None:
            form_first_seen = time.monotonic()
            if last_notice != "grace":
              print(f"[{label}] Input field detected; waiting {COOKIE_GRACE_SECONDS}s for possible late cookie banner...")
              last_notice = "grace"
          elif (time.monotonic() - form_first_seen) >= COOKIE_GRACE_SECONDS:
            can_proceed = True
          if can_proceed:
            late_check = _eval_js_for_slot(activity, slot, total_slots, probe_js)
            if isinstance(late_check, dict) and late_check.get("action") == "found_cookie":
              if _handle_cookie_click(slot, total_slots, cookie_click_js, late_check, wt_min, wt_max, stop_event):
                cookie_clicked, form_first_seen = True, None
              continue
            if isinstance(late_check, dict) and late_check.get("action") == "ready_to_fill":
              idx, val = _claim_next_n_number()
              if not val:
                print(f"[{label}] No 'N' state number left in E-Voult (Number). Stopping slot.")
                return
              claimed_idx, claimed_number = idx, val
              fill_js = _build_number_fill_js(lang_code, claimed_number)
              print(f"[{label}] Claimed E-Voult Number (marked N -> U): '{claimed_number}' (idx={idx})")
              continue
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      if not number_filled:
        result = _eval_js_for_slot(activity, slot, total_slots, fill_js)
        if not isinstance(result, dict):
          _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
          continue
        if "error" in result and "action" not in result:
          err = str(result.get("error"))
          if err != last_error:
            print(f"[{label}] Fill warning: {err}")
            last_error = err
          _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
          continue
        action = result.get("action")
        if action == "found_cookie":
          if _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event):
            cookie_clicked = True
          continue
        if action == "filled_number" and result.get("filled"):
          print(f"[{label}] Filled Number into field: '{result.get('inputValue')}'")
          number_filled, last_notice = True, None
          _sleep_interruptible(AFTER_FILL_DELAY_SECONDS, stop_event)
          continue
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      result = _eval_js_for_slot(activity, slot, total_slots, submit_probe_js)
      if not isinstance(result, dict):
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      if "error" in result and "action" not in result:
        err = str(result.get("error"))
        if err != last_error:
          print(f"[{label}] Submit check warning: {err}")
          last_error = err
        _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
        continue
      action = result.get("action")
      if action == "found_cookie":
        if _handle_cookie_click(slot, total_slots, cookie_click_js, result, wt_min, wt_max, stop_event):
          cookie_clicked = True
        continue
      if action == "needs_refill":
        if refill_attempts < MAX_REFILL_ATTEMPTS:
          refill_attempts += 1
          print(f"[{label}] Input cleared after update; re-filling same number (attempt {refill_attempts})...")
          number_filled = False
          continue
        print(f"[{label}] Error: Input field stayed empty after repeated re-fill attempts.")
        return
      if action == "found_continue":
        c_text = result.get("text", "Continue")
        _wait_random_wt(wt_min, wt_max, label, f"Continue '{c_text}'", stop_event)
        if stop_event.is_set():
          return
        activity = _find_main_activity()
        if activity is None:
          print(f"[{label}] MainActivity became unavailable; stopping.")
          return
        click_res = _eval_js_for_slot(activity, slot, total_slots, submit_click_js)
        if isinstance(click_res, dict) and click_res.get("action") == "found_cookie":
          if _handle_cookie_click(slot, total_slots, cookie_click_js, click_res, wt_min, wt_max, stop_event):
            cookie_clicked = True
          continue
        if isinstance(click_res, dict) and click_res.get("action") == "needs_refill":
          if refill_attempts < MAX_REFILL_ATTEMPTS:
            refill_attempts += 1
            number_filled = False
            continue
          print(f"[{label}] Error: Input field cleared before Continue click.")
          return
        if isinstance(click_res, dict) and click_res.get("action") == "clicked_continue":
          print(f"[{label}] Entered E-Voult Number '{click_res.get('inputValue')}' -> Clicked Continue [{click_res.get('lang')}] '{click_res.get('text')}' | tag={click_res.get('tag')}")
          continue_clicked = True
          break
      if action == "continue_disabled" and last_notice != "disabled":
        print(f"[{label}] Continue button is currently disabled; waiting for it to enable...")
        last_notice = "disabled"
      _sleep_interruptible(POLL_INTERVAL_SECONDS, stop_event)
    if not continue_clicked or stop_event.is_set():
      return
    branch = _run_branch_1_phase(slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, tracker)
    if branch == "branch_2" and not stop_event.is_set():
      ok_f, f_idx = _mark_evoult_number_status(claimed_number, "F", preferred_idx=claimed_idx)
      if ok_f:
        print(f"[{label}] Marked E-Voult Number '{claimed_number}' (idx={f_idx}) U -> F.")
      else:
        print(f"[{label}] WARNING: Could not mark E-Voult Number '{claimed_number}' as F.")
      _clear_profile_data_and_close_tabs(slot)
      rem_n = _count_n_numbers()
      if rem_n == 0:
        print(f"[{label}] No 'N' state number left in E-Voult (Number) after Branch 2 cleanup. Stopping slot.")
        return
      if not url:
        print(f"[{label}] Branch 2 cleanup done (no reload URL set). Stopping slot.")
        return
      if deadline is not None and time.monotonic() >= deadline:
        print(f"[{label}] Timed out after Branch 2 cleanup.")
        return
      print(f"[{label}] Branch 2 loop: {rem_n} 'N' number(s) left -> reloading link for attempt #{attempt + 1}...")
      if not _reset_and_reload_slot_after_branch_2(slot, total_slots, url, res_cfg, stop_event, tracker, proxy_gate=proxy_gate, split_proxy_on=split_proxy_on, user_agent=user_agent, ua_name=ua_name):
        return
      continue
    if branch == "branch_1" and not stop_event.is_set():
      radio_res = _run_radio_continue_phase(slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, tracker, proxy_gate=proxy_gate)
      if isinstance(radio_res, dict) and radio_res.get("ok") and not stop_event.is_set():
        _run_post_radio_branch_phase(
          slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event, tracker,
          prev_radio_url=radio_res.get("page_url", ""), prev_radio_sig=radio_res.get("page_sig", ""),
        )
    return
def _setup_profiles_and_load(activity, cfg, url, stop_event):
  lang_code = str(cfg.get("lang_code", DEFAULT_LANGUAGE) or "fr-FR").strip()
  ua_name = str(cfg.get("ua_name", DEFAULT_UA_NAME) or "UA1").strip()
  user_agent = str(cfg.get("user_agent", "") or "").strip()
  created_slots = []
  if not cfg["advanced_enabled"]:
    nexa.advanced.enable(False)
    prof = nexa.profiles.create_main(proxy_on=False)
    pid = str(prof.get("id", "")).strip() if isinstance(prof, dict) else ""
    pname = (
      str(prof.get("name", "New Profile")).strip()
      if isinstance(prof, dict)
      else "New Profile"
    )
    if not pid:
      print("Failed to create new Main Profile.")
      return []
    nexa.profiles.assign_to_window(pid, window=1)
    time.sleep(0.25)
    _select_and_apply_w1_on_display(activity, pid, window_index=0)
    created_slots.append({"window": 1, "profile_id": pid, "label": f"W1 ({pname})"})
  else:
    win_count = int(cfg["window_count"])
    layout_mode = str(cfg["layout"])
    orientation = str(cfg["orientation"])
    ext_floating = bool(cfg["external_floating"])
    nexa.advanced.enable(True)
    nexa.advanced.set_layout(layout_mode)
    nexa.advanced.set_window_count(win_count)
    if win_count == 2 and layout_mode == "fixed":
      nexa.advanced.set_two_window_orientation(orientation)
    time.sleep(0.3)
    for w in range(1, win_count + 1):
      prof = nexa.profiles.create_main(proxy_on=False)
      pid = str(prof.get("id", "")).strip() if isinstance(prof, dict) else ""
      pname = (
        str(prof.get("name", f"Profile {w}")).strip()
        if isinstance(prof, dict)
        else f"Profile {w}"
      )
      if not pid:
        print(f"Failed to create new Main Profile for Window {w}.")
        continue
      nexa.profiles.assign_to_window(pid, window=w)
      created_slots.append(
        {"window": w, "profile_id": pid, "label": f"W{w} ({pname})"}
      )
    if created_slots:
      _select_and_apply_w1_on_display(
        activity, created_slots[0]["profile_id"], window_index=0
      )
      time.sleep(0.4)
    if win_count == 1 and ext_floating:
      try:
        nexa.advanced.set_external_floating(True)
        nexa.advanced.open_external_floating()
      except Exception as exc:
        print(f"External floating note: {exc}")
  if not created_slots:
    return []
  if cfg.get("split_proxy_enabled"):
    try:
      first_pid = created_slots[0]["profile_id"]
      dis_res = nexa.proxy.disable(first_pid)
      print(
        f"[Split Proxy] Disabled for startup (Direct until Radio page) | "
        f"status={dis_res.get('status') if isinstance(dis_res, dict) else dis_res}"
      )
    except Exception as exc:
      print(f"[Split Proxy] Startup disable warning: {exc}")
  for slot in created_slots:
    try:
      nexa.profile(slot["profile_id"]).set_language(lang_code)
    except Exception as exc:
      print(f"[{slot['label']}] Language apply warning: {exc}")
  time.sleep(1.5)
  res_w = int(cfg.get("res_width", DEFAULT_RESOLUTION_WIDTH))
  res_h = int(cfg.get("res_height", DEFAULT_RESOLUTION_HEIGHT))
  res_dpr = float(cfg.get("res_dpr", DEFAULT_RESOLUTION_DPR))
  res_zoom = int(cfg.get("res_zoom", DEFAULT_RESOLUTION_ZOOM))
  res_name = str(cfg.get("res_name", DEFAULT_RESOLUTION_NAME))
  for slot in created_slots:
    try:
      nexa.resolution.apply(
        res_w, res_h, dpr=res_dpr, zoom=res_zoom, profile_id=slot["profile_id"]
      )
      print(f"[{slot['label']}] Applied Resolution: {res_name}")
    except Exception as exc:
      print(f"[{slot['label']}] Resolution apply warning: {exc}")
  if user_agent:
    _apply_user_agent_to_slots(created_slots, user_agent, ua_name=ua_name)
  _select_and_apply_w1_on_display(
    activity, created_slots[0]["profile_id"], window_index=0
  )
  total_slots = len(created_slots)
  for slot in created_slots:
    if stop_event.is_set():
      break
    _load_link_in_slot(activity, slot, total_slots, url, stop_event)
  return created_slots
def main():
  print("[Init] Starting Nexa Automation Setup...")
  activity = _find_main_activity()
  if activity is None:
    print("Error: MainActivity not found.")
    return
  available_n = _count_n_numbers()
  proxy_info = _get_global_proxy_info()
  cfg = prompt_setup_gui(activity, available_n_count=available_n, proxy_info=proxy_info)
  if not cfg.get("submitted"):
    print("Cancelled.")
    return
  link_name = str(cfg.get("link_name", DEFAULT_LINK_NAME) or "link1").strip()
  url = _normalize_link(cfg.get("link", ""))
  if not url:
    print(f"No link configured for '{link_name}'. Fill its URL inside LINKS.")
    return
  ua_name = str(cfg.get("ua_name", DEFAULT_UA_NAME) or "UA1").strip()
  user_agent = str(cfg.get("user_agent", "") or "").strip()
  split_proxy_on = bool(cfg.get("split_proxy_enabled", DEFAULT_SPLIT_PROXY))
  selected_proxy_id = ""
  selected_proxy_name = ""
  if split_proxy_on:
    proxy_info = _get_global_proxy_info()
    if not proxy_info.get("configured"):
      reason = proxy_info.get("error") or "No Global Proxy selected."
      print(
        f"Error: Split Proxy is ON, but no Global Proxy is configured in Proxy Manager ({reason}). "
        "Select a Global Proxy in Proxy Manager or turn Split Proxy OFF."
      )
      return
    selected_proxy_id = str(proxy_info.get("id") or "")
    selected_proxy_name = str(proxy_info.get("name") or "Global Proxy")
  wt_min, wt_max = parse_wt_range(cfg.get("wt", DEFAULT_WT))
  number_on = bool(cfg.get("number_enabled", True))
  available_n = _count_n_numbers() if number_on else 0
  if number_on and available_n == 0:
    print("Error: Number is ON, but no 'N' state entry exists in E-Voult (Number).")
    return
  lang_code = str(cfg.get("lang_code", DEFAULT_LANGUAGE) or "fr-FR").strip()
  res_label = str(cfg.get("res_name", DEFAULT_RESOLUTION_NAME)).strip()
  if cfg["advanced_enabled"]:
    split_summary = (
      f"ON ({cfg['window_count']}W, {cfg['layout']}"
      + (
        f", {cfg['orientation']}"
        if cfg["window_count"] == 2 and cfg["layout"] == "fixed"
        else ""
      )
      + (", ext-float" if cfg["window_count"] == 1 and cfg["external_floating"] else "")
      + ")"
    )
  else:
    split_summary = "OFF (New Profile)"
  proxy_summary = (
    f"ON ({selected_proxy_name})" if split_proxy_on else "OFF (untouched)"
  )
  ua_summary = f"{ua_name} ({len(user_agent)} chars)" if user_agent else f"{ua_name} (empty)"
  print(
    f"Split: {split_summary} | Lang: {lang_code} | Res: {res_label} | "
    f"UA: {ua_summary} | Proxy: {proxy_summary} | Number: {'ON' if number_on else 'OFF'} | "
    f"WT: {wt_min}ms-{wt_max}ms | Link: {link_name} ({url})"
  )
  if EXT_RESET_INSTANCES_ON_START:
    _reset_extension_instances(EXT_ID)
  stop_event = threading.Event()
  proxy_gate = _ProxyGate(
    enabled=split_proxy_on,
    proxy_id=selected_proxy_id,
    proxy_name=selected_proxy_name,
    stop_event=stop_event,
  )
  created_slots = _setup_profiles_and_load(activity, cfg, url, stop_event)
  if not created_slots:
    print("No profile windows created.")
    return
  total_slots = len(created_slots)
  if number_on and available_n < total_slots:
    print(
      f"Warning: Only {available_n} 'N' number(s) available for {total_slots} window(s)."
    )
  deadline = (
    None
    if WAIT_TIMEOUT_SECONDS is None
    else time.monotonic() + float(WAIT_TIMEOUT_SECONDS)
  )
  res_cfg = {
    "res_width": int(cfg.get("res_width", DEFAULT_RESOLUTION_WIDTH)),
    "res_height": int(cfg.get("res_height", DEFAULT_RESOLUTION_HEIGHT)),
    "res_dpr": float(cfg.get("res_dpr", DEFAULT_RESOLUTION_DPR)),
    "res_zoom": int(cfg.get("res_zoom", DEFAULT_RESOLUTION_ZOOM)),
  }
  def run_slot(slot):
    if number_on:
      _run_number_auto_slot(
        slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event,
        proxy_gate=proxy_gate, url=url, res_cfg=res_cfg, split_proxy_on=split_proxy_on,
        user_agent=user_agent, ua_name=ua_name,
      )
    else:
      _run_manual_slot(
        slot, total_slots, lang_code, wt_min, wt_max, deadline, stop_event,
        proxy_gate=proxy_gate, url=url, res_cfg=res_cfg, split_proxy_on=split_proxy_on,
        user_agent=user_agent, ua_name=ua_name,
      )
  try:
    if total_slots == 1:
      run_slot(created_slots[0])
    else:
      print(f"Running {total_slots} windows in parallel...")
      threads = []
      for slot in created_slots:
        t = threading.Thread(target=run_slot, args=(slot,), daemon=True)
        threads.append(t)
        t.start()
      while any(t.is_alive() for t in threads):
        time.sleep(0.2)
  except KeyboardInterrupt:
    stop_event.set()
    print("Stop requested; shutting down window tasks...")
    raise
  print("Done.")
if __name__ == "__main__":
    main()
