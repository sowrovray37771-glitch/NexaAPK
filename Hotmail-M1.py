import json
import random
import re
import threading
import time
import urllib.parse
from java import dynamic_proxy, jarray, jclass
import nexa

# ==============================================================================
# PRE-FILLED INPUTS (Edit here before running, or change inside the GUI popup)
# ==============================================================================
DEFAULT_LINK_1 = "https://m.facebook.com/mreg?e_token=Abpf3iDzAbj4q17I7NC4rJ-TkV15jGPtAHq3Wou49l8NyytK-K1Txr9eH0ZWcTvRym-3vwb3Z87t2w&d_hash=6E24F30CBB03072BA1FB5B827DF08B74&cid=256002347743983&app_version=318&tg=201&cct=1&src=0"         # Link Slot 1 (e.g. "https://www.studystream.live/")
DEFAULT_LINK_2 = "https://m.facebook.com/mreg?e_token=AboDeZvR9xKRzraATg9O44INDnRlDJ9r1nIuZWiNUF_JJF5xYJPfqM8poZELfHy_rd5H7dbUNUiMFA&d_hash=1DBE086C61E6891E9A40F6CD43BEA40E&cid=256002347743983&app_version=318&tg=201&cct=1&src=0"         # Link Slot 2
DEFAULT_LINK_3 = "https://m.facebook.com/mreg?e_token=AboMNQxXqXmWnKAP8IGJzXrHW4DTZQuu0OLCPjWYgqxq5a_XiqH863uM0SW6zZA7bS36oBBY2Ufc0g&d_hash=138FA386FC330CFB2940041C4E958655&cid=256002347743983&app_version=318&tg=201&cct=1&src=0&soft=hjk"         # Link Slot 3
DEFAULT_LINK_4 = "https://m.facebook.com/mreg?e_token=AbpzzyEc_2sE55XqdWE2NeytJPhVFyfDYAe2gSLbC_VQsMCzgeHFKAlF6WsXLFyDSc-yn4R96DON5w&d_hash=14F4C3DDEA17D65B5F7FB70ECCA1FC39&cid=256002347743983&app_version=318&tg=201&cct=1&src=0&soft=hjk"         # Link Slot 4
DEFAULT_LINK_5 = "https://m.facebook.com/mreg?e_token=Abr3Ls0t49EQe6m_DT30_594ZvPzyHdC8e3oGmQEU2cJC_YLNuZcFp9_7R9I4rh2kOdJO-5Td8SdFw&d_hash=3425CB5956094D919D6A2E44326A409B&cid=256002347743983&app_version=318&tg=201&cct=1&src=0&soft=hjk"         # Link Slot 5
DEFAULT_LINK_6 = "https://m.facebook.com/mreg?e_token=AbpsPkT7nLuY950C-nrBLjKiFhUYKxR8CBDC9wuDnHJMKKkT4_2_PWzbdwW2jePuiDER0qbobPnaow&d_hash=4AE93C6BE7784CACBB11CF965C465D07&cid=256002347743983&app_version=320&tg=201&cct=1&src=0&soft=hjk"         # Link Slot 6
DEFAULT_LINK_7 = "https://m.facebook.com/mreg?e_token=AbqDfJKYTHSUwcLTYiOJ1mBHcKQ14H8KUxl0lfj0YtToNcGy1eKq9OhHe50kOquwBDsBVmw6EqhepA&d_hash=6293C371354C616F1FCB4BB3A4A2947D&cid=256002347743983&app_version=320&tg=201&cct=1&src=0&soft=hjk"         # Link Slot 7
DEFAULT_LINK_8 = "https://m.facebook.com/mreg?e_token=Abo4ajMGR9Yf7QO_CSqO-qurrdjGIChNSj5YqbZJRb5D61C10PQA3WAG1ADq8QK7Yvg6sSQfrwZaeQ&d_hash=E11DF43AD5BE56C17C333CE3294B608A&cid=256002347743983&app_version=320&tg=201&cct=1&src=0&soft=hjk"         # Link Slot 8
DEFAULT_LINK_9 = "https://m.facebook.com/mreg?e_token=Abpv1Fwzv55CKyS4ZXrksI81pIE-_Y2-RjMLiIuCiafwPz0QkgmNvtaYeFLnVVVhfd4ZWzn4Z8yAOw&d_hash=309CBD526D969E5AA366CCAF9C4A4141&cid=256002347743983&app_version=320&tg=201&cct=1&src=0"         # Link Slot 9
DEFAULT_LINK_10 = "https://m.facebook.com/mreg?e_token=Abr96t1lceVxBMPb-nPdE4AgzJNTOhCuzkhDOQDbRcFpa-69X-nzv8oY0rMbABP47Sy7pC6UAKSM3w&d_hash=00AB1E82319873018FFC585E795B5251&cid=256002347743983&app_version=320&tg=201&cct=1&src=0"        # Link Slot 10
DEFAULT_LINK_SLOT = 1       # Default selected link slot: 1 to 10
DEFAULT_UA_1 = "Mozilla/5.0 (Linux; Android 9; SM-A205YN Build/PPR1.180610.011; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/80.0.3987.99 Mobile Safari/537.36 [FBAN/DiscoverApp;FBAV/2.0.0.0.1266;]"           # UA Slot 1 (e.g. "Mozilla/5.0 (Linux; Android 13; ...)")
DEFAULT_UA_2 = "Mozilla/5.0 (Linux; Android 16; motorola edge 50 fusion Build/W1UUIS36H.110-42-6; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/159.0.8154.107 Mobile Safari/537.36Compare Browsers"           # UA Slot 2
DEFAULT_UA_3 = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_7_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/21H221 Safari/604.1 [FBAN/FBIOS;FBAV/566.1.0.59.72;FBBV/998154334;FBDV/iPhone12,1;FBMD/iPhone;FBSN/iOS;FBSV/17.7.2;FBSS/2;FBID/phone;FBLC/en_GB;FBOP/5;FBRV/1002909427;IABMV/1];FBNV/1"           # UA Slot 3
DEFAULT_UA_SLOT = 1         # Default selected slot: 1, 2, or 3
DEFAULT_LANGUAGE = "fr-FR"  # Default: "fr-FR" (France - Francais)
DEFAULT_WT = "400-1500"     # Default Wait Time range in ms (e.g. "400-1500" or "400ms-1500ms")
DEFAULT_HMAIL = True        # Default Hmail toggle: True = ON (E-Voult Auto), False = OFF (Manual Detect)
DEFAULT_PSS = True          # Default pss toggle: True = ON (Log P Auto), False = OFF (Manual Detect > 5 chars)
DEFAULT_GENDER = "R"        # Selector mode: "F" = 1st, "M" = 2nd, "R" = Random (50/50)
DEFAULT_EXEC_MODE = "Syn"   # Execution mode: "Syn" = Synchronous (sequential), "Asyn" = Asynchronous (independent parallel)
DEFAULT_GRAPH = True        # Default Graph toggle: True = ON (requires Hmail ON), False = OFF
GRAPH_EXT_ID = "graph_mail_reader_v5"  # Custom extension ID (auto-detected if different)
GRAPH_POLL_SECONDS = 5.0    # Re-run readMail every 5 seconds until code is found
GRAPH_TIMEOUT_SECONDS = 90.0
COOKIE_GRACE_SECONDS = 3.5  # Wait time for late cookie popup if form appears first
PAGE_TIMEOUT_SECONDS = 25.0
MANUAL_EMAIL_TIMEOUT_SECONDS = 120.0
MANUAL_PSS_TIMEOUT_SECONDS = 120.0
# ==============================================================================

EMAIL_REGEX = re.compile(r"^[^@\\s]+@[^@\\s]+\.[^@\\s]+$")

FIRST_WORDS = [
    "Auden", "Arden", "Tatum", "Sawyer", "Bellamy", "Briar", "Blair", "Rory",
    "Campbell", "Cedar", "Cove", "Darcy", "Sloan", "Ellery", "Dakota", "Kendall",
    "Fallon", "Fenn", "Finch", "Greer", "Hollis", "Indigo", "Joss", "Reese",
    "Keaton", "Lane", "Larkin", "Lennox", "Linden", "Marlowe", "Merritt", "Arlo",
    "Navy", "Winter", "Palmer", "Perry", "Devon", "Quincy", "Hayden", "Lyric",
    "Cassidy", "Spencer", "Salem", "Scout", "Shiloh", "Sinclair", "Sol", "Sutton",
    "Teagan", "Wren",
]

SECOND_WORDS = [
    "Auden", "Arden", "Tatum", "Sawyer", "Bellamy", "Briar", "Blair", "Rory",
    "Campbell", "Cedar", "Cove", "Darcy", "Sloan", "Ellery", "Dakota", "Kendall",
    "Fallon", "Fenn", "Finch", "Greer", "Hollis", "Indigo", "Joss", "Reese",
    "Keaton", "Lane", "Larkin", "Lennox", "Linden", "Marlowe", "Merritt", "Arlo",
    "Navy", "Winter", "Palmer", "Perry", "Devon", "Quincy", "Hayden", "Lyric",
    "Cassidy", "Spencer", "Salem", "Scout", "Shiloh", "Sinclair", "Sol", "Sutton",
    "Teagan", "Wren",
]

COOKIE_WORD_PAIRS = {
    "en": [("cookie", "all")],
    "bn": [("কুকি", "সব")],
    "as": [("কুকি", "সকলো")],
    "hi": [("कुकी", "सभी")],
    "ne": [("कुकी", "सबै")],
    "mr": [("कुकी", "सर्व")],
    "gu": [("કૂકી", "બધી")],
    "pa": [("ਕੂਕੀ", "ਸਾਰੀਆਂ")],
    "ta": [("குக்கீ", "அனைத்து")],
    "te": [("కుక్కీ", "అన్ని")],
    "ml": [("കുക്കി", "എല്ലാ")],
    "kn": [("ಕುಕೀ", "ಎಲ್ಲಾ")],
    "ur": [("کوکی", "تمام")],
    "fa": [("کوکی", "همه")],
    "ar": [("ملفات تعريف الارتباط", "بجميع")],
    "he": [("cookie", "כל")],
    "fr": [("cookie", "tous")],
    "de": [("cookie", "alle")],
    "es": [("cookie", "todas")],
    "pt": [("cookie", "todo"), ("cookie", "toda")],
    "it": [("cookie", "tutti")],
    "nl": [("cookie", "alle")],
    "tr": [("çerez", "tüm")],
    "pl": [("cookie", "wszystkie")],
    "ru": [("cookie", "все")],
    "uk": [("cookie", "всі")],
    "cs": [("cookie", "všechny")],
    "sk": [("cookie", "všetky")],
    "hu": [("cookie", "minden")],
    "ro": [("cookie", "toate")],
    "el": [("cookies", "όλα")],
    "sv": [("cookies", "alla")],
    "no": [("informasjonskapsler", "alle")],
    "nb": [("informasjonskapsler", "alle")],
    "da": [("cookies", "alle")],
    "fi": [("eväste", "kaikki")],
    "hr": [("kolačić", "sve")],
    "sr": [("колачић", "све")],
    "ja": [("cookie", "すべて")],
    "ko": [("쿠키", "모든")],
    "zh": [("cookie", "所有")],
    "id": [("cookie", "semua")],
    "ms": [("kuki", "semua")],
    "vi": [("cookie", "tất cả")],
    "th": [("คุกกี้", "ทั้งหมด")],
    "fil": [("cookie", "lahat")],
    "sw": [("vidakuzi", "vyote")],
    "af": [("koekies", "alle")],
}

