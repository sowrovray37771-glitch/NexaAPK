import json
import re
import threading
import time
import urllib.parse
from java import dynamic_proxy, jarray, jclass
import nexa

# ==============================================================================
# PRE-FILLED INPUTS (Edit here before running, or change inside the GUI popup)
# ==============================================================================
DEFAULT_LINK = "https://m.facebook.com/login/identify/"           # Example: "https://example.com"
DEFAULT_USER_AGENT = "Mozilla/5.0 (Linux; Android 16; motorola edge 50 fusion Build/W1UUIS36H.110-42-6) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/159.0.8154.101 Mobile Safari/537.36 [FB_IAB/FB4A;FBAV/591.0.0.12.56;IABMV/1;]"     # Example: "Mozilla/5.0 (Linux; Android 13; ...)"
DEFAULT_LANGUAGE = ""       # Leave "" to auto-detect current language, or e.g. "fr-FR"
DEFAULT_CLEAR_DATA = False  # False = Clear Data OFF by default, True = ON
# ==============================================================================

TARGET_PROFILE_ID = "profile_1"
COOKIE_GRACE_SECONDS = 3.5
PAGE_TIMEOUT_SECONDS = 25.0
POST_SEARCH_TIMEOUT_SECONDS = 20.0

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

SEARCH_BUTTON_WORDS = [
    "Search",
    "খুঁজুন",
    "Rechercher",
    "Suchen",
    "Buscar",
    "Pesquisar",
    "Cerca",
    "Zoeken",
    "Ara",
    "Szukaj",
    "Поиск",
    "Пошук",
    "بحث",
    "جستجو",
    "تلاش کریں",
    "खोजें",
    "खोज्नुहोस्",
    "தேடு",
    "వెతుకు",
    "തിരയുക",
    "ಹುಡುಕಿ",
    "शोधा",
    "શોધો",
    "ਖੋਜੋ",
    "সন্ধান",
    "検索",
    "검색",
    "搜索",
    "搜尋",
    "Cari",
    "Tìm kiếm",
    "ค้นหา",
    "Maghanap",
    "Tafuta",
    "Soek",
    "Hledat",
    "Hľadať",
    "Keresés",
    "Caută",
    "Αναζήτηση",
    "Sök",
    "Søk",
    "Søg",
    "Hae",
    "חפש",
    "Pretraži",
    "Претражи",
]

CREATE_NEW_WORD_PAIRS = {
    "en": [("create", "new")],
    "bn": [("নতুন", "তৈরি")],
    "fr": [("créer", "nouveau"), ("créer", "nouvelle")],
    "de": [("neues", "erstellen"), ("neu", "erstellen")],
    "es": [("crear", "nuevo"), ("crear", "nueva")],
    "pt": [("criar", "novo"), ("criar", "nova")],
    "it": [("crea", "nuovo"), ("crea", "nuova")],
    "nl": [("nieuw", "maken"), ("nieuwe", "maken")],
    "tr": [("yeni", "oluştur")],
    "pl": [("utwórz", "nowe"), ("utwórz", "nowy")],
    "ru": [("создать", "новый"), ("создать", "нов")],
    "uk": [("створити", "новий"), ("створити", "нов")],
    "ar": [("إنشاء", "جديد")],
    "fa": [("ایجاد", "جدید")],
    "ur": [("نیا", "بنائیں")],
    "hi": [("नया", "बनाएँ"), ("नया", "बनाएं")],
    "ne": [("नयाँ", "बनाउनुहोस्")],
    "ta": [("புதிய", "உருவாக்கு")],
    "te": [("కొత్త", "సృష్టించండి")],
    "ml": [("പുതിയ", "സൃഷ്ടിക്കുക")],
    "kn": [("ಹೊಸ", "ರಚಿಸಿ")],
    "mr": [("नवीन", "तयार")],
    "gu": [("નવું", "બનાવો")],
    "pa": [("ਨਵਾਂ", "ਬਣਾਓ")],
    "as": [("নতুন", "সৃষ্টি")],
    "ja": [("新規", "作成")],
    "ko": [("새로", "만들기")],
    "zh": [("创建", "新"), ("建立", "新")],
    "id": [("buat", "baru")],
    "ms": [("buat", "baharu"), ("buat", "baru")],
    "vi": [("tạo", "mới")],
    "th": [("สร้าง", "ใหม่")],
    "fil": [("gumawa", "bago")],
    "sw": [("fungua", "mpya")],
    "af": [("skep", "nuwe")],
    "cs": [("vytvořit", "nový"), ("vytvořit", "nov")],
    "sk": [("vytvoriť", "nový"), ("vytvoriť", "nov")],
    "hu": [("új", "létrehozása")],
    "ro": [("creează", "nou"), ("creează", "nouă")],
    "el": [("δημιουργία", "νέου"), ("δημιουργία", "νέ")],
    "sv": [("skapa", "ny")],
    "no": [("opprett", "ny")],
    "nb": [("opprett", "ny")],
    "da": [("opret", "ny")],
    "fi": [("luo", "uusi")],
    "he": [("יצירת", "חדש")],
    "hr": [("stvori", "novi"), ("stvori", "nov")],
    "sr": [("направи", "нови"), ("направи", "нов")],
}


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
    try:
        cfg = nexa.settings.get(TARGET_PROFILE_ID)
        if isinstance(cfg, dict):
            lang = str(cfg.get("language", "")).strip()
            if lang and lang.lower() != "none":
                return lang
    except Exception:
        pass
    return "en-US"


