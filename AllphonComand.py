import threading
import time
import urllib.request
from java import jclass, dynamic_proxy

# ==========================================================
# EDIT ONLY THIS SECTION
# - Change any category/method name -> GUI updates automatically
# - Put a GitHub raw URL (or Python code) -> Active (Green)
# - Leave "" empty -> Updating (Gray)
# ==========================================================
APP_TITLE = "NexaAura Launcher"

# Permission / Date-Time check script (raw GitHub URL)
PERMISSION_SCRIPT_URL = (
    "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/AndroidDevicePermission.py"
)

WARNING_TITLE = "Security Warning"
WARNING_MESSAGE = (
    "Potentially Harmful App Detected\n"
    "This app may contain viruses or malicious software that could compromise your device and personal data.\n"
    "For your safety, uninstall this app and update your software to the latest secure version."
)

MENU_CONFIG = {
    "F-Method": {
        "Hmail-M1": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/Hotmail-M1.py",
        "Hmail-M2": "",
        "5 Digit-M1": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/NBphonM1.py",
        "Number-M2": "",
        "PC Clone M2": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/PC-clone-phon-M2.py",
        "Fresh-N": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/NumberCheck.py",
    },
    "I Method": {
        "M1": "",
        "M2": "",
        "M3": "",
        "M4": "",
        "M5": "",
    },
    "Others": {
        "graph reader": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/Graphreader.py",
        "Admin Access": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/adminpermission.py",
        "DIP AI": "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/refs/heads/main/Dip_AI_Scan.py",
        "C": "",
    },
}

# Colors
COLOR_BG = "#0F172A"
COLOR_CARD = "#1E293B"
COLOR_TAB_ACTIVE = "#2563EB"
COLOR_TAB_INACTIVE = "#1E293B"
COLOR_BTN_ACTIVE = "#10B981"      # Green for active methods
COLOR_BTN_UPDATING = "#334155"    # Muted slate for updating methods
COLOR_TEXT_LIGHT = "#F8FAFC"
COLOR_TEXT_MUTED = "#94A3B8"
COLOR_STATUS_WARN = "#FBBF24"
COLOR_CLOSE = "#EF4444"


def get_android_context():
    context = None
    try:
        Python = jclass("com.chaquo.python.Python")
        context = Python.getPlatform().getApplication()
    except Exception:
        pass
    if context is None:
        ActivityThread = jclass("android.app.ActivityThread")
        context = ActivityThread.currentApplication()
    if context is None:
        raise RuntimeError("Unable to access Android context.")
    return context


def get_main_activity():
    try:
        app = get_android_context()
        bridge_cls = app.getClassLoader().loadClass("com.nexabrowse01.app.BrowserBridge")
        try:
            field = bridge_cls.getDeclaredField("activityRef")
            field.setAccessible(True)
            ref = field.get(None)
            if ref is not None:
                act = ref.get()
                if act is not None:
                    return act
        except Exception:
            pass

        Modifier = jclass("java.lang.reflect.Modifier")
        WeakReference = jclass("java.lang.ref.WeakReference")
        Activity = jclass("android.app.Activity")
        for field in bridge_cls.getDeclaredFields():
            try:
                if not Modifier.isStatic(field.getModifiers()):
                    continue
                field.setAccessible(True)
                val = field.get(None)
                if val is None:
                    continue
                if isinstance(val, WeakReference):
                    val = val.get()
                if val is not None and isinstance(val, Activity):
                    return val
            except Exception:
                continue
    except Exception:
        pass
    return None