NEXT_BUTTON_WORDS = [
    "Next",
    "পরবর্তী",
    "Suivant",
    "Weiter",
    "Siguiente",
    "Avançar",
    "Seguinte",
    "Avanti",
    "Volgende",
    "İleri",
    "Dalej",
    "Далее",
    "Далі",
    "التالي",
    "بعدی",
    "اگلا",
    "अगला",
    "अर्को",
    "அடுத்து",
    "తదుపరి",
    "അടുത്തത്",
    "ಮುಂದೆ",
    "पुढे",
    "આગળ",
    "ਅੱਗੇ",
    "পৰৱৰ্তী",
    "次へ",
    "다음",
    "下一步",
    "Berikutnya",
    "Seterusnya",
    "Tiếp",
    "ถัดไป",
    "Susunod",
    "Inayofuata",
    "Další",
    "Ďalej",
    "Tovább",
    "Următorul",
    "Επόμενο",
    "Nästa",
    "Neste",
    "Næste",
    "Seuraava",
    "הבא",
    "Dalje",
    "Даље",
]

EMAIL_BUTTON_WORDS = [
    "email",
    "ইমেইল",
    "e-mail",
    "e-mail-adresse",
    "correo electrónico",
    "correo",
    "e-mailadres",
    "e-posta",
    "adres e-mail",
    "электронная почта",
    "електронна пошта",
    "البريد الإلكتروني",
    "ایمیل",
    "ای میل",
    "ईमेल",
    "इमेल",
    "மின்னஞ்சல்",
    "ఇమెయిల్",
    "ഇമെയിൽ",
    "ಇಮೇಲ್",
    "ઇમેઇલ",
    "ਈਮੇਲ",
    "メールアドレス",
    "이메일",
    "邮箱",
    "電子郵件",
    "e-mel",
    "อีเมล",
    "barua pepe",
    "e-pos",
    "e-mail-cím",
    "e-post",
    "sähköposti",
    "דוא״ל",
    "e-pošta",
    "имејл",
]

SIGN_BUTTON_WORDS = {
    "en_US": ["Sign"],
    "en_GB": ["Sign"],
    "bn": ["সাইন"],
    "fr": ["S'inscrire", "S’inscrire"],
    "de": ["Registrieren"],
    "es": ["Registrarte"],
    "es_419": ["Registrarte"],
    "pt_BR": ["Cadastre-se"],
    "pt_PT": ["Registar"],
    "it": ["Iscriviti"],
    "nl": ["Aanmelden"],
    "tr": ["Kaydol"],
    "pl": ["Zarejestruj"],
    "ru": ["Зарегистрироваться"],
    "uk": ["Зареєструватися"],
    "ar": ["إنشاء"],
    "fa": ["ثبت‌نام"],
    "ur": ["سائن"],
    "hi": ["साइन"],
    "ne": ["साइन"],
    "ta": ["பதிவு"],
    "te": ["సైన్"],
    "ml": ["സൈൻ"],
    "kn": ["ಸೈನ್"],
    "mr": ["साइन"],
    "gu": ["સાઇન"],
    "pa": ["ਸਾਈਨ"],
    "as": ["ছাইন"],
    "ja": ["登録する"],
    "ko": ["가입하기"],
    "zh_CN": ["注册"],
    "zh_TW": ["註冊"],
    "id": ["Daftar"],
    "ms": ["Daftar"],
    "vi": ["Đăng"],
    "th": ["สมัคร"],
    "fil": ["Mag-sign"],
    "sw": ["Jisajili"],
    "af": ["Registreer"],
    "cs": ["Zaregistrovat"],
    "sk": ["Zaregistrovať"],
    "hu": ["Regisztrálj"],
    "ro": ["Înregistrează-te"],
    "el": ["Εγγραφή"],
    "sv": ["Registrera"],
    "nb": ["Registrer"],
    "da": ["Tilmeld"],
    "fi": ["Rekisteröidy"],
    "he": ["הירשם"],
    "hr": ["Registriraj"],
    "sr": ["Региструј"],
}

FALLBACK_LANGUAGES = [
    ("United States — English", "en-US"),
    ("United Kingdom — English", "en-GB"),
    ("Bangladesh — বাংলা", "bn-BD"),
    ("France — Français", "fr-FR"),
    ("Germany — Deutsch", "de-DE"),
    ("Spain — Español", "es-ES"),
    ("Latin America — Español", "es-419"),
    ("Brazil — Português", "pt-BR"),
    ("Portugal — Português", "pt-PT"),
    ("Italy — Italiano", "it-IT"),
    ("Netherlands — Nederlands", "nl-NL"),
    ("Türkiye — Türkçe", "tr-TR"),
    ("Poland — Polski", "pl-PL"),
    ("Russia — Русский", "ru-RU"),
    ("Ukraine — Українська", "uk-UA"),
    ("Arab Region — العربية", "ar"),
    ("Iran — فارسی", "fa-IR"),
    ("Pakistan — اردو", "ur-PK"),
    ("India — हिन्दी", "hi-IN"),
    ("Nepal — नेपाली", "ne-NP"),
    ("India — தமிழ்", "ta-IN"),
    ("India — తెలుగు", "te-IN"),
    ("India — മലയാളം", "ml-IN"),
    ("India — ಕನ್ನಡ", "kn-IN"),
    ("India — मराठी", "mr-IN"),
    ("India — ગુજરાતી", "gu-IN"),
    ("India — ਪੰਜਾਬੀ", "pa-IN"),
    ("India — অসমীয়া", "as-IN"),
    ("Japan — 日本語", "ja-JP"),
    ("South Korea — 한국어", "ko-KR"),
    ("China — 中文（简体）", "zh-CN"),
    ("Taiwan — 中文（繁體）", "zh-TW"),
    ("Indonesia — Bahasa Indonesia", "id-ID"),
    ("Malaysia — Bahasa Melayu", "ms-MY"),
    ("Vietnam — Tiếng Việt", "vi-VN"),
    ("Thailand — ไทย", "th-TH"),
    ("Philippines — Filipino", "fil-PH"),
    ("Kenya — Kiswahili", "sw-KE"),
    ("South Africa — Afrikaans", "af-ZA"),
    ("Czechia — Čeština", "cs-CZ"),
    ("Slovakia — Slovenčina", "sk-SK"),
    ("Hungary — Magyar", "hu-HU"),
    ("Romania — Română", "ro-RO"),
    ("Greece — Ελληνικά", "el-GR"),
    ("Sweden — Svenska", "sv-SE"),
    ("Norway — Norsk", "nb-NO"),
    ("Denmark — Dansk", "da-DK"),
    ("Finland — Suomi", "fi-FI"),
    ("Israel — עברית", "he-IL"),
    ("Croatia — Hrvatski", "hr-HR"),
    ("Serbia — Српски", "sr-RS"),
]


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


def _wait_random_wt(wt_min_ms, wt_max_ms, slot_label="", action_name="action"):
    delay_ms = random.randint(wt_min_ms, wt_max_ms)
    if slot_label:
        print(f"[{slot_label}] Found {action_name} -> waiting {delay_ms}ms (WT) before click...")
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


_HMAIL_LOCK = threading.Lock()


def claim_next_n_hmail():
    """
    Find the top-most 'N' entry in E-Voult Hmail mode (thread-safe for Asyn mode).
    Format expected: email|anytext|anytext|anytext
    Extracts only the email part, and converts status N -> U.
    """
    with _HMAIL_LOCK:
        try:
            items = nexa.evoult.list(mode="Hmail")
            if isinstance(items, list):
                for idx, item in enumerate(items):
                    if _extract_evoult_status(item) == "N":
                        full_line = _extract_evoult_value(item)
                        if full_line:
                            email_part = full_line.split("|", 1)[0].strip()
                            if email_part:
                                nexa.evoult.set_status(idx, "U", mode="Hmail")
                                return idx, email_part, full_line
        except Exception as exc:
            print(f"Hmail E-Voult read warning: {exc}")
        return None, "", ""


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
            if act is not None and not act.isFinishing():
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
                if act is not None and not act.isFinishing():
                    return act
    except Exception:
        pass

    return None


def _get_language_options():
    """Fetch native 51 language presets from MainActivity, with fallback."""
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
        return DEFAULT_LANGUAGE
    return "fr-FR"