def _get_initial_advanced_state():
    state = {
        "enabled": False,
        "window_count": 2,
        "layout": "fixed",
        "orientation": "horizontal",
        "external_floating": False,
    }
    try:
        adv = nexa.advanced.get()
        if isinstance(adv, dict):
            state["enabled"] = bool(adv.get("enabled", False))
            wc = int(adv.get("window_count", 2) or 2)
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
        "link": str(DEFAULT_LINK or "").strip(),
        "user_agent": str(DEFAULT_USER_AGENT or "").strip(),
        "clear_data": bool(DEFAULT_CLEAR_DATA),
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

            # 1) Pre-filled Editable Link Input
            link_label = TextView(activity)
            link_label.setText("Link:")
            link_label.setTypeface(Typeface.DEFAULT_BOLD)
            root.addView(link_label)

            link_input = EditText(activity)
            link_input.setHint("https://example.com")
            link_input.setSingleLine(True)
            link_input.setInputType(
                InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI
            )
            if state["link"]:
                link_input.setText(state["link"])
            link_input.setLayoutParams(
                LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            )
            root.addView(link_input)

            # 2) Pre-filled Editable User-Agent Input
            ua_label = TextView(activity)
            ua_label.setText("User-Agent (applied to browser on open):")
            ua_label.setTypeface(Typeface.DEFAULT_BOLD)
            ua_label.setPadding(0, int(8 * dp), 0, 0)
            root.addView(ua_label)

            ua_input = EditText(activity)
            ua_input.setHint("Paste custom User-Agent (leave empty for current)")
            ua_input.setSingleLine(True)
            ua_input.setInputType(InputType.TYPE_CLASS_TEXT)
            if state["user_agent"]:
                ua_input.setText(state["user_agent"])
            ua_input.setLayoutParams(
                LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            )
            root.addView(ua_input)

            # 3) Clear Data Toggle Switch Row (Default OFF)
            clear_row = LinearLayout(activity)
            clear_row.setOrientation(LinearLayout.HORIZONTAL)
            clear_row.setGravity(Gravity.CENTER_VERTICAL)
            clear_row_params = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
            clear_row_params.topMargin = int(10 * dp)
            clear_row.setLayoutParams(clear_row_params)

            clear_title = TextView(activity)
            clear_title.setText("Clear Data Before Link Load:")
            clear_title.setTypeface(Typeface.DEFAULT_BOLD)
            clear_title.setLayoutParams(LayoutParams(0, LayoutParams.WRAP_CONTENT, float(1.0)))
            clear_row.addView(clear_title)

            clear_toggle_btn = TextView(activity)
            clear_toggle_btn.setLayoutParams(
                LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT)
            )
            clear_row.addView(clear_toggle_btn)
            root.addView(clear_row)

            def refresh_clear_ui():
                if state["clear_data"]:
                    clear_toggle_btn.setText("ON")
                    style_chip(clear_toggle_btn, True)
                else:
                    clear_toggle_btn.setText("OFF")
                    style_chip(clear_toggle_btn, False)

            def on_toggle_clear(_v):
                state["clear_data"] = not state["clear_data"]
                refresh_clear_ui()

            l_clear = _ViewClick(on_toggle_clear)
            keep_refs.append(l_clear)
            clear_toggle_btn.setOnClickListener(l_clear)
            refresh_clear_ui()

            # 4) Advanced Mode Toggle Row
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
                    adv_toggle_btn.setText("OFF (Profile 1)")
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
                state["link"] = str(link_input.getText().toString())
                state["user_agent"] = str(ua_input.getText().toString()).strip()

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