def show_toast(activity, message):
    Toast = jclass("android.widget.Toast")
    Runnable = jclass("java.lang.Runnable")

    class ToastRunnable(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()

        def run(self):
            try:
                Toast.makeText(activity, str(message), Toast.LENGTH_SHORT).show()
            except Exception:
                pass

    activity.runOnUiThread(ToastRunnable())


def show_popup_alert(title, message):
    activity = get_main_activity()
    if activity is None:
        if "nexa" in globals():
            try:
                globals()["nexa"].gui.alert(title, message)
                return
            except Exception:
                pass
        print(f"{title}: {message}")
        return

    Builder = jclass("android.app.AlertDialog$Builder")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()

    class AlertRunnable(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()

        def run(self):
            try:
                if not activity.isFinishing():
                    (
                        Builder(activity)
                        .setTitle(str(title))
                        .setMessage(str(message))
                        .setCancelable(True)
                        .setPositiveButton("OK", None)
                        .show()
                    )
            except Exception as exc:
                print(f"Popup error: {exc}")
            finally:
                done.set()

    activity.runOnUiThread(AlertRunnable())
    done.wait(3.0)


def check_remote_permission():
    """Run AndroidDevicePermission.py from GitHub and verify access & date/time."""
    try:
        req = urllib.request.Request(
            PERMISSION_SCRIPT_URL,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Cache-Control": "no-cache",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            code = resp.read().decode("utf-8")

        perm_ns = {"__name__": "__permission_check__", "__file__": PERMISSION_SCRIPT_URL}
        for key in ("nexa", "browser", "gui", "input"):
            if key in globals():
                perm_ns[key] = globals()[key]

        exec(compile(code, PERMISSION_SCRIPT_URL, "exec"), perm_ns, perm_ns)

        if "get_lock_result" not in perm_ns:
            show_popup_alert(WARNING_TITLE, WARNING_MESSAGE)
            return False

        lock_data = perm_ns["get_lock_result"](show_messages=False)
        if isinstance(lock_data, dict) and lock_data.get("ok"):
            print(lock_data.get("message", "Device & date/time verified."))
            return True

        # Any permission failure (unmatched Android ID, expired date, network/config error)
        show_popup_alert(WARNING_TITLE, WARNING_MESSAGE)
        return False

    except Exception as exc:
        print(f"Permission check failed: {exc}")
        show_popup_alert(WARNING_TITLE, WARNING_MESSAGE)
        return False


def show_launcher_gui(menu_config):
    activity = get_main_activity()
    if activity is None:
        raise RuntimeError("MainActivity is not available.")

    AlertDialogBuilder = jclass("android.app.AlertDialog$Builder")
    LinearLayout = jclass("android.widget.LinearLayout")
    LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
    ScrollView = jclass("android.widget.ScrollView")
    TextView = jclass("android.widget.TextView")
    Button = jclass("android.widget.Button")
    Color = jclass("android.graphics.Color")
    GradientDrawable = jclass("android.graphics.drawable.GradientDrawable")
    ColorDrawable = jclass("android.graphics.drawable.ColorDrawable")
    Gravity = jclass("android.view.Gravity")
    Typeface = jclass("android.graphics.Typeface")
    OnClickListener = jclass("android.view.View$OnClickListener")
    OnCancelListener = jclass("android.content.DialogInterface$OnCancelListener")
    Runnable = jclass("java.lang.Runnable")

    done = threading.Event()
    result = {"category": None, "name": None, "action": None, "error": None}
    proxy_refs = []  # Keep Python proxy references alive while dialog is open

    class BuildAndShowRunnable(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()

        def run(self):
            try:
                density = float(activity.getResources().getDisplayMetrics().density)

                def dp(v):
                    return int(round(v * density))

                def make_bg(hex_color, radius_dp=10, stroke_hex=None):
                    d = GradientDrawable()
                    d.setColor(Color.parseColor(hex_color))
                    d.setCornerRadius(float(dp(radius_dp)))
                    if stroke_hex:
                        d.setStroke(dp(1), Color.parseColor(stroke_hex))
                    return d

                categories = list(menu_config.keys())
                if not categories:
                    done.set()
                    return

                state = {"active_cat": categories[0], "dialog": None}

                # Root Card
                root = LinearLayout(activity)
                root.setOrientation(LinearLayout.VERTICAL)
                root.setPadding(dp(16), dp(16), dp(16), dp(14))
                root.setBackground(make_bg(COLOR_BG, 16, "#334155"))

                # Header Row
                header = LinearLayout(activity)
                header.setOrientation(LinearLayout.HORIZONTAL)
                header.setGravity(Gravity.CENTER_VERTICAL)

                title_tv = TextView(activity)
                title_tv.setText(APP_TITLE)
                title_tv.setTextColor(Color.parseColor(COLOR_TEXT_LIGHT))
                title_tv.setTextSize(float(18))
                title_tv.setTypeface(Typeface.DEFAULT_BOLD)
                title_lp = LayoutParams(0, LayoutParams.WRAP_CONTENT, 1.0)
                header.addView(title_tv, title_lp)

                close_btn = Button(activity)
                close_btn.setText("X")
                close_btn.setAllCaps(False)
                close_btn.setTextColor(Color.parseColor(COLOR_TEXT_LIGHT))
                close_btn.setTextSize(float(13))
                close_btn.setTypeface(Typeface.DEFAULT_BOLD)
                close_btn.setBackground(make_bg(COLOR_CLOSE, 8))
                close_btn.setPadding(0, 0, 0, 0)
                close_lp = LayoutParams(dp(34), dp(34))

                class CloseListener(dynamic_proxy(OnClickListener)):
                    def __init__(self):
                        super().__init__()

                    def onClick(self, view):
                        if state["dialog"] is not None:
                            state["dialog"].dismiss()
                        done.set()

                c_listener = CloseListener()
                proxy_refs.append(c_listener)
                close_btn.setOnClickListener(c_listener)
                header.addView(close_btn, close_lp)
                root.addView(header)

                # Legend / Status Bar
                status_tv = TextView(activity)
                status_tv.setText("Green: Active   |   Gray: Updating")
                status_tv.setTextColor(Color.parseColor(COLOR_TEXT_MUTED))
                status_tv.setTextSize(float(12))
                status_lp = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
                status_lp.setMargins(0, dp(6), 0, dp(12))
                root.addView(status_tv, status_lp)

                # Category Tabs Row
                tabs_row = LinearLayout(activity)
                tabs_row.setOrientation(LinearLayout.HORIZONTAL)
                tabs_lp = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
                tabs_lp.setMargins(0, 0, 0, dp(12))
                root.addView(tabs_row, tabs_lp)

                tab_buttons = {}

                # Scrollable Methods Area
                scroll = ScrollView(activity)
                scroll_lp = LayoutParams(LayoutParams.MATCH_PARENT, dp(300))
                methods_box = LinearLayout(activity)
                methods_box.setOrientation(LinearLayout.VERTICAL)
                scroll.addView(methods_box)
                root.addView(scroll, scroll_lp)

                def render_methods(cat_name):
                    state["active_cat"] = cat_name

                    # Update tab highlight
                    for cname, tbtn in tab_buttons.items():
                        if cname == cat_name:
                            tbtn.setBackground(make_bg(COLOR_TAB_ACTIVE, 10))
                            tbtn.setTextColor(Color.parseColor(COLOR_TEXT_LIGHT))
                        else:
                            tbtn.setBackground(make_bg(COLOR_TAB_INACTIVE, 10, "#334155"))
                            tbtn.setTextColor(Color.parseColor(COLOR_TEXT_MUTED))

                    methods_box.removeAllViews()
                    items = list(menu_config.get(cat_name, {}).items())

                    # 2-column compact button grid
                    for i in range(0, len(items), 2):
                        row = LinearLayout(activity)
                        row.setOrientation(LinearLayout.HORIZONTAL)
                        row_lp = LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)
                        row_lp.setMargins(0, 0, 0, dp(10))

                        pair = items[i:i + 2]
                        for idx, (m_name, m_action) in enumerate(pair):
                            is_active = bool(m_action and str(m_action).strip())

                            btn = Button(activity)
                            label = f"{m_name}\n[Active]" if is_active else f"{m_name}\n[Updating]"
                            btn.setText(label)
                            btn.setAllCaps(False)
                            btn.setTextSize(float(13))
                            btn.setTypeface(Typeface.DEFAULT_BOLD)
                            btn.setPadding(dp(8), dp(12), dp(8), dp(12))

                            if is_active:
                                btn.setBackground(make_bg(COLOR_BTN_ACTIVE, 12))
                                btn.setTextColor(Color.parseColor("#06281E"))
                            else:
                                btn.setBackground(make_bg(COLOR_BTN_UPDATING, 12, "#475569"))
                                btn.setTextColor(Color.parseColor(COLOR_TEXT_MUTED))

                            class MethodListener(dynamic_proxy(OnClickListener)):
                                def __init__(self, c, n, a, active):
                                    super().__init__()
                                    self.c = c
                                    self.n = n
                                    self.a = a
                                    self.active = active

                                def onClick(self, view):
                                    if not self.active:
                                        msg = f"{self.n}: Updating..."
                                        status_tv.setText(msg)
                                        status_tv.setTextColor(Color.parseColor(COLOR_STATUS_WARN))
                                        show_toast(activity, msg)
                                        print(f"[{self.c}] {msg}")
                                        return

                                    result["category"] = self.c
                                    result["name"] = self.n
                                    result["action"] = str(self.a).strip()
                                    if state["dialog"] is not None:
                                        state["dialog"].dismiss()
                                    done.set()

                            m_listener = MethodListener(cat_name, m_name, m_action, is_active)
                            proxy_refs.append(m_listener)
                            btn.setOnClickListener(m_listener)

                            blp = LayoutParams(0, LayoutParams.WRAP_CONTENT, 1.0)
                            if idx == 0 and len(pair) == 2:
                                blp.setMargins(0, 0, dp(8), 0)
                            row.addView(btn, blp)

                        if len(pair) == 1:
                            spacer = TextView(activity)
                            row.addView(spacer, LayoutParams(0, LayoutParams.WRAP_CONTENT, 1.0))

                        methods_box.addView(row, row_lp)

                # Build Tab Buttons dynamically from MENU_CONFIG keys
                for idx, cat_name in enumerate(categories):
                    tbtn = Button(activity)
                    tbtn.setText(cat_name)
                    tbtn.setAllCaps(False)
                    tbtn.setTextSize(float(13))
                    tbtn.setTypeface(Typeface.DEFAULT_BOLD)
                    tbtn.setPadding(dp(6), dp(10), dp(6), dp(10))

                    class TabListener(dynamic_proxy(OnClickListener)):
                        def __init__(self, cname):
                            super().__init__()
                            self.cname = cname

                        def onClick(self, view):
                            status_tv.setText("Green: Active   |   Gray: Updating")
                            status_tv.setTextColor(Color.parseColor(COLOR_TEXT_MUTED))
                            render_methods(self.cname)

                    tl = TabListener(cat_name)
                    proxy_refs.append(tl)
                    tbtn.setOnClickListener(tl)

                    tlp = LayoutParams(0, LayoutParams.WRAP_CONTENT, 1.0)
                    if idx < len(categories) - 1:
                        tlp.setMargins(0, 0, dp(6), 0)
                    tabs_row.addView(tbtn, tlp)
                    tab_buttons[cat_name] = tbtn

                render_methods(categories[0])

                class CancelListener(dynamic_proxy(OnCancelListener)):
                    def __init__(self):
                        super().__init__()

                    def onCancel(self, dialog):
                        done.set()

                cancel_l = CancelListener()
                proxy_refs.append(cancel_l)

                builder = AlertDialogBuilder(activity)
                builder.setView(root)
                builder.setCancelable(True)
                builder.setOnCancelListener(cancel_l)
                dialog = builder.create()
                state["dialog"] = dialog
                dialog.show()

                try:
                    win = dialog.getWindow()
                    if win is not None:
                        win.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
                except Exception:
                    pass

            except Exception as exc:
                result["error"] = str(exc)
                done.set()

    activity.runOnUiThread(BuildAndShowRunnable())

    while not done.is_set():
        done.wait(0.2)

    if result["error"]:
        raise RuntimeError(result["error"])
    return result


def execute_selected(selection):
    action = selection.get("action")
    name = selection.get("name")
    cat = selection.get("category")

    if not action:
        print("Launcher closed.")
        return

    print(f"Launching [{cat}] -> {name}...")
    act = get_main_activity()
    if act is not None:
        show_toast(act, f"Loading {name}...")

    if action.startswith(("http://", "https://")):
        req = urllib.request.Request(
            action,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Cache-Control": "no-cache",
            },
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            code = resp.read().decode("utf-8")
        source_label = action
    else:
        code = action
        source_label = f"<{name}>"

    run_ns = {"__name__": "__main__", "__file__": source_label}
    for key in ("nexa", "browser", "gui", "input"):
        if key in globals():
            run_ns[key] = globals()[key]

    exec(compile(code, source_label, "exec"), run_ns, run_ns)


if check_remote_permission():
    selected = show_launcher_gui(MENU_CONFIG)
    if selected.get("action"):
        execute_selected(selected)