def _get_initial_advanced_state():
    state = {
        "enabled": True,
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


def prompt_setup_gui(activity):
    lang_items = _get_language_options()
    initial_code = _get_initial_language()
    if not any(code.lower() == initial_code.lower() for _, code in lang_items):
        lang_items.insert(0, (f"Current — {initial_code}", initial_code))

    selected_entry = next(
        (item for item in lang_items if item[1].lower() == initial_code.lower()),
        lang_items[0],
    )
    init_adv = _get_initial_advanced_state()

    done = threading.Event()
    state = {
        "submitted": False,
        "link_slot": int(DEFAULT_LINK_SLOT) if 1 <= int(DEFAULT_LINK_SLOT) <= 10 else 1,
        "link_1": str(DEFAULT_LINK_1 or "").strip(),
        "link_2": str(DEFAULT_LINK_2 or "").strip(),
        "link_3": str(DEFAULT_LINK_3 or "").strip(),
        "link_4": str(DEFAULT_LINK_4 or "").strip(),
        "link_5": str(DEFAULT_LINK_5 or "").strip(),
        "link_6": str(DEFAULT_LINK_6 or "").strip(),
        "link_7": str(DEFAULT_LINK_7 or "").strip(),
        "link_8": str(DEFAULT_LINK_8 or "").strip(),
        "link_9": str(DEFAULT_LINK_9 or "").strip(),
        "link_10": str(DEFAULT_LINK_10 or "").strip(),
        "link": "",
        "ua_slot": int(DEFAULT_UA_SLOT) if int(DEFAULT_UA_SLOT) in (1, 2, 3) else 1,
        "ua_1": str(DEFAULT_UA_1 or "").strip(),
        "ua_2": str(DEFAULT_UA_2 or "").strip(),
        "ua_3": str(DEFAULT_UA_3 or "").strip(),
        "user_agent": "",
        "wt": str(DEFAULT_WT or "400-1500").strip(),
        "hmail_enabled": bool(DEFAULT_HMAIL),
        "pss_enabled": bool(DEFAULT_PSS),
        "gender_mode": str(DEFAULT_GENDER or "R").upper(),
        "exec_mode": str(DEFAULT_EXEC_MODE or "Syn"),
        "graph_enabled": bool(DEFAULT_GRAPH and DEFAULT_HMAIL),
        "lang_label": selected_entry[0],
        "lang_code": selected_entry[1],
        "advanced_enabled": init_adv["enabled"],
        "window_count": init_adv["window_count"],
        "layout": init_adv["layout"],
        "orientation": init_adv["orientation"],
        "external_floating": init_adv["external_floating"],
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
            InputType = jclass("android.text.InputType")
            Color = jclass("android.graphics.Color")
            Typeface = jclass("android.graphics.Typeface")
            Gravity = jclass("android.view.Gravity")
            View = jclass("android.view.View")
            WindowLayoutParams = jclass("android.view.WindowManager$LayoutParams")

            dp = activity.getResources().getDisplayMetrics().density
            pad_h = int(16 * dp)
            pad_v = int(10 * dp)
            row_pad_h = int(12 * dp)
            row_pad_v = int(9 * dp)
            active_bg = Color.parseColor("#1D4ED8")
            inactive_bg = Color.parseColor("#2A3342")

            sample_tv = TextView(activity)
            default_text_colors = sample_tv.getTextColors()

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

            # 1) Links are hidden in GUI; 1 non-empty link is picked randomly from DEFAULT_LINK_1..10
            loaded_links = [
                state[f"link_{_i}"]
                for _i in range(1, 11)
                if state[f"link_{_i}"].strip()
            ]
            link_info_label = TextView(activity)
            link_info_label.setText(f"Links: {len(loaded_links)} loaded (Random select)")
            link_info_label.setTypeface(Typeface.DEFAULT_BOLD)
            root.addView(link_info_label)

            # 1b) User-Agent 3 Slots (Select 1)
            ua_header_row = LinearLayout(activity)
            ua_header_row.setOrientation(LinearLayout.HORIZONTAL)
            ua_header_row.setGravity(Gravity.CENTER_VERTICAL)
            ua_header_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            ua_header_params.topMargin = int(6 * dp)
            ua_header_row.setLayoutParams(ua_header_params)

            ua_label = TextView(activity)
            ua_label.setText("User-Agent (Select 1):")
            ua_label.setTypeface(Typeface.DEFAULT_BOLD)
            ua_label.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            ua_header_row.addView(ua_label)

            ua_chips = {}
            for s_idx in (1, 2, 3):
                chip = TextView(activity)
                chip.setText(f"UA-{s_idx}")
                cp = LayoutParams(int(56 * dp), LayoutParams.WRAP_CONTENT)
                if s_idx < 3:
                    cp.rightMargin = int(5 * dp)
                chip.setLayoutParams(cp)
                ua_chips[s_idx] = chip
                ua_header_row.addView(chip)
            root.addView(ua_header_row)

            ua_input = EditText(activity)
            ua_input.setSingleLine(True)
            ua_input.setInputType(InputType.TYPE_CLASS_TEXT)
            ua_input.setLayoutParams(
                LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            )
            root.addView(ua_input)

            def refresh_ua_ui():
                cur_slot = state["ua_slot"]
                for k, chip in ua_chips.items():
                    style_chip(chip, cur_slot == k)
                ua_input.setHint(f"UA-{cur_slot} (empty = default)")
                ua_input.setText(state[f"ua_{cur_slot}"])

            for s_idx, chip in ua_chips.items():
                def make_ua_click(k):
                    def handle(_v):
                        # Save whatever the user typed into the currently active slot first
                        state[f"ua_{state['ua_slot']}"] = str(ua_input.getText().toString()).strip()
                        state["ua_slot"] = k
                        refresh_ua_ui()
                    return _ViewClick(handle)
                lu = make_ua_click(s_idx)
                keep_refs.append(lu)
                chip.setOnClickListener(lu)

            refresh_ua_ui()

            # 2) WT (Wait Time) Input Row
            wt_row = LinearLayout(activity)
            wt_row.setOrientation(LinearLayout.HORIZONTAL)
            wt_row.setGravity(Gravity.CENTER_VERTICAL)
            wt_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            wt_row_params.topMargin = int(6 * dp)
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

            # 3) Hmail Toggle Row (Default OFF)
            hmail_row = LinearLayout(activity)
            hmail_row.setOrientation(LinearLayout.HORIZONTAL)
            hmail_row.setGravity(Gravity.CENTER_VERTICAL)
            hmail_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            hmail_row_params.topMargin = int(10 * dp)
            hmail_row.setLayoutParams(hmail_row_params)

            hmail_title = TextView(activity)
            hmail_title.setText("Hmail (E-Voult Auto):")
            hmail_title.setTypeface(Typeface.DEFAULT_BOLD)
            hmail_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            hmail_row.addView(hmail_title)

            hmail_toggle_btn = TextView(activity)
            hmail_toggle_btn.setLayoutParams(
                LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
            )
            hmail_row.addView(hmail_toggle_btn)
            root.addView(hmail_row)

            def refresh_hmail_ui():
                if state["hmail_enabled"]:
                    hmail_toggle_btn.setText("ON")
                    style_chip(hmail_toggle_btn, True)
                else:
                    hmail_toggle_btn.setText("OFF")
                    style_chip(hmail_toggle_btn, False)

            # 3a0) Graph Toggle Row (Default ON, requires Hmail ON)
            graph_row = LinearLayout(activity)
            graph_row.setOrientation(LinearLayout.HORIZONTAL)
            graph_row.setGravity(Gravity.CENTER_VERTICAL)
            graph_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            graph_row_params.topMargin = int(8 * dp)
            graph_row.setLayoutParams(graph_row_params)

            graph_title = TextView(activity)
            graph_title.setText("Graph (Read Mail Code):")
            graph_title.setTypeface(Typeface.DEFAULT_BOLD)
            graph_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            graph_row.addView(graph_title)

            graph_toggle_btn = TextView(activity)
            graph_toggle_btn.setLayoutParams(
                LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
            )
            graph_row.addView(graph_toggle_btn)

            def refresh_graph_ui():
                if not state["hmail_enabled"]:
                    state["graph_enabled"] = False
                if state["graph_enabled"]:
                    graph_toggle_btn.setText("ON")
                    style_chip(graph_toggle_btn, True)
                else:
                    graph_toggle_btn.setText("OFF" if state["hmail_enabled"] else "OFF (Req Hmail)")
                    style_chip(graph_toggle_btn, False)

            def on_toggle_graph(_v):
                if not state["hmail_enabled"]:
                    state["graph_enabled"] = False
                    refresh_graph_ui()
                    return
                state["graph_enabled"] = not state["graph_enabled"]
                refresh_graph_ui()

            def on_toggle_hmail(_v):
                state["hmail_enabled"] = not state["hmail_enabled"]
                if not state["hmail_enabled"]:
                    state["graph_enabled"] = False
                refresh_hmail_ui()
                refresh_graph_ui()

            l_hmail = _ViewClick(on_toggle_hmail)
            keep_refs.append(l_hmail)
            hmail_toggle_btn.setOnClickListener(l_hmail)
            refresh_hmail_ui()

            root.addView(graph_row)
            l_graph = _ViewClick(on_toggle_graph)
            keep_refs.append(l_graph)
            graph_toggle_btn.setOnClickListener(l_graph)
            refresh_graph_ui()

            # 3a) pss (Log P Auto) Toggle Row (Default ON)
            pss_row = LinearLayout(activity)
            pss_row.setOrientation(LinearLayout.HORIZONTAL)
            pss_row.setGravity(Gravity.CENTER_VERTICAL)
            pss_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            pss_row_params.topMargin = int(8 * dp)
            pss_row.setLayoutParams(pss_row_params)

            pss_title = TextView(activity)
            pss_title.setText("pss (Log P Auto):")
            pss_title.setTypeface(Typeface.DEFAULT_BOLD)
            pss_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            pss_row.addView(pss_title)

            pss_toggle_btn = TextView(activity)
            pss_toggle_btn.setLayoutParams(
                LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
            )
            pss_row.addView(pss_toggle_btn)
            root.addView(pss_row)

            def refresh_pss_ui():
                if state["pss_enabled"]:
                    pss_toggle_btn.setText("ON")
                    style_chip(pss_toggle_btn, True)
                else:
                    pss_toggle_btn.setText("OFF")
                    style_chip(pss_toggle_btn, False)

            def on_toggle_pss(_v):
                state["pss_enabled"] = not state["pss_enabled"]
                refresh_pss_ui()

            l_pss = _ViewClick(on_toggle_pss)
            keep_refs.append(l_pss)
            pss_toggle_btn.setOnClickListener(l_pss)
            refresh_pss_ui()

            # 3b) Gender Selector Mode Row (F / M / R)
            gender_row = LinearLayout(activity)
            gender_row.setOrientation(LinearLayout.HORIZONTAL)
            gender_row.setGravity(Gravity.CENTER_VERTICAL)
            gender_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            gender_row_params.topMargin = int(8 * dp)
            gender_row.setLayoutParams(gender_row_params)

            gender_title = TextView(activity)
            gender_title.setText("Gen:")
            gender_title.setTypeface(Typeface.DEFAULT_BOLD)
            gender_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            gender_row.addView(gender_title)

            gender_chips = {}
            for key in ("F", "M", "R"):
                chip = TextView(activity)
                chip.setText(key)
                cp = LayoutParams(int(44 * dp), LayoutParams.WRAP_CONTENT)
                if key != "R":
                    cp.rightMargin = int(6 * dp)
                chip.setLayoutParams(cp)
                gender_chips[key] = chip
                gender_row.addView(chip)
            root.addView(gender_row)

            def refresh_gender_ui():
                for k, chip in gender_chips.items():
                    style_chip(chip, state["gender_mode"] == k)

            for key, chip in gender_chips.items():
                def make_gender_click(k):
                    def handle(_v):
                        state["gender_mode"] = k
                        refresh_gender_ui()
                    return _ViewClick(handle)
                lg = make_gender_click(key)
                keep_refs.append(lg)
                chip.setOnClickListener(lg)

            refresh_gender_ui()

            # 3c) Execution Mode Row (Syn / Asyn)
            mode_row = LinearLayout(activity)
            mode_row.setOrientation(LinearLayout.HORIZONTAL)
            mode_row.setGravity(Gravity.CENTER_VERTICAL)
            mode_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            mode_row_params.topMargin = int(8 * dp)
            mode_row.setLayoutParams(mode_row_params)

            mode_title = TextView(activity)
            mode_title.setText("Mode (Syn/Asyn):")
            mode_title.setTypeface(Typeface.DEFAULT_BOLD)
            mode_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            mode_row.addView(mode_title)

            mode_chips = {}
            for key in ("Syn", "Asyn"):
                chip = TextView(activity)
                chip.setText(key)
                cp = LayoutParams(int(64 * dp), LayoutParams.WRAP_CONTENT)
                if key == "Syn":
                    cp.rightMargin = int(6 * dp)
                chip.setLayoutParams(cp)
                mode_chips[key] = chip
                mode_row.addView(chip)
            root.addView(mode_row)

            def refresh_mode_ui():
                for k, chip in mode_chips.items():
                    style_chip(chip, state["exec_mode"] == k)

            for key, chip in mode_chips.items():
                def make_mode_click(k):
                    def handle(_v):
                        state["exec_mode"] = k
                        refresh_mode_ui()
                    return _ViewClick(handle)
                lm = make_mode_click(key)
                keep_refs.append(lm)
                chip.setOnClickListener(lm)

            refresh_mode_ui()

            # 4) Advanced Split Mode Toggle Row
            adv_row = LinearLayout(activity)
            adv_row.setOrientation(LinearLayout.HORIZONTAL)
            adv_row.setGravity(Gravity.CENTER_VERTICAL)
            adv_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            adv_row_params.topMargin = int(8 * dp)
            adv_row.setLayoutParams(adv_row_params)

            adv_title = TextView(activity)
            adv_title.setText("Advanced Split Mode:")
            adv_title.setTypeface(Typeface.DEFAULT_BOLD)
            adv_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            adv_row.addView(adv_title)

            adv_toggle_btn = TextView(activity)
            adv_toggle_btn.setLayoutParams(
                LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
            )
            adv_row.addView(adv_toggle_btn)
            root.addView(adv_row)

            # 5) Advanced Split Options Panel
            adv_panel = LinearLayout(activity)
            adv_panel.setOrientation(LinearLayout.VERTICAL)
            adv_panel_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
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
            win_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            win_row_params.topMargin = int(4 * dp)
            win_row_params.bottomMargin = int(8 * dp)
            win_row.setLayoutParams(win_row_params)
            adv_panel.addView(win_row)

            win_chips = {}
            for count in (1, 2, 3, 4):
                chip = TextView(activity)
                chip.setText(f"{count} Window" if count == 1 else f"{count} Windows")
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
            lay_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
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
            ori_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            ori_row_params.topMargin = int(4 * dp)
            ori_row_params.bottomMargin = int(6 * dp)
            ori_row.setLayoutParams(ori_row_params)
            ori_box.addView(ori_row)

            ori_chips = {}
            for key, label in (("horizontal", "Horizontal (Side-by-Side)"), ("vertical", "Vertical (Top/Bottom)")):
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
            ext_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            ext_params.topMargin = int(2 * dp)
            ext_box.setLayoutParams(ext_params)
            adv_panel.addView(ext_box)

            ext_lbl = TextView(activity)
            ext_lbl.setText("External Floating Overlay (1 Window):")
            ext_lbl.setTextSize(float(12))
            ext_lbl.setTextColor(Color.parseColor("#E2E8F0"))
            ext_lbl.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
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
                    View.VISIBLE if (state["window_count"] == 2 and state["layout"] == "fixed") else View.GONE
                )
                for k, chip in ori_chips.items():
                    style_chip(chip, state["orientation"] == k)

                ext_box.setVisibility(View.VISIBLE if state["window_count"] == 1 else View.GONE)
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

            # 6) Device Language Selector
            lang_label = TextView(activity)
            lang_label.setPadding(0, int(10 * dp), 0, int(4 * dp))
            lang_label.setTypeface(Typeface.DEFAULT_BOLD)
            lang_label.setText(
                f"Device Language ({len(lang_items)}) · Current: {state['lang_label']}"
            )
            root.addView(lang_label)

            search_input = EditText(activity)
            search_input.setHint("Search language or scroll below...")
            search_input.setSingleLine(True)
            search_input.setLayoutParams(
                LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            )
            root.addView(search_input)

            scroll_view = ScrollView(activity)
            scroll_params = LayoutParams(LayoutParams.MATCH_PARENT, int(160 * dp))
            scroll_params.topMargin = int(6 * dp)
            scroll_view.setLayoutParams(scroll_params)

            list_box = LinearLayout(activity)
            list_box.setOrientation(LinearLayout.VERTICAL)
            scroll_view.addView(list_box)
            root.addView(scroll_view)

            active_listeners = []

            def render_languages(query=""):
                q = (query or "").strip().lower()
                list_box.removeAllViews()
                active_listeners.clear()

                for label, code in lang_items:
                    if q and (q not in label.lower() and q not in code.lower()):
                        continue

                    row = TextView(activity)
                    row.setPadding(row_pad_h, row_pad_v, row_pad_h, row_pad_v)
                    row.setTextSize(float(14))
                    row.setLayoutParams(
                        LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
                    )

                    is_selected = code.lower() == state["lang_code"].lower()
                    if is_selected:
                        row.setText(f"● {label}")
                        row.setBackgroundColor(active_bg)
                        row.setTextColor(Color.WHITE)
                        row.setTypeface(Typeface.DEFAULT_BOLD)
                    else:
                        row.setText(f"○ {label}")
                        row.setBackgroundColor(Color.TRANSPARENT)
                        row.setTextColor(default_text_colors)
                        row.setTypeface(Typeface.DEFAULT)

                    def make_handler(lbl, cd):
                        def handle_click(_view):
                            state["lang_label"] = lbl
                            state["lang_code"] = cd
                            lang_label.setText(
                                f"Device Language ({len(lang_items)}) · Current: {lbl}"
                            )
                            render_languages(str(search_input.getText().toString()))
                        return _ViewClick(handle_click)

                    listener = make_handler(label, code)
                    active_listeners.append(listener)
                    row.setOnClickListener(listener)
                    list_box.addView(row)

            search_watcher = _TextWatcher(lambda text: render_languages(text))
            keep_refs.append(search_watcher)
            search_input.addTextChangedListener(search_watcher)
            render_languages("")

            def on_open(dialog, which):
                state["submitted"] = True
                _pool = [
                    state[f"link_{_i}"].strip()
                    for _i in range(1, 11)
                    if state[f"link_{_i}"].strip()
                ]
                state["link"] = random.choice(_pool) if _pool else ""
                state[f"ua_{state['ua_slot']}"] = str(ua_input.getText().toString()).strip()
                state["user_agent"] = state[f"ua_{state['ua_slot']}"]
                state["wt"] = str(wt_input.getText().toString()).strip() or DEFAULT_WT

            def on_cancel(dialog, which):
                state["submitted"] = False

            def on_dismiss(dialog):
                done.set()

            builder = AlertDialogBuilder(activity)
            builder.setTitle("Nexa Automation Setup")
            builder.setView(outer_scroll)
            builder.setCancelable(True)
            builder.setPositiveButton("Start", _DialogClick(on_open))
            builder.setNegativeButton("Cancel", _DialogClick(on_cancel))

            dialog = builder.create()
            dialog.setOnDismissListener(_DialogDismiss(on_dismiss))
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

    activity.runOnUiThread(_Runnable(show_dialog))

    try:
        while not done.is_set():
            done.wait(0.15)
    finally:
        if not done.is_set() and dialog_ref[0] is not None:
            try:
                activity.runOnUiThread(_Runnable(lambda: dialog_ref[0].dismiss()))
            except Exception:
                pass

    if state["error"]:
        raise RuntimeError(state["error"])

    return state


def _select_and_apply_w1_on_display(activity, pid, window_index=0):
    """Force-select and apply the given Profile to W1 (index 0) on the live display."""
    if activity is None:
        return
    done = threading.Event()

    def run_on_ui():
        cls = activity.getClass()
        try:
            for field_name, val in (("activeProfileId", str(pid)), ("selectedWindowIndex", int(window_index))):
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

    activity.runOnUiThread(_Runnable(run_on_ui))
    done.wait(2.0)


def _resolve_slot_webview(activity, slot, total_slots):
    """Locate the exact WebView for slot['profile_id']."""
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
        for field in activity.getClass().getDeclaredFields():
            if Modifier.isStatic(field.getModifiers()):
                continue
            try:
                field.setAccessible(True)
                val = field.get(activity)
                if val is not None and MapCls.isInstance(val) and val.containsKey(pid):
                    session = val.get(pid)
                    if session is not None:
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


def _eval_js_for_slot(activity, slot, total_slots, js_body, timeout=4.0):
    done = threading.Event()
    box = {"result": None, "error": None}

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

            wrapped = (
                "(function(){try{return JSON.stringify((function(){"
                + js_body
                + "})());}catch(e){return JSON.stringify({error:String(e)});}})();"
            )
            target_wv.evaluateJavascript(wrapped, _ValueCallback(on_value))
        except Exception as exc:
            box["error"] = str(exc)
            done.set()

    activity.runOnUiThread(_Runnable(run_on_ui))

    deadline = time.time() + timeout
    while not done.is_set() and time.time() < deadline:
        done.wait(0.1)

    if not done.is_set():
        return {"error": "JS evaluation timeout"}
    if box["error"]:
        return {"error": box["error"]}
    return box["result"]


def _ordered_pairs(pair_map, lang_code):
    base = (lang_code or "en").split("-")[0].lower()
    ordered = []
    seen = set()

    for pair in pair_map.get(base, []):
        if pair not in seen:
            ordered.append([pair[0], pair[1]])
            seen.add(pair)

    for pairs in pair_map.values():
        for pair in pairs:
            if pair not in seen:
                ordered.append([pair[0], pair[1]])
                seen.add(pair)

    return ordered


def _find_cookie_button(activity, slot, total_slots, lang_code):
    pairs_json = json.dumps(_ordered_pairs(COOKIE_WORD_PAIRS, lang_code), ensure_ascii=False)
    js = f"""
    const pairs = {pairs_json};
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const selector = 'button, [role="button"], input[type="button"], input[type="submit"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(selector));

    for (const pair of pairs) {{
        const w1 = pair[0].toLowerCase();
        const w2 = pair[1].toLowerCase();
        let best = null;
        let bestLen = 99999;

        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const r = el.getBoundingClientRect();
            if (r.height > 140) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 90) continue;
            const low = raw.toLowerCase();
            if (low.includes(w1) && low.includes(w2)) {{
                if (raw.length < bestLen) {{
                    best = el;
                    bestLen = raw.length;
                }}
            }}
        }}

        if (best) {{
            const target = best.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || best;
            const text = getLabel(target) || getLabel(best);
            return {{ found: true, text: text, pair: pair }};
        }}
    }}
    return {{ found: false, readyState: document.readyState }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _click_cookie_button(activity, slot, total_slots, lang_code):
    pairs_json = json.dumps(_ordered_pairs(COOKIE_WORD_PAIRS, lang_code), ensure_ascii=False)
    js = f"""
    const pairs = {pairs_json};
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const selector = 'button, [role="button"], input[type="button"], input[type="submit"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(selector));

    for (const pair of pairs) {{
        const w1 = pair[0].toLowerCase();
        const w2 = pair[1].toLowerCase();
        let best = null;
        let bestLen = 99999;

        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const r = el.getBoundingClientRect();
            if (r.height > 140) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 90) continue;
            const low = raw.toLowerCase();
            if (low.includes(w1) && low.includes(w2)) {{
                if (raw.length < bestLen) {{
                    best = el;
                    bestLen = raw.length;
                }}
            }}
        }}

        if (best) {{
            const target = best.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || best;
            const text = getLabel(target) || getLabel(best);
            target.scrollIntoView({{ block: 'center', inline: 'center' }});
            target.click();
            return {{ clicked: true, text: text }};
        }}
    }}
    return {{ clicked: false }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _check_word_boxes_ready(activity, slot, total_slots):
    """Check whether the 2 visible input boxes are ready on the page."""
    js = """
    function isVisible(el) {
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {
            return false;
        }
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }
    const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
    const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {
        if (!isVisible(el) || el.disabled || el.readOnly) return false;
        if (el.tagName === 'INPUT') {
            const t = (el.getAttribute('type') || 'text').toLowerCase();
            if (skipTypes.has(t)) return false;
        }
        return true;
    });
    return { ready: inputs.length >= 2, count: inputs.length, readyState: document.readyState };
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _fill_two_word_boxes(activity, slot, total_slots, first_word, second_word):
    """Fill top-left and top-right inputs and verify a localized Next button exists."""
    w1_json = json.dumps(str(first_word), ensure_ascii=False)
    w2_json = json.dumps(str(second_word), ensure_ascii=False)
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)

    js = f"""
    const word1 = {w1_json};
    const word2 = {w2_json};
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);

    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}
    function setNativeValue(el, val) {{
        el.scrollIntoView({{ block: 'center', inline: 'center' }});
        el.focus();
        const proto = el.tagName === 'TEXTAREA'
            ? window.HTMLTextAreaElement.prototype
            : window.HTMLInputElement.prototype;
        const desc = Object.getOwnPropertyDescriptor(proto, 'value');
        if (desc && desc.set) {{
            desc.set.call(el, val);
        }} else {{
            el.value = val;
        }}
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
        el.blur();
    }}

    const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
    const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {{
        if (!isVisible(el) || el.disabled || el.readOnly) return false;
        if (el.tagName === 'INPUT') {{
            const t = (el.getAttribute('type') || 'text').toLowerCase();
            if (skipTypes.has(t)) return false;
        }}
        return true;
    }});

    if (inputs.length < 2) {{
        return {{ ok: false, reason: 'Waiting for 2 visible input boxes' }};
    }}

    const sortedByTop = inputs.slice().sort((a, b) => {{
        const ra = a.getBoundingClientRect();
        const rb = b.getBoundingClientRect();
        if (Math.abs(ra.top - rb.top) <= 40) {{
            return ra.left - rb.left;
        }}
        return ra.top - rb.top;
    }});

    setNativeValue(sortedByTop[0], word1);
    setNativeValue(sortedByTop[1], word2);

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextLabel = '';
    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextLabel = raw;
            break;
        }}
    }}
    if (!nextLabel) {{
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextLabel = raw;
                break;
            }}
        }}
    }}

    if (!nextLabel) {{
        return {{ ok: false, reason: 'Next button not found yet' }};
    }}

    return {{ ok: true, word1: word1, word2: word2, nextLabel: nextLabel }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _click_next_button(activity, slot, total_slots):
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10 && r.height < 160;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}
    function fireRealClick(el) {{
        const r = el.getBoundingClientRect();
        const cx = r.left + r.width / 2;
        const cy = r.top + r.height / 2;
        const topEl = document.elementFromPoint(cx, cy) || el;
        const targets = (topEl !== el && el.contains(topEl)) ? [topEl, el] : [el];

        for (const t of targets) {{
            try {{
                t.dispatchEvent(new PointerEvent('pointerdown', {{ bubbles: true, cancelable: true, view: window, clientX: cx, clientY: cy, pointerType: 'touch' }}));
            }} catch (e) {{}}
            try {{
                t.dispatchEvent(new MouseEvent('mousedown', {{ bubbles: true, cancelable: true, view: window, clientX: cx, clientY: cy }}));
            }} catch (e) {{}}
            try {{
                t.dispatchEvent(new PointerEvent('pointerup', {{ bubbles: true, cancelable: true, view: window, clientX: cx, clientY: cy, pointerType: 'touch' }}));
            }} catch (e) {{}}
            try {{
                t.dispatchEvent(new MouseEvent('mouseup', {{ bubbles: true, cancelable: true, view: window, clientX: cx, clientY: cy }}));
            }} catch (e) {{}}
            try {{
                t.click();
            }} catch (e) {{}}
        }}
        if (typeof el.focus === 'function') el.focus();
    }}

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextBtn = null;
    let btnLabel = '';

    // 1) Exact match on clickable elements (prefer real button/role="button")
    for (const el of candidates) {{
        if (!isVisible(el) || el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextBtn = el;
            btnLabel = raw;
            break;
        }}
    }}
    // 2) Fallback substring match
    if (!nextBtn) {{
        for (const el of candidates) {{
            if (!isVisible(el) || el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextBtn = el;
                btnLabel = raw;
                break;
            }}
        }}
    }}

    if (!nextBtn) {{
        return {{ clicked: false, reason: 'Next button not found' }};
    }}

    const clickTarget = nextBtn.closest('button, [role="button"], input[type="submit"], input[type="button"], a') || nextBtn;
    clickTarget.scrollIntoView({{ block: 'center', inline: 'center' }});
    fireRealClick(clickTarget);
    return {{ clicked: true, label: btnLabel, tag: clickTarget.tagName }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _select_date_month_year(activity, slot, total_slots, day_num, month_num, year_num):
    """
    Language-independent selector for 3 dropdown (<select>) fields in 1 row:
      1st: Date (1-28)
      2nd: Month (1-12, works across all 51 languages via value/index)
      3rd: Year (1990-2000)
    """
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const targetDay = String({int(day_num)});
    const targetMonth = {int(month_num)};
    const targetYear = String({int(year_num)});
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);

    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}
    function dispatchSelect(el) {{
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
    }}

    const selects = Array.from(document.querySelectorAll('select')).filter(el => isVisible(el) && !el.disabled);
    if (selects.length < 3) {{
        return {{ ok: false, reason: 'Waiting for 3 visible select fields', count: selects.length, readyState: document.readyState }};
    }}

    const sorted = selects.slice().sort((a, b) => {{
        const ra = a.getBoundingClientRect();
        const rb = b.getBoundingClientRect();
        if (Math.abs(ra.top - rb.top) <= 40) {{
            return ra.left - rb.left;
        }}
        return ra.top - rb.top;
    }});

    const daySel = sorted[0];
    const monthSel = sorted[1];
    const yearSel = sorted[2];

    let dayChosen = '';
    for (let i = 0; i < daySel.options.length; i++) {{
        const opt = daySel.options[i];
        if (String(opt.value).trim() === targetDay || String(opt.text).trim() === targetDay) {{
            daySel.selectedIndex = i;
            dayChosen = opt.text;
            break;
        }}
    }}
    dispatchSelect(daySel);

    let monthChosen = '';
    const monthOpts = Array.from(monthSel.options);
    const hasPlaceholder = monthOpts.length >= 13 && (monthOpts[0].value === '' || monthOpts[0].disabled);
    for (let i = 0; i < monthOpts.length; i++) {{
        const opt = monthOpts[i];
        const v = String(opt.value).trim();
        if (v === String(targetMonth) || v === ('0' + targetMonth).slice(-2)) {{
            monthSel.selectedIndex = i;
            monthChosen = opt.text;
            break;
        }}
    }}
    if (!monthChosen) {{
        const idx = hasPlaceholder ? targetMonth : (targetMonth - 1);
        if (idx >= 0 && idx < monthOpts.length) {{
            monthSel.selectedIndex = idx;
            monthChosen = monthOpts[idx].text;
        }}
    }}
    dispatchSelect(monthSel);

    let yearChosen = '';
    for (let i = 0; i < yearSel.options.length; i++) {{
        const opt = yearSel.options[i];
        if (String(opt.value).trim() === targetYear || String(opt.text).trim() === targetYear) {{
            yearSel.selectedIndex = i;
            yearChosen = opt.text;
            break;
        }}
    }}
    dispatchSelect(yearSel);

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextLabel = '';
    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextLabel = raw;
            break;
        }}
    }}
    if (!nextLabel) {{
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextLabel = raw;
                break;
            }}
        }}
    }}

    return {{
        ok: Boolean(dayChosen && monthChosen && yearChosen && nextLabel),
        day: dayChosen,
        month: monthChosen,
        year: yearChosen,
        nextLabel: nextLabel
    }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _find_email_button(activity, slot, total_slots):
    """Find any visible button/link containing any of the 51 localized email words."""
    email_json = json.dumps(EMAIL_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const emailWords = {email_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const selector = 'button, [role="button"], input[type="button"], input[type="submit"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(selector));
    let best = null;
    let bestLen = 99999;

    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const r = el.getBoundingClientRect();
        if (r.height > 160) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 100) continue;
        const low = raw.toLowerCase();
        if (emailWords.some(w => low.includes(w))) {{
            if (raw.length < bestLen) {{
                best = el;
                bestLen = raw.length;
            }}
        }}
    }}

    if (!best) {{
        return {{ found: false, readyState: document.readyState }};
    }}
    const target = best.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || best;
    return {{ found: true, text: getLabel(target) || getLabel(best) }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _click_email_button(activity, slot, total_slots):
    """Click the visible button/link containing any of the 51 localized email words."""
    email_json = json.dumps(EMAIL_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const emailWords = {email_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const selector = 'button, [role="button"], input[type="button"], input[type="submit"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(selector));
    let best = null;
    let bestLen = 99999;

    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const r = el.getBoundingClientRect();
        if (r.height > 160) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 100) continue;
        const low = raw.toLowerCase();
        if (emailWords.some(w => low.includes(w))) {{
            if (raw.length < bestLen) {{
                best = el;
                bestLen = raw.length;
            }}
        }}
    }}

    if (!best) {{
        return {{ clicked: false, reason: 'Email button not found' }};
    }}
    const target = best.closest('button, [role="button"], a, input[type="button"], input[type="submit"]') || best;
    const text = getLabel(target) || getLabel(best);
    target.scrollIntoView({{ block: 'center', inline: 'center' }});
    target.click();
    return {{ clicked: true, label: text }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _read_email_input_and_next(activity, slot, total_slots):
    """Read the visible email input field value and check if a localized Next button exists."""
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
    const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {{
        if (!isVisible(el) || el.disabled || el.readOnly) return false;
        if (el.tagName === 'INPUT') {{
            const t = (el.getAttribute('type') || 'text').toLowerCase();
            if (skipTypes.has(t)) return false;
        }}
        return true;
    }});

    if (inputs.length === 0) {{
        return {{ ready: false, value: '', nextLabel: '' }};
    }}

    const val = String(inputs[0].value || '').trim();
    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextLabel = '';
    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextLabel = raw;
            break;
        }}
    }}
    if (!nextLabel) {{
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextLabel = raw;
                break;
            }}
        }}
    }}

    return {{ ready: true, value: val, nextLabel: nextLabel }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _fill_email_input_and_find_next(activity, slot, total_slots, email_value):
    """Fill the visible email input field with email_value and verify Next button."""
    email_json = json.dumps(str(email_value), ensure_ascii=False)
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const emailVal = {email_json};
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}
    function setNativeValue(el, val) {{
        el.scrollIntoView({{ block: 'center', inline: 'center' }});
        el.focus();
        const proto = el.tagName === 'TEXTAREA'
            ? window.HTMLTextAreaElement.prototype
            : window.HTMLInputElement.prototype;
        const desc = Object.getOwnPropertyDescriptor(proto, 'value');
        if (desc && desc.set) {{
            desc.set.call(el, val);
        }} else {{
            el.value = val;
        }}
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
        el.blur();
    }}

    const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
    const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {{
        if (!isVisible(el) || el.disabled || el.readOnly) return false;
        if (el.tagName === 'INPUT') {{
            const t = (el.getAttribute('type') || 'text').toLowerCase();
            if (skipTypes.has(t)) return false;
        }}
        return true;
    }});

    if (inputs.length === 0) {{
        return {{ ok: false, reason: 'Email input field not found' }};
    }}

    setNativeValue(inputs[0], emailVal);

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextLabel = '';
    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextLabel = raw;
            break;
        }}
    }}
    if (!nextLabel) {{
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextLabel = raw;
                break;
            }}
        }}
    }}

    return {{ ok: Boolean(nextLabel), filled: emailVal, nextLabel: nextLabel }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)