def _render_split_workspace_silently(activity):
    """Render W1..Wn tiles on screen without opening any popup or changing manual selection."""
    if activity is None:
        return
    done = threading.Event()

    def run_on_ui():
        try:
            m = activity.getClass().getDeclaredMethod("renderSplitWorkspace")
            m.setAccessible(True)
            m.invoke(activity)
        except Exception:
            pass
        finally:
            done.set()

    activity.runOnUiThread(_Runnable(run_on_ui))
    done.wait(1.5)


def _configure_profile_silently(pid, label, user_agent, lang_code):
    """Apply UA & Language to a specific Profile via background handle (recreates WebViews cleanly)."""
    p = nexa.profile(pid)
    if user_agent:
        print(f"[{label}] Applying User-Agent silently: {user_agent}")
        p.set_user_agent("Python custom", user_agent)
        time.sleep(0.35)

    p.set_language(lang_code)
    time.sleep(0.45)


def setup_workspace_slots(activity, cfg):
    """Create and assign profiles silently without affecting manual UI controls (v1.1.30)."""
    user_agent = str(cfg.get("user_agent", "") or "").strip()
    lang_code = str(cfg.get("lang_code", "en-US") or "en-US").strip()

    if not cfg["advanced_enabled"]:
        print("Normal mode: targeting fixed Profile 1 silently.")
        try:
            nexa.advanced.enable(False)
            time.sleep(0.2)
        except Exception:
            pass

        _configure_profile_silently(TARGET_PROFILE_ID, "Profile 1", user_agent, lang_code)
        return [{"window": 1, "profile_id": TARGET_PROFILE_ID, "label": "Profile 1"}]

    win_count = int(cfg["window_count"])
    layout_mode = str(cfg["layout"])
    orientation = str(cfg["orientation"])
    ext_floating = bool(cfg["external_floating"])

    print(
        f"Advanced mode ON (silent): Windows={win_count}, Layout={layout_mode}"
        + (f", Orientation={orientation}" if win_count == 2 else "")
    )

    nexa.advanced.enable(True)
    nexa.advanced.set_layout(layout_mode)
    nexa.advanced.set_window_count(win_count)
    if win_count == 2:
        nexa.advanced.set_two_window_orientation(orientation)
    time.sleep(0.25)

    slots = []
    for w in range(1, win_count + 1):
        prof = nexa.profiles.create_main(proxy_on=False)
        pid = str(prof.get("id", "")).strip() if isinstance(prof, dict) else ""
        pname = str(prof.get("name", f"Profile {w}")).strip() if isinstance(prof, dict) else f"Profile {w}"
        if not pid:
            raise RuntimeError(f"Failed to create new Main Profile for Window {w}.")

        nexa.profiles.assign_to_window(pid, window=w)
        time.sleep(0.2)

        label = f"W{w} ({pname})"
        _configure_profile_silently(pid, label, user_agent, lang_code)

        slots.append({"window": w, "profile_id": pid, "label": label})
        print(f"Configured silently: {label} -> {pid}")

    if win_count > 1:
        _render_split_workspace_silently(activity)
    elif win_count == 1 and ext_floating:
        try:
            nexa.advanced.set_external_floating(True)
            nexa.advanced.open_external_floating()
        except Exception as exc:
            print(f"External floating note: {exc}")

    return slots


def _clear_and_navigate_slot(slot, link, clear_data):
    """Clear data (if enabled) and load URL on target profile without changing manual selection."""
    pid = slot["profile_id"]
    p = nexa.profile(pid)
    try:
        if clear_data:
            p.clear_data()
            time.sleep(0.4)
        p.open_url(link)
        return True, None
    except Exception as exc:
        return False, str(exc)


def normalize_link(raw_text):
    text = (raw_text or "").strip()
    if not text or text.lower() == "none":
        return ""
    if text.startswith(("http://", "https://")):
        return text
    if " " not in text and "." in text:
        return "https://" + text
    return "https://www.google.com/search?q=" + urllib.parse.quote_plus(text)