def _select_top_two_radio_and_find_next(activity, slot, total_slots, pick_index):
    """
    Find the 3 visible radio/selector options sorted top-to-bottom.
    Randomly select one of the top 2 (pick_index = 0 or 1),
    and verify a localized Next button is visible.
    """
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const pickIdx = {int(pick_index)};
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);

    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 6 && r.height > 6;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    // Collect native radio inputs or ARIA role="radio" elements
    let options = Array.from(document.querySelectorAll('input[type="radio"]')).filter(el => !el.disabled && (isVisible(el) || (el.closest('label') && isVisible(el.closest('label')))));
    if (options.length < 3) {{
        const ariaRadios = Array.from(document.querySelectorAll('[role="radio"]')).filter(el => isVisible(el));
        if (ariaRadios.length >= 2) {{
            options = ariaRadios;
        }}
    }}

    if (options.length < 2) {{
        return {{ ok: false, reason: 'Waiting for selector/radio options', count: options.length, readyState: document.readyState }};
    }}

    // Sort top-to-bottom by screen Y position
    const sorted = options.slice().sort((a, b) => {{
        const ea = (isVisible(a) ? a : (a.closest('label') || a)).getBoundingClientRect();
        const eb = (isVisible(b) ? b : (b.closest('label') || b)).getBoundingClientRect();
        return ea.top - eb.top;
    }});

    const targetIdx = (pickIdx === 1 && sorted.length >= 2) ? 1 : 0;
    const chosen = sorted[targetIdx];
    const clickEl = chosen.closest('label') || chosen;

    if (clickEl.scrollIntoView) {{
        clickEl.scrollIntoView({{ block: 'center', inline: 'center' }});
    }}
    clickEl.click();
    if (chosen.tagName === 'INPUT' && chosen.type === 'radio') {{
        chosen.checked = true;
        chosen.dispatchEvent(new Event('input', {{ bubbles: true }}));
        chosen.dispatchEvent(new Event('change', {{ bubbles: true }}));
    }}

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextLabel = '';
    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextLabel = raw;
            break;
        }}
    }}
    if (!nextLabel) {{
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextLabel = raw;
                break;
            }}
        }}
    }}

    return {{
        ok: Boolean(nextLabel),
        totalFound: sorted.length,
        selectedIndex: targetIdx + 1,
        nextLabel: nextLabel
    }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)




def _ordered_sign_entries(lang_code):
    """Return ordered list of [lang_key, word] with selected language prioritized."""
    base = (lang_code or "en").replace("-", "_").lower()
    base_short = base.split("_")[0]
    ordered = []
    seen = set()

    for k, words in SIGN_BUTTON_WORDS.items():
        kl = k.lower()
        if kl == base or kl == base_short or kl.split("_")[0] == base_short:
            for w in words:
                item = (k, w)
                if item not in seen:
                    ordered.append([k, w])
                    seen.add(item)

    for k, words in SIGN_BUTTON_WORDS.items():
        for w in words:
            item = (k, w)
            if item not in seen:
                ordered.append([k, w])
                seen.add(item)

    return ordered


def _find_sign_button(activity, slot, total_slots, lang_code):
    """
    Find any visible button/link containing a localized Sign word.
    Normalizes curly/typographic apostrophes (e.g. S’inscrire vs S'inscrire) and whitespace.
    """
    entries_json = json.dumps(_ordered_sign_entries(lang_code), ensure_ascii=False)
    js = f"""
    const entries = {entries_json};
    function norm(s) {{
        return String(s || '')
            .replace(/[\u2018\u2019\u02BC\u0060\u00B4]/g, "'")
            .replace(/\u00A0/g, ' ')
            .replace(/\\s+/g, ' ')
            .trim()
            .toLowerCase();
    }}
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const selector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(selector));

    for (const [lang, word] of entries) {{
        const target = norm(word);
        if (!target) continue;
        let best = null;
        let bestLen = 99999;

        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const r = el.getBoundingClientRect();
            if (r.height > 160) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 80) continue;
            const n = norm(raw);
            if (n === target || n.includes(target)) {{
                if (raw.length < bestLen) {{
                    best = el;
                    bestLen = raw.length;
                }}
            }}
        }}

        if (best) {{
            const clickEl = best.closest('button, [role="button"], input[type="submit"], input[type="button"], a') || best;
            return {{ found: true, lang: lang, word: word, text: getLabel(clickEl) || getLabel(best) }};
        }}
    }}
    return {{ found: false, readyState: document.readyState }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _click_sign_button(activity, slot, total_slots, lang_code):
    """Click the visible button/link containing a localized Sign word."""
    entries_json = json.dumps(_ordered_sign_entries(lang_code), ensure_ascii=False)
    js = f"""
    const entries = {entries_json};
    function norm(s) {{
        return String(s || '')
            .replace(/[\u2018\u2019\u02BC\u0060\u00B4]/g, "'")
            .replace(/\u00A0/g, ' ')
            .replace(/\\s+/g, ' ')
            .trim()
            .toLowerCase();
    }}
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\\s+/g, ' ').trim();
    }}

    const selector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(selector));

    for (const [lang, word] of entries) {{
        const target = norm(word);
        if (!target) continue;
        let best = null;
        let bestLen = 99999;

        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const r = el.getBoundingClientRect();
            if (r.height > 160) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 80) continue;
            const n = norm(raw);
            if (n === target || n.includes(target)) {{
                if (raw.length < bestLen) {{
                    best = el;
                    bestLen = raw.length;
                }}
            }}
        }}

        if (best) {{
            const clickEl = best.closest('button, [role="button"], input[type="submit"], input[type="button"], a') || best;
            const text = getLabel(clickEl) || getLabel(best);
            clickEl.scrollIntoView({{ block: 'center', inline: 'center' }});
            clickEl.click();
            return {{ clicked: true, lang: lang, word: word, label: text }};
        }}
    }}
    return {{ clicked: false, reason: 'Sign button not found' }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _read_password_input_value(activity, slot, total_slots):
    """Read the visible password (or first text) input value."""
    js = """
    function isVisible(el) {
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {
            return false;
        }
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }
    const pwInputs = Array.from(document.querySelectorAll('input[type="password"]')).filter(el => isVisible(el) && !el.disabled && !el.readOnly);
    if (pwInputs.length > 0) {
        return { ready: true, value: String(pwInputs[0].value || '') };
    }
    const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
    const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {
        if (!isVisible(el) || el.disabled || el.readOnly) return false;
        if (el.tagName === 'INPUT') {
            const t = (el.getAttribute('type') || 'text').toLowerCase();
            if (skipTypes.has(t)) return false;
        }
        return true;
    });
    if (inputs.length > 0) {
        return { ready: true, value: String(inputs[0].value || '') };
    }
    return { ready: false, value: '' };
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _fill_password_input(activity, slot, total_slots, pw_value):
    """Fill the visible password (or first text) input field with pw_value."""
    pw_json = json.dumps(str(pw_value), ensure_ascii=False)
    js = f"""
    const pwVal = {pw_json};
    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function setNativeValue(el, val) {{
        el.scrollIntoView({{ block: 'center', inline: 'center' }});
        el.focus();
        const proto = el.tagName === 'TEXTAREA'
            ? window.HTMLTextAreaElement.prototype
            : window.HTMLInputElement.prototype;
        const desc = Object.getOwnPropertyDescriptor(proto, 'value');
        if (desc && desc.set) {{
            desc.set.call(el, val);
        }} else {{
            el.value = val;
        }}
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
        el.blur();
    }}

    const pwInputs = Array.from(document.querySelectorAll('input[type="password"]')).filter(el => isVisible(el) && !el.disabled && !el.readOnly);
    let target = pwInputs.length > 0 ? pwInputs[0] : null;
    if (!target) {{
        const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
        const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {{
            if (!isVisible(el) || el.disabled || el.readOnly) return false;
            if (el.tagName === 'INPUT') {{
                const t = (el.getAttribute('type') || 'text').toLowerCase();
                if (skipTypes.has(t)) return false;
            }}
            return true;
        }});
        if (inputs.length > 0) target = inputs[0];
    }}

    if (!target) {{
        return {{ ok: false, reason: 'Password input field not found' }};
    }}
    setNativeValue(target, pwVal);
    return {{ ok: true }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)