def _extract_evoult_value(item):
    if isinstance(item, str):
        val = item.strip()
        return val if val else ""
    if isinstance(item, dict):
        for key in ("value", "number", "text", "data", "entry", "content", "item"):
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


def claim_next_n_evoult_number():
    """Claim top-most 'N' number in E-Voult and immediately mark it 'U' to reserve it."""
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
        print(f"E-Voult claim warning: {exc}")

    return None, ""


def find_live_number_index(number_value, expected_idx=None, preferred_status=None):
    """Find current index of number_value in E-Voult Number."""
    try:
        items = nexa.evoult.list(mode="Number")
        if not isinstance(items, list):
            return expected_idx

        if expected_idx is not None and 0 <= expected_idx < len(items):
            if _extract_evoult_value(items[expected_idx]) == number_value:
                if not preferred_status or _extract_evoult_status(items[expected_idx]) == preferred_status:
                    return expected_idx

        if preferred_status:
            for idx, item in enumerate(items):
                if (
                    _extract_evoult_value(item) == number_value
                    and _extract_evoult_status(item) == preferred_status
                ):
                    return idx

        for idx, item in enumerate(items):
            if _extract_evoult_value(item) == number_value:
                return idx
    except Exception as exc:
        print(f"Live index lookup warning: {exc}")

    return expected_idx


def restore_number_to_n(number_value, expected_idx=None):
    """Restore a reserved number back to 'N' if page load/search failed before checking."""
    live_idx = find_live_number_index(number_value, expected_idx, preferred_status="U")
    if live_idx is not None:
        nexa.evoult.set_status(live_idx, "N", mode="Number")
        print(f"Restored {number_value} back to N for retry.")


def move_number_to_lucky_nb(number_value, expected_idx=None):
    """Add number_value to Lucky NB and remove it from Number."""
    nexa.evoult.add(number_value, mode="Lucky NB")
    live_idx = find_live_number_index(number_value, expected_idx, preferred_status="U")
    if live_idx is not None:
        nexa.evoult.delete(live_idx, mode="Number")
    print(f"Moved to Lucky NB and removed from Number: {number_value}")


def _resolve_slot_webview(activity, slot, total_slots):
    """Locate the exact WebView for slot['profile_id'] without changing focus or manual selection."""
    Class = jclass("java.lang.Class")
    Modifier = jclass("java.lang.reflect.Modifier")
    View = jclass("android.view.View")
    ViewGroupCls = Class.forName("android.view.ViewGroup")
    WebViewCls = Class.forName("android.webkit.WebView")
    MapCls = Class.forName("java.util.Map")
    ListCls = Class.forName("java.util.List")

    pid = slot["profile_id"]
    win_idx = int(slot["window"]) - 1

    # 1) Direct O(1) lookup from MainActivity.profileSessions[pid].tabs[currentTab]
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

    # 2) Fallback: traverse WebViews in DecorView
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

    target_url = ""
    try:
        target_url = str(nexa.profile(pid).current_url or "").strip()
    except Exception:
        pass

    if target_url and target_url != "about:blank":
        for wv in found:
            try:
                if str(wv.getUrl() or "").strip() == target_url:
                    return wv
            except Exception:
                pass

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
    """Evaluate JavaScript inside the slot's WebView without changing focus or front Z-order."""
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