def _resolve_graph_extension_id():
    """Find the installed Graph Mail Reader custom extension ID."""
    try:
        items = nexa.extensions.list()
        if isinstance(items, list):
            for item in items:
                if not isinstance(item, dict):
                    continue
                ext_id = str(item.get("id") or "").strip()
                ext_name = str(item.get("name") or "").lower()
                if "graph" in ext_id.lower() or "graph mail" in ext_name:
                    return ext_id
    except Exception:
        pass
    return GRAPH_EXT_ID


def _run_graph_mail_reader(label, full_combo_line, timeout_seconds=GRAPH_TIMEOUT_SECONDS, poll_seconds=GRAPH_POLL_SECONDS):
    """
    Set the full Hmail combo line into Graph Mail Reader v5.0 SDK 2,
    then poll readMail every 5 seconds until a recent verification code is found.
    """
    ext_id = _resolve_graph_extension_id()
    print(f"[{label}] Step 7 (Graph): Using extension '{ext_id}'...")
    try:
        ext = nexa.extensions.get(ext_id)
        ext.call("setCombo", combo=full_combo_line)
    except Exception as exc:
        print(f"[{label}] Step 7 (Graph) init error: {exc}")
        return ""

    deadline = time.time() + timeout_seconds
    attempt = 0
    while time.time() < deadline:
        attempt += 1
        try:
            print(f"[{label}] Step 7 (Graph): Read Mail attempt #{attempt}...")
            res = ext.call("readMail")
            code = ""
            if isinstance(res, dict):
                code = str(res.get("latestCode") or "").strip()
            if not code:
                code_res = ext.call("getCode")
                if isinstance(code_res, dict):
                    code = str(code_res.get("code") or "").strip()
            if code:
                print(f"[{label}] Step 7 (Graph): Code found -> {code}")
                return code
        except Exception as exc:
            print(f"[{label}] Step 7 (Graph) poll error: {exc}")

        remaining = deadline - time.time()
        if remaining <= 0:
            break
        time.sleep(min(poll_seconds, remaining))

    print(f"[{label}] Step 7 (Graph): Timed out waiting for code.")
    return ""




def _fill_code_above_next_and_find_next(activity, slot, total_slots, code_value):
    """
    Find the localized Next button, locate the visible input field directly above it,
    fill it with code_value, and return the Next button label if ready.
    """
    code_json = json.dumps(str(code_value), ensure_ascii=False)
    next_json = json.dumps(NEXT_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const codeVal = {code_json};
    const nextWords = {next_json}.map(w => w.trim().toLowerCase()).filter(Boolean);

    function isVisible(el) {{
        if (!el) return false;
        const style = window.getComputedStyle(el);
        if (!style || style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity || '1') === 0) {{
            return false;
        }}
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
    }}
    function getLabel(el) {{
        return (
            el.innerText ||
            el.textContent ||
            el.value ||
            el.getAttribute('aria-label') ||
            ''
        ).replace(/\s+/g, ' ').trim();
    }}
    function setNativeValue(el, val) {{
        el.scrollIntoView({{ block: 'center', inline: 'center' }});
        el.focus();
        const proto = el.tagName === 'TEXTAREA'
            ? window.HTMLTextAreaElement.prototype
            : window.HTMLInputElement.prototype;
        const desc = Object.getOwnPropertyDescriptor(proto, 'value');
        if (desc && desc.set) {{
            desc.set.call(el, val);
        }} else {{
            el.value = val;
        }}
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
        el.blur();
    }}

    // 1) Find the visible Next button first
    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a, div[tabindex], span[tabindex]';
    const candidates = Array.from(document.querySelectorAll(btnSelector));
    let nextBtn = null;
    let nextLabel = '';
    for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (nextWords.includes(raw.toLowerCase())) {{
            nextBtn = el;
            nextLabel = raw;
            break;
        }}
    }}
    if (!nextBtn) {{
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (nextWords.some(w => low === w || low.includes(w))) {{
                nextBtn = el;
                nextLabel = raw;
                break;
            }}
        }}
    }}

    if (!nextBtn) {{
        return {{ ok: false, reason: 'Next button not found yet', readyState: document.readyState }};
    }}

    // 2) Find visible input field directly ABOVE the Next button
    const skipTypes = new Set(['hidden', 'submit', 'button', 'checkbox', 'radio', 'file', 'image', 'reset']);
    const inputs = Array.from(document.querySelectorAll('input, textarea')).filter(el => {{
        if (!isVisible(el) || el.disabled || el.readOnly) return false;
        if (el.tagName === 'INPUT') {{
            const t = (el.getAttribute('type') || 'text').toLowerCase();
            if (skipTypes.has(t)) return false;
        }}
        return true;
    }});

    if (inputs.length === 0) {{
        return {{ ok: false, reason: 'Code input field not found yet' }};
    }}

    const btnRect = nextBtn.getBoundingClientRect();
    let bestInput = null;
    let bestDist = 999999;

    for (const inp of inputs) {{
        const r = inp.getBoundingClientRect();
        if (r.bottom <= btnRect.top + 35) {{
            const dist = Math.abs(btnRect.top - r.bottom);
            if (dist < bestDist) {{
                bestDist = dist;
                bestInput = inp;
            }}
        }}
    }}

    if (!bestInput) {{
        bestInput = inputs[0];
    }}

    setNativeValue(bestInput, codeVal);
    return {{ ok: true, filled: codeVal, nextLabel: nextLabel }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _apply_language_and_load(pid, lang_code, link, user_agent=""):
    """Apply User-Agent (if set) and language, wait for WebView recreation, then load URL reliably."""
    p = nexa.profile(pid)
    ua = str(user_agent or "").strip()
    if ua:
        try:
            p.set_user_agent("Python custom", ua)
            time.sleep(0.45)
        except Exception as exc:
            print(f"[{pid}] User-Agent apply warning: {exc}")
    p.set_language(lang_code)
    time.sleep(1.5)
    p.open_url(link)
    time.sleep(0.6)
    try:
        cur = str(p.current_url or "").strip()
        if not cur or cur == "about:blank":
            p.open_url(link)
    except Exception:
        pass


def normalize_link(raw_text):
    text = (raw_text or "").strip()
    if not text or text.lower() == "none":
        return ""
    if text.startswith(("http://", "https://")):
        return text
    if " " not in text and "." in text:
        return "https://" + text
    return "https://www.google.com/search?q=" + urllib.parse.quote_plus(text)


def main():
    activity = _find_main_activity()
    if activity is None:
        print("Error: MainActivity not found.")
        return

    cfg = prompt_setup_gui(activity)
    if not cfg["submitted"]:
        print("Cancelled.")
        return

    link = normalize_link(cfg["link"])
    if not link:
        print("No link entered.")
        return

    wt_min, wt_max = parse_wt_range(cfg.get("wt", DEFAULT_WT))
    hmail_on = bool(cfg.get("hmail_enabled", True))
    graph_on = bool(cfg.get("graph_enabled", True) and hmail_on)
    pss_on = bool(cfg.get("pss_enabled", True))
    gender_mode = str(cfg.get("gender_mode", DEFAULT_GENDER) or "R").upper()
    lang_code = str(cfg.get("lang_code", "fr-FR") or "fr-FR").strip()
    user_agent = str(cfg.get("user_agent", "") or "").strip()
    exec_mode = str(cfg.get("exec_mode", DEFAULT_EXEC_MODE) or "Syn")
    print(f"Mode: {exec_mode} | WT: {wt_min}ms-{wt_max}ms | Hmail: {'ON' if hmail_on else 'OFF'} | Graph: {'ON' if graph_on else 'OFF'} | pss: {'ON' if pss_on else 'OFF'} | Gen: {gender_mode} | Lang: {lang_code} | UA: {'Custom' if user_agent else 'Default'}")

    created_slots = []

    if not cfg["advanced_enabled"]:
        nexa.advanced.enable(False)
        prof = nexa.profiles.create_main(proxy_on=False)
        pid = str(prof.get("id", "")).strip() if isinstance(prof, dict) else ""
        pname = str(prof.get("name", "New Profile")).strip() if isinstance(prof, dict) else "New Profile"
        if not pid:
            print("Failed to create new Main Profile.")
            return

        nexa.profiles.assign_to_window(pid, window=1)
        time.sleep(0.25)
        _select_and_apply_w1_on_display(activity, pid, window_index=0)
        _apply_language_and_load(pid, lang_code, link, user_agent)
        created_slots.append({"window": 1, "profile_id": pid, "label": f"W1 ({pname})"})
    else:
        win_count = int(cfg["window_count"])
        layout_mode = str(cfg["layout"])
        orientation = str(cfg["orientation"])
        ext_floating = bool(cfg["external_floating"])

        nexa.advanced.enable(True)
        nexa.advanced.set_layout(layout_mode)
        nexa.advanced.set_window_count(win_count)
        if win_count == 2:
            nexa.advanced.set_two_window_orientation(orientation)
        time.sleep(0.3)

        for w in range(1, win_count + 1):
            prof = nexa.profiles.create_main(proxy_on=False)
            pid = str(prof.get("id", "")).strip() if isinstance(prof, dict) else ""
            pname = str(prof.get("name", f"Profile {w}")).strip() if isinstance(prof, dict) else f"Profile {w}"
            if not pid:
                print(f"Failed to create new Main Profile for Window {w}.")
                continue

            nexa.profiles.assign_to_window(pid, window=w)
            created_slots.append({"window": w, "profile_id": pid, "label": f"W{w} ({pname})"})

        if created_slots:
            _select_and_apply_w1_on_display(activity, created_slots[0]["profile_id"], window_index=0)
            time.sleep(0.4)

        for slot in created_slots:
            _apply_language_and_load(slot["profile_id"], lang_code, link, user_agent)
            print(f"{slot['label']} ({slot['profile_id']}) | Loaded: {link}")

        if win_count == 1 and ext_floating:
            try:
                nexa.advanced.set_external_floating(True)
                nexa.advanced.open_external_floating()
            except Exception as exc:
                print(f"External floating note: {exc}")

    total_slots = len(created_slots)

    def run_one_slot(slot):

        label = slot["label"]
        word1 = random.choice(FIRST_WORDS)
        word2 = random.choice(SECOND_WORDS)
        deadline = time.time() + PAGE_TIMEOUT_SECONDS
        cookie_clicked = False
        form_first_seen = None
        step1_done = False

        # STEP 1: Optional Cookie Popup -> Fill 2 Word Boxes -> Wait WT -> Click Next
        print(f"[{label}] Step 1: Waiting for cookie/word boxes -> '{word1}' & '{word2}'...")
        while time.time() < deadline:
            cookie_info = _find_cookie_button(activity, slot, total_slots, lang_code)
            if isinstance(cookie_info, dict) and cookie_info.get("found"):
                btn_text = cookie_info.get("text", "Cookie")
                _wait_random_wt(wt_min, wt_max, label, f"Cookie '{btn_text}'")
                res_c = _click_cookie_button(activity, slot, total_slots, lang_code)
                if isinstance(res_c, dict) and res_c.get("clicked"):
                    cookie_clicked = True
                    form_first_seen = None
                    print(f"[{label}] Clicked cookie button: '{res_c.get('text')}'")
                    time.sleep(0.9)
                    continue

            ready_res = _check_word_boxes_ready(activity, slot, total_slots)
            if isinstance(ready_res, dict) and ready_res.get("ready"):
                can_proceed = False
                if cookie_clicked:
                    can_proceed = True
                elif form_first_seen is None:
                    form_first_seen = time.time()
                elif (time.time() - form_first_seen) >= COOKIE_GRACE_SECONDS:
                    can_proceed = True

                if can_proceed:
                    late_cookie = _find_cookie_button(activity, slot, total_slots, lang_code)
                    if isinstance(late_cookie, dict) and late_cookie.get("found"):
                        _wait_random_wt(wt_min, wt_max, label, f"Late Cookie '{late_cookie.get('text')}'")
                        _click_cookie_button(activity, slot, total_slots, lang_code)
                        cookie_clicked = True
                        time.sleep(0.8)
                        continue

                    fill_res = _fill_two_word_boxes(activity, slot, total_slots, word1, word2)
                    if isinstance(fill_res, dict) and fill_res.get("ok"):
                        next_lbl = fill_res.get("nextLabel", "Next")
                        _wait_random_wt(wt_min, wt_max, label, f"Next '{next_lbl}' (after words)")
                        click_res = _click_next_button(activity, slot, total_slots)
                        if isinstance(click_res, dict) and click_res.get("clicked"):
                            print(
                                f"[{label}] Filled '{word1}' | '{word2}' -> Clicked '{click_res.get('label')}'"
                            )
                            step1_done = True
                            break

            time.sleep(0.45)

        if not step1_done:
            print(f"[{label}] Timed out on Step 1 (word boxes / Next).")
            return

        # STEP 2: Date (1-28), Month (1-12 any language), Year (1990-2000) -> Wait WT -> Click Next
        day_val = random.randint(1, 28)
        month_val = random.randint(1, 12)
        year_val = random.randint(1990, 2000)
        step2_done = False
        deadline2 = time.time() + PAGE_TIMEOUT_SECONDS

        print(f"[{label}] Step 2: Waiting for Date/Month/Year page -> {day_val}/{month_val}/{year_val}...")
        while time.time() < deadline2:
            dmy_res = _select_date_month_year(activity, slot, total_slots, day_val, month_val, year_val)
            if isinstance(dmy_res, dict) and dmy_res.get("ok"):
                next_lbl = dmy_res.get("nextLabel", "Next")
                _wait_random_wt(wt_min, wt_max, label, f"Next '{next_lbl}' (after DOB)")
                click_res = _click_next_button(activity, slot, total_slots)
                if isinstance(click_res, dict) and click_res.get("clicked"):
                    print(
                        f"[{label}] Selected DOB: {dmy_res.get('day')} / {dmy_res.get('month')} / {dmy_res.get('year')} "
                        f"-> Clicked '{click_res.get('label')}'"
                    )
                    step2_done = True
                    break

            time.sleep(0.45)

        if not step2_done:
            print(f"[{label}] Timed out on Step 2 (Date/Month/Year / Next).")
            return

        # STEP 3: Find & click any button containing any of the 51 localized "email" words -> Wait WT -> Click
        step3_done = False
        deadline3 = time.time() + PAGE_TIMEOUT_SECONDS

        print(f"[{label}] Step 3: Waiting for Email button (51 languages)...")
        while time.time() < deadline3:
            email_info = _find_email_button(activity, slot, total_slots)
            if isinstance(email_info, dict) and email_info.get("found"):
                email_lbl = email_info.get("text", "email")
                _wait_random_wt(wt_min, wt_max, label, f"Email '{email_lbl}'")
                click_res = _click_email_button(activity, slot, total_slots)
                if isinstance(click_res, dict) and click_res.get("clicked"):
                    print(f"[{label}] Clicked Email button: '{click_res.get('label')}'")
                    step3_done = True
                    break

            time.sleep(0.45)

        if not step3_done:
            print(f"[{label}] Timed out on Step 3 (Email button).")
            return

        # STEP 4: Email Input Page (Hmail ON = E-Voult Auto, Hmail OFF = Manual Detect) -> Wait WT -> Click Next
        step4_done = False
        h_full = ""
        if hmail_on:
            print(f"[{label}] Step 4 (Hmail ON): Claiming top N entry from E-Voult Hmail...")
            deadline4 = time.time() + PAGE_TIMEOUT_SECONDS
            h_idx, h_email, h_full = claim_next_n_hmail()
            if not h_email:
                print(f"[{label}] No 'N' state Hmail entry found in E-Voult. Skipping Step 4.")
                return
            print(f"[{label}] Claimed Hmail (marked N -> U): '{h_email}' (idx={h_idx})")
            while time.time() < deadline4:
                fill_res = _fill_email_input_and_find_next(activity, slot, total_slots, h_email)
                if isinstance(fill_res, dict) and fill_res.get("ok"):
                    next_lbl = fill_res.get("nextLabel", "Next")
                    _wait_random_wt(wt_min, wt_max, label, f"Next '{next_lbl}' (after Hmail)")
                    click_res = _click_next_button(activity, slot, total_slots)
                    if isinstance(click_res, dict) and click_res.get("clicked"):
                        print(f"[{label}] Entered Hmail '{h_email}' -> Clicked '{click_res.get('label')}'")
                        step4_done = True
                        break
                time.sleep(0.45)
        else:
            print(f"[{label}] Step 4 (Hmail OFF): Waiting for you to enter an email (e.g. user@domain.com)...")
            deadline4 = time.time() + MANUAL_EMAIL_TIMEOUT_SECONDS
            while time.time() < deadline4:
                info = _read_email_input_and_next(activity, slot, total_slots)
                if isinstance(info, dict) and info.get("ready"):
                    cur_val = str(info.get("value") or "").strip()
                    next_lbl = str(info.get("nextLabel") or "").strip()
                    if cur_val and EMAIL_REGEX.match(cur_val) and next_lbl:
                        _wait_random_wt(wt_min, wt_max, label, f"Next '{next_lbl}' (detected '{cur_val}')")
                        click_res = _click_next_button(activity, slot, total_slots)
                        if isinstance(click_res, dict) and click_res.get("clicked"):
                            print(f"[{label}] Detected '{cur_val}' -> Clicked '{click_res.get('label')}'")
                            step4_done = True
                            break
                time.sleep(0.45)

        if not step4_done:
            print(f"[{label}] Timed out on Step 4 (Email input / Next).")
            return

        # STEP 5: 3 selectors (radio options) -> F=1st (0), M=2nd (1), R=50/50 random -> Wait WT -> Click Next
        if gender_mode == "F":
            pick_idx = 0
        elif gender_mode == "M":
            pick_idx = 1
        else:
            pick_idx = random.randint(0, 1)
        step5_done = False
        deadline5 = time.time() + PAGE_TIMEOUT_SECONDS

        print(f"[{label}] Step 5: Waiting for 3 selectors (Mode={gender_mode} -> option #{pick_idx + 1})...")
        while time.time() < deadline5:
            sel_res = _select_top_two_radio_and_find_next(activity, slot, total_slots, pick_idx)
            if isinstance(sel_res, dict) and sel_res.get("ok"):
                next_lbl = sel_res.get("nextLabel", "Next")
                _wait_random_wt(wt_min, wt_max, label, f"Next '{next_lbl}' (after option #{sel_res.get('selectedIndex')})")
                click_res = _click_next_button(activity, slot, total_slots)
                if isinstance(click_res, dict) and click_res.get("clicked"):
                    print(
                        f"[{label}] Selected option #{sel_res.get('selectedIndex')} (of {sel_res.get('totalFound')}) "
                        f"-> Clicked '{click_res.get('label')}'"
                    )
                    step5_done = True
                    break
            time.sleep(0.45)

        if not step5_done:
            print(f"[{label}] Timed out on Step 5 (3 selectors / Next).")
            return

        # STEP 6: Password input (pss ON = Log P Auto, pss OFF = Manual > 5 chars) -> Wait WT -> Click Sign
        step6_done = False
        if pss_on:
            try:
                log_p_val = str(nexa.log_p.get() or "").strip()
            except Exception as exc:
                print(f"[{label}] Log P read error: {exc}")
                log_p_val = ""
            if not log_p_val:
                print(f"[{label}] Step 6 (pss ON): Log P is empty! Skipping Step 6.")
                return
            print(f"[{label}] Step 6 (pss ON): Waiting for password field to fill from Log P...")
            deadline6 = time.time() + PAGE_TIMEOUT_SECONDS
            while time.time() < deadline6:
                fill_res = _fill_password_input(activity, slot, total_slots, log_p_val)
                if isinstance(fill_res, dict) and fill_res.get("ok"):
                    sign_info = _find_sign_button(activity, slot, total_slots, lang_code)
                    if isinstance(sign_info, dict) and sign_info.get("found"):
                        _wait_random_wt(
                            wt_min, wt_max, label,
                            f"Sign [{sign_info.get('lang')}] '{sign_info.get('text')}' (after Log P)"
                        )
                        click_res = _click_sign_button(activity, slot, total_slots, lang_code)
                        if isinstance(click_res, dict) and click_res.get("clicked"):
                            print(
                                f"[{label}] Filled Log P -> Clicked Sign "
                                f"[{click_res.get('lang')}] '{click_res.get('label')}'"
                            )
                            step6_done = True
                            break
                time.sleep(0.45)
        else:
            print(f"[{label}] Step 6 (pss OFF): Waiting for manual password (> 5 characters)...")
            deadline6 = time.time() + MANUAL_PSS_TIMEOUT_SECONDS
            while time.time() < deadline6:
                pw_info = _read_password_input_value(activity, slot, total_slots)
                if isinstance(pw_info, dict) and pw_info.get("ready"):
                    cur_pw = str(pw_info.get("value") or "")
                    if len(cur_pw) > 5:
                        sign_info = _find_sign_button(activity, slot, total_slots, lang_code)
                        if isinstance(sign_info, dict) and sign_info.get("found"):
                            _wait_random_wt(
                                wt_min, wt_max, label,
                                f"Sign [{sign_info.get('lang')}] '{sign_info.get('text')}' (manual pss len={len(cur_pw)})"
                            )
                            click_res = _click_sign_button(activity, slot, total_slots, lang_code)
                            if isinstance(click_res, dict) and click_res.get("clicked"):
                                print(
                                    f"[{label}] Detected manual pss (len={len(cur_pw)}) -> Clicked Sign "
                                    f"[{click_res.get('lang')}] '{click_res.get('label')}'"
                                )
                                step6_done = True
                                break
                time.sleep(0.45)

        if not step6_done:
            print(f"[{label}] Timed out on Step 6 (Password / Sign button).")
            return

        # STEP 7: Graph Mail Reader v5.0 (only if Graph ON and Hmail full line exists)
        if graph_on and h_full:
            found_code = _run_graph_mail_reader(label, h_full)
            if found_code:
                print(f"[{label}] Latest Mail Code: {found_code}")

                # STEP 8: Enter code into the field above Next -> Wait WT -> Click Next
                step8_done = False
                deadline8 = time.time() + PAGE_TIMEOUT_SECONDS
                print(f"[{label}] Step 8: Waiting for code field above Next button...")
                while time.time() < deadline8:
                    fill_res = _fill_code_above_next_and_find_next(activity, slot, total_slots, found_code)
                    if isinstance(fill_res, dict) and fill_res.get("ok"):
                        next_lbl = fill_res.get("nextLabel", "Next")
                        _wait_random_wt(wt_min, wt_max, label, f"Next '{next_lbl}' (after code '{found_code}')")
                        click_res = _click_next_button(activity, slot, total_slots)
                        if isinstance(click_res, dict) and click_res.get("clicked"):
                            print(
                                f"[{label}] Entered code '{found_code}' above Next -> Clicked '{click_res.get('label')}'"
                            )
                            step8_done = True
                            break
                    time.sleep(0.45)

                if not step8_done:
                    print(f"[{label}] Timed out on Step 8 (Code input / Next button).")

    if exec_mode == "Asyn" and total_slots > 1:
        print(f"Starting {total_slots} profile(s) in Asynchronous (parallel) mode...")
        threads = []
        for s in created_slots:
            t = threading.Thread(target=run_one_slot, args=(s,), daemon=True)
            threads.append(t)
            t.start()
        for t in threads:
            t.join()
    else:
        if exec_mode == "Asyn" and total_slots == 1:
            print("Only 1 window selected; running directly.")
        else:
            print(f"Starting {total_slots} profile(s) in Synchronous (sequential) mode...")
        for s in created_slots:
            run_one_slot(s)

    print("Done.")


if __name__ == "__main__":
    main()