def _try_click_cookie_button(activity, slot, total_slots, lang_code):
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
            return {{ clicked: true, text: text, pair: pair }};
        }}
    }}
    return {{ clicked: false, readyState: document.readyState }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _check_search_page_ready(activity, slot, total_slots):
    words_json = json.dumps(SEARCH_BUTTON_WORDS, ensure_ascii=False)
    js = f"""
    const searchWords = {words_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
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

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a';
    let foundBtn = null;
    let foundLabel = '';
    for (const el of document.querySelectorAll(btnSelector)) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        const low = raw.toLowerCase();
        if (searchWords.includes(low)) {{
            foundBtn = el;
            foundLabel = raw;
            break;
        }}
    }}
    if (!foundBtn) {{
        for (const el of document.querySelectorAll(btnSelector)) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (searchWords.some(w => low === w || low.includes(w))) {{
                foundBtn = el;
                foundLabel = raw;
                break;
            }}
        }}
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

    return {{
        ready: Boolean(foundBtn && inputs.length > 0),
        hasButton: Boolean(foundBtn),
        buttonText: foundLabel,
        inputCount: inputs.length,
        readyState: document.readyState
    }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _fill_number_and_click_search(activity, slot, total_slots, number_value):
    words_json = json.dumps(SEARCH_BUTTON_WORDS, ensure_ascii=False)
    num_json = json.dumps(str(number_value), ensure_ascii=False)
    js = f"""
    const searchWords = {words_json}.map(w => w.trim().toLowerCase()).filter(Boolean);
    const numberValue = {num_json};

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

    const btnSelector = 'button, [role="button"], input[type="submit"], input[type="button"], a';
    let searchBtn = null;
    let btnLabel = '';

    for (const el of document.querySelectorAll(btnSelector)) {{
        if (!isVisible(el)) continue;
        const raw = getLabel(el);
        if (!raw || raw.length > 40) continue;
        if (searchWords.includes(raw.toLowerCase())) {{
            searchBtn = el;
            btnLabel = raw;
            break;
        }}
    }}
    if (!searchBtn) {{
        for (const el of document.querySelectorAll(btnSelector)) {{
            if (!isVisible(el)) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 35) continue;
            const low = raw.toLowerCase();
            if (searchWords.some(w => low === w || low.includes(w))) {{
                searchBtn = el;
                btnLabel = raw;
                break;
            }}
        }}
    }}

    if (!searchBtn) {{
        return {{ ok: false, reason: 'Search button not found' }};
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

    if (!inputs.length) {{
        return {{ ok: false, reason: 'Input field not found' }};
    }}

    const btnRect = searchBtn.getBoundingClientRect();
    let targetInput = null;
    let bestDist = 999999;

    for (const inp of inputs) {{
        const r = inp.getBoundingClientRect();
        if (r.bottom <= btnRect.top + 35) {{
            const dist = Math.abs(btnRect.top - r.bottom);
            if (dist < bestDist) {{
                bestDist = dist;
                targetInput = inp;
            }}
        }}
    }}

    if (!targetInput) {{
        const form = searchBtn.closest('form');
        if (form) {{
            targetInput = inputs.find(inp => form.contains(inp)) || inputs[0];
        }} else {{
            targetInput = inputs[0];
        }}
    }}

    targetInput.scrollIntoView({{ block: 'center', inline: 'center' }});
    targetInput.focus();

    const proto = targetInput.tagName === 'TEXTAREA'
        ? window.HTMLTextAreaElement.prototype
        : window.HTMLInputElement.prototype;
    const desc = Object.getOwnPropertyDescriptor(proto, 'value');
    if (desc && desc.set) {{
        desc.set.call(targetInput, numberValue);
    }} else {{
        targetInput.value = numberValue;
    }}

    targetInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
    targetInput.dispatchEvent(new Event('change', {{ bubbles: true }}));

    const preUrl = String(window.location.href || '');
    const preText = String((document.body && document.body.innerText) || '').replace(/\\s+/g, ' ').trim().slice(0, 500);
    window.__nexaPreSearchMarker = 'active';

    const clickTarget = searchBtn.closest('button, [role="button"], input[type="submit"], input[type="button"], a') || searchBtn;
    clickTarget.scrollIntoView({{ block: 'center', inline: 'center' }});
    clickTarget.click();

    return {{
        ok: true,
        filled: targetInput.value,
        clickedButton: btnLabel,
        preUrl: preUrl,
        preText: preText
    }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


def _inspect_post_search_page(activity, slot, total_slots, lang_code, pre_url, pre_text):
    create_pairs_json = json.dumps(
        _ordered_pairs(CREATE_NEW_WORD_PAIRS, lang_code), ensure_ascii=False
    )
    pre_url_json = json.dumps(pre_url or "", ensure_ascii=False)
    pre_text_json = json.dumps(pre_text or "", ensure_ascii=False)

    js = f"""
    const pairs = {create_pairs_json};
    const preUrl = {pre_url_json};
    const preText = {pre_text_json};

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

    let matchedText = '';
    let matchedPair = null;

    for (const pair of pairs) {{
        const w1 = pair[0].toLowerCase();
        const w2 = pair[1].toLowerCase();
        for (const el of candidates) {{
            if (!isVisible(el)) continue;
            const r = el.getBoundingClientRect();
            if (r.height > 140) continue;
            const raw = getLabel(el);
            if (!raw || raw.length > 80) continue;
            const low = raw.toLowerCase();
            if (low.includes(w1) && low.includes(w2)) {{
                matchedText = raw;
                matchedPair = pair;
                break;
            }}
        }}
        if (matchedText) break;
    }}

    const curUrl = String(window.location.href || '');
    const curText = String((document.body && document.body.innerText) || '').replace(/\\s+/g, ' ').trim().slice(0, 500);
    const navigated = window.__nexaPreSearchMarker !== 'active';
    const urlChanged = curUrl !== preUrl;
    const textChanged = Boolean(curText) && curText !== preText;

    return {{
        foundCreateNew: Boolean(matchedText),
        matchedText: matchedText,
        matchedPair: matchedPair,
        readyState: document.readyState,
        navigated: navigated,
        urlChanged: urlChanged,
        textChanged: textChanged,
        hasContent: curText.length > 0
    }};
    """
    return _eval_js_for_slot(activity, slot, total_slots, js)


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

    lang_code = cfg["lang_code"]
    clear_data = bool(cfg["clear_data"])

    try:
        slots = setup_workspace_slots(activity, cfg)
    except Exception as exc:
        print(f"Workspace setup failed: {exc}")
        return

    total_slots = len(slots)
    lucky_count = 0
    used_count = 0
    no_more_numbers = False

    workers = []
    for slot in slots:
        workers.append(
            {
                "slot": slot,
                "state": "IDLE",
                "cycle": 0,
                "number": "",
                "orig_idx": None,
                "state_started_at": 0.0,
                "next_poll_at": 0.0,
                "cookie_clicked": False,
                "search_first_seen": None,
                "pre_url": "",
                "pre_text": "",
                "page_transition_seen": False,
                "settle_deadline": 0.0,
            }
        )

    print(
        f"Running {total_slots} independent worker(s) | Clear Data: {'ON' if clear_data else 'OFF'} | Manual controls unlocked."
    )

    while True:
        now = time.time()
        all_idle = True

        for w in workers:
            slot = w["slot"]
            label = slot["label"]

            if now < w["next_poll_at"]:
                if w["state"] != "IDLE":
                    all_idle = False
                continue

            # ------------------------------------------------------------------
            # STATE 1: IDLE -> Claim next 'N' number and start independent cycle
            # ------------------------------------------------------------------
            if w["state"] == "IDLE":
                idx, num = claim_next_n_evoult_number()
                if not num:
                    no_more_numbers = True
                    continue

                no_more_numbers = False
                all_idle = False
                w["cycle"] += 1
                w["number"] = num
                w["orig_idx"] = idx
                w["cookie_clicked"] = False
                w["search_first_seen"] = None
                w["page_transition_seen"] = False
                w["settle_deadline"] = 0.0

                ok, err = _clear_and_navigate_slot(slot, link, clear_data)
                if not ok:
                    print(f"[{label}] Navigation failed ({err}); restoring {num} to N.")
                    restore_number_to_n(num, idx)
                    w["number"] = ""
                    w["next_poll_at"] = time.time() + 1.2
                    continue

                print(
                    f"[{label}] Cycle {w['cycle']} | Claimed {num} | "
                    f"{'Cleared data & loaded' if clear_data else 'Loaded'} link"
                )
                w["state"] = "WAIT_SEARCH_PAGE"
                w["state_started_at"] = time.time()
                w["next_poll_at"] = time.time() + 1.0
                continue

            all_idle = False

            # ------------------------------------------------------------------
            # STATE 2: WAIT_SEARCH_PAGE -> Click cookie if shown, then Search
            # ------------------------------------------------------------------
            if w["state"] == "WAIT_SEARCH_PAGE":
                cookie_res = _try_click_cookie_button(
                    activity, slot, total_slots, lang_code
                )
                if isinstance(cookie_res, dict) and cookie_res.get("clicked"):
                    w["cookie_clicked"] = True
                    w["search_first_seen"] = None
                    print(f"[{label}] Clicked cookie button: {cookie_res.get('text')}")
                    w["next_poll_at"] = time.time() + 0.9
                    continue

                ready_res = _check_search_page_ready(activity, slot, total_slots)
                if isinstance(ready_res, dict) and ready_res.get("ready"):
                    can_proceed = False
                    if w["cookie_clicked"]:
                        can_proceed = True
                    elif w["search_first_seen"] is None:
                        w["search_first_seen"] = time.time()
                    elif (time.time() - w["search_first_seen"]) >= COOKIE_GRACE_SECONDS:
                        can_proceed = True

                    if can_proceed:
                        late_cookie = _try_click_cookie_button(
                            activity, slot, total_slots, lang_code
                        )
                        if isinstance(late_cookie, dict) and late_cookie.get("clicked"):
                            w["cookie_clicked"] = True
                            print(f"[{label}] Clicked late cookie: {late_cookie.get('text')}")
                            w["next_poll_at"] = time.time() + 0.8
                            continue

                        res = _fill_number_and_click_search(
                            activity, slot, total_slots, w["number"]
                        )
                        if isinstance(res, dict) and res.get("ok"):
                            print(
                                f"[{label}] Entered '{res.get('filled')}' -> clicked '{res.get('clickedButton')}'"
                            )
                            w["pre_url"] = res.get("preUrl", "")
                            w["pre_text"] = res.get("preText", "")
                            w["state"] = "WAIT_CREATE_NEW"
                            w["state_started_at"] = time.time()
                            w["page_transition_seen"] = False
                            w["settle_deadline"] = 0.0
                            w["next_poll_at"] = time.time() + 0.8
                            continue
                        else:
                            reason = res.get("reason") or res.get("error") if isinstance(res, dict) else str(res)
                            print(f"[{label}] Search failed ({reason}); restoring {w['number']} to N.")
                            restore_number_to_n(w["number"], w["orig_idx"])
                            w["number"] = ""
                            w["state"] = "IDLE"
                            w["next_poll_at"] = time.time() + 1.0
                            continue

                if (time.time() - w["state_started_at"]) > PAGE_TIMEOUT_SECONDS:
                    print(f"[{label}] Search page timeout; restoring {w['number']} to N.")
                    restore_number_to_n(w["number"], w["orig_idx"])
                    w["number"] = ""
                    w["state"] = "IDLE"
                    w["next_poll_at"] = time.time() + 0.8
                    continue

                w["next_poll_at"] = time.time() + 0.35
                continue

            # ------------------------------------------------------------------
            # STATE 3: WAIT_CREATE_NEW -> Check post-search result & update E-Voult
            # ------------------------------------------------------------------
            if w["state"] == "WAIT_CREATE_NEW":
                cookie_res = _try_click_cookie_button(
                    activity, slot, total_slots, lang_code
                )
                if isinstance(cookie_res, dict) and cookie_res.get("clicked"):
                    print(f"[{label}] Clicked post-search cookie: {cookie_res.get('text')}")
                    w["next_poll_at"] = time.time() + 0.7
                    continue

                info = _inspect_post_search_page(
                    activity,
                    slot,
                    total_slots,
                    lang_code,
                    w["pre_url"],
                    w["pre_text"],
                )

                if isinstance(info, dict) and not info.get("error"):
                    if info.get("foundCreateNew"):
                        matched_btn = info.get("matchedText", "")
                        print(f"[{label}] Matched '{matched_btn}' -> Moving {w['number']} to Lucky NB")
                        move_number_to_lucky_nb(w["number"], w["orig_idx"])
                        lucky_count += 1
                        w["number"] = ""
                        w["state"] = "IDLE"
                        w["next_poll_at"] = time.time() + 0.2
                        continue

                    if info.get("navigated") or info.get("urlChanged") or info.get("textChanged"):
                        w["page_transition_seen"] = True

                    if (
                        w["page_transition_seen"]
                        and info.get("readyState") == "complete"
                        and info.get("hasContent")
                    ):
                        if w["settle_deadline"] == 0.0:
                            w["settle_deadline"] = time.time() + 0.65
                        elif time.time() >= w["settle_deadline"]:
                            used_count += 1
                            print(f"[{label}] Result loaded (no Create new) -> Kept U: {w['number']}")
                            w["number"] = ""
                            w["state"] = "IDLE"
                            w["next_poll_at"] = time.time() + 0.2
                            continue

                if (time.time() - w["state_started_at"]) > POST_SEARCH_TIMEOUT_SECONDS:
                    used_count += 1
                    print(f"[{label}] Post-search check finished (no Create new) -> Kept U: {w['number']}")
                    w["number"] = ""
                    w["state"] = "IDLE"
                    w["next_poll_at"] = time.time() + 0.2
                    continue

                w["next_poll_at"] = time.time() + 0.35

        if all_idle and no_more_numbers:
            print(f"\nNo more 'N' numbers left in E-Voult. Done! Lucky NB: {lucky_count} | Marked U: {used_count}")
            break

        time.sleep(0.12)


main()
