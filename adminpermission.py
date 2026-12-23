"""NexaAura Native Admin GUI for AndroidDevicePermission.py.

Run in NexaBrowser Aura (Silent Automation compatible; no input()).
Owner username: read from Main File at login
GitHub target: sowrovray37771-glitch/NexaAPK, main/AndroidDevicePermission.py
"""
import ast
import base64
import copy
import json
import pprint
import threading
import uuid
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from java import jclass, dynamic_proxy

# ======================== CONFIG ========================
OWNER_USERNAME = None
OWNER_ID = "owner-root"
GITHUB_OWNER = "sowrovray37771-glitch"
GITHUB_REPO = "NexaAPK"
GITHUB_BRANCH = "main"
GITHUB_FILE = "AndroidDevicePermission.py"
API_URL = (
    "https://api.github.com/repos/{}/{}/contents/{}".format(
        GITHUB_OWNER, GITHUB_REPO, GITHUB_FILE
    )
)
BEGIN_MARKER = "# === BEGIN MANAGED DATA ==="
END_MARKER = "# === END MANAGED DATA ==="
BD_TZ = timezone(timedelta(hours=6))
APP_TITLE = "NexaAura Admin Control"

# ======================== COLORFUL ANDROID GUI ========================
# Consistent Nexa Aura palette for every dialog/page.
BG = "#0B1220"
CARD = "#111D31"
CARD_ALT = "#17263D"
BLUE = "#2563EB"
CYAN = "#0891B2"
GREEN = "#059669"
RED = "#DC2626"
PURPLE = "#7C3AED"
AMBER = "#D97706"
WHITE = "#F8FAFC"
MUTED = "#A9B8CC"
INPUT_BG = "#F1F5F9"
INPUT_TEXT = "#0F172A"
INPUT_HINT = "#64748B"
BORDER = "#2B4160"


# ======================== ANDROID / GUI HELPERS ========================
def _dp(activity, value):
    """Convert density-independent pixels to Android screen pixels."""
    density = float(activity.getResources().getDisplayMetrics().density)
    return int(round(float(value) * density))


def _background(activity, color, radius=10, stroke=None):
    """Create a rounded Android drawable used by all GUI surfaces."""
    GradientDrawable = jclass("android.graphics.drawable.GradientDrawable")
    Color = jclass("android.graphics.Color")
    drawable = GradientDrawable()
    drawable.setColor(Color.parseColor(str(color)))
    drawable.setCornerRadius(float(_dp(activity, radius)))
    if stroke:
        drawable.setStroke(_dp(activity, 1), Color.parseColor(str(stroke)))
    return drawable


def get_android_context():
    """Get the application context from Chaquopy, with Android fallback."""
    context = None
    try:
        Python = jclass("com.chaquo.python.Python")
        context = Python.getPlatform().getApplication()
    except Exception:
        pass
    if context is None:
        try:
            ActivityThread = jclass("android.app.ActivityThread")
            context = ActivityThread.currentApplication()
        except Exception:
            context = None
    if context is None:
        raise RuntimeError("Unable to access the NexaBrowser Android context.")
    return context


def get_main_activity():
    """Resolve the currently active NexaBrowser Activity through BrowserBridge."""
    try:
        app = get_android_context()
        bridge_cls = app.getClassLoader().loadClass("com.nexabrowse01.app.BrowserBridge")

        # Preferred path used by NexaBrowser: BrowserBridge.activityRef.
        try:
            field = bridge_cls.getDeclaredField("activityRef")
            field.setAccessible(True)
            ref = field.get(None)
            if ref is not None:
                activity = ref.get()
                if activity is not None and not activity.isFinishing():
                    return activity
        except Exception:
            pass

        # Compatibility fallback for builds exposing another static Activity reference.
        Modifier = jclass("java.lang.reflect.Modifier")
        WeakReference = jclass("java.lang.ref.WeakReference")
        Activity = jclass("android.app.Activity")
        for field in bridge_cls.getDeclaredFields():
            try:
                if not Modifier.isStatic(field.getModifiers()):
                    continue
                field.setAccessible(True)
                value = field.get(None)
                if value is None:
                    continue
                if isinstance(value, WeakReference):
                    value = value.get()
                if value is not None and isinstance(value, Activity) and not value.isFinishing():
                    return value
            except Exception:
                continue
    except Exception as exc:
        print("Could not resolve NexaBrowser MainActivity: {}".format(exc))
    return None


def ask_confirm(title, message):
    """Show a native Yes/Cancel confirmation and return True only on confirmation."""
    activity = get_main_activity()
    if activity is None:
        show_message(title, message + "\\n\\nConfirmation unavailable: MainActivity not found.", True)
        return False

    Builder = jclass("android.app.AlertDialog$Builder")
    DialogClick = jclass("android.content.DialogInterface$OnClickListener")
    OnCancel = jclass("android.content.DialogInterface$OnCancelListener")
    Runnable = jclass("java.lang.Runnable")
    Color = jclass("android.graphics.Color")
    done = threading.Event()
    result = {"confirmed": False, "error": None}
    refs = []
    state = {"dialog": None}

    class ConfirmClick(dynamic_proxy(DialogClick)):
        def __init__(self, confirmed):
            super().__init__()
            self.confirmed = confirmed

        def onClick(self, dialog, which):
            result["confirmed"] = self.confirmed
            done.set()

    class CancelListener(dynamic_proxy(OnCancel)):
        def __init__(self):
            super().__init__()

        def onCancel(self, dialog):
            result["confirmed"] = False
            done.set()

    positive = ConfirmClick(True)
    negative = ConfirmClick(False)
    cancelled = CancelListener()
    refs.extend([positive, negative, cancelled])

    class ShowConfirm(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()

        def run(self):
            try:
                builder = Builder(activity)
                builder.setTitle(str(title))
                builder.setMessage(str(message))
                builder.setCancelable(True)
                builder.setPositiveButton("Confirm", positive)
                builder.setNegativeButton("Cancel", negative)
                dialog = builder.create()
                state["dialog"] = dialog
                dialog.setOnCancelListener(cancelled)
                dialog.show()
                try:
                    dialog.getButton(-1).setTextColor(Color.parseColor(GREEN))
                    dialog.getButton(-2).setTextColor(Color.parseColor(MUTED))
                except Exception:
                    pass
            except Exception as exc:
                result["error"] = str(exc)
                done.set()

    activity.runOnUiThread(ShowConfirm())
    if not done.wait(120):
        print("Confirmation dialog timed out: {}".format(title))
        return False
    if result["error"]:
        show_message("Confirmation Error", result["error"], True)
        return False
    return bool(result["confirmed"])


def _text_view(activity, text, color=WHITE, size=14, bold=False):
    TextView = jclass("android.widget.TextView")
    Color = jclass("android.graphics.Color")
    Typeface = jclass("android.graphics.Typeface")
    view = TextView(activity)
    view.setText(str(text))
    view.setTextColor(Color.parseColor(color))
    view.setTextSize(float(size))
    if bold:
        view.setTypeface(Typeface.DEFAULT, Typeface.BOLD)
    return view


def _style_button(activity, button, background, text_color=WHITE, stroke=None, radius=11):
    Color = jclass("android.graphics.Color")
    Typeface = jclass("android.graphics.Typeface")
    button.setAllCaps(False)
    button.setTextColor(Color.parseColor(text_color))
    button.setTextSize(14)
    button.setTypeface(Typeface.DEFAULT, Typeface.BOLD)
    button.setPadding(_dp(activity, 12), _dp(activity, 10), _dp(activity, 12), _dp(activity, 10))
    button.setBackground(_background(activity, background, radius, stroke))
    return button


def _dialog_window(dialog, activity):
    try:
        ColorDrawable = jclass("android.graphics.drawable.ColorDrawable")
        Color = jclass("android.graphics.Color")
        window = dialog.getWindow()
        if window is not None:
            window.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            metrics = activity.getResources().getDisplayMetrics()
            width = int(metrics.widthPixels - _dp(activity, 30))
            window.setLayout(width, -2)
    except Exception:
        pass


def _menu_color(key):
    key = str(key).lower()
    if any(word in key for word in ("delete", "remove", "logout", "revoke")):
        return RED
    if any(word in key for word in ("add", "create", "save", "confirm")):
        return GREEN
    if any(word in key for word in ("edit", "change", "role", "parent", "settings")):
        return BLUE
    if any(word in key for word in ("view", "manage", "select")):
        return PURPLE
    if "refresh" in key:
        return AMBER
    if any(word in key for word in ("exit", "back", "close", "cancel")):
        return "#475569"
    return CYAN


def show_message(title, message, error=False):
    activity = get_main_activity()
    if activity is None:
        print("{}: {}".format(title, message))
        return
    Builder = jclass("android.app.AlertDialog$Builder")
    LinearLayout = jclass("android.widget.LinearLayout")
    LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
    Button = jclass("android.widget.Button")
    Color = jclass("android.graphics.Color")
    Gravity = jclass("android.view.Gravity")
    OnClick = jclass("android.view.View$OnClickListener")
    OnCancel = jclass("android.content.DialogInterface$OnCancelListener")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()
    refs = []
    state = {"dialog": None}

    class BuildRunnable(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                root = LinearLayout(activity)
                root.setOrientation(LinearLayout.VERTICAL)
                root.setPadding(_dp(activity, 20), _dp(activity, 18), _dp(activity, 20), _dp(activity, 14))
                root.setBackground(_background(activity, CARD, 18, RED if error else BLUE))
                eyebrow = _text_view(activity, "NEXA AURA  /  ADMIN CONTROL", CYAN, 10, True)
                root.addView(eyebrow, LayoutParams(-1, -2))
                heading = _text_view(activity, title, RED if error else WHITE, 21, True)
                lp = LayoutParams(-1, -2)
                lp.setMargins(0, _dp(activity, 7), 0, _dp(activity, 9))
                root.addView(heading, lp)
                body = _text_view(activity, message, WHITE, 15, False)
                body.setLineSpacing(_dp(activity, 3), 1.0)
                root.addView(body, LayoutParams(-1, -2))
                ok = Button(activity)
                ok.setText("OK")
                _style_button(activity, ok, RED if error else BLUE)
                ok_lp = LayoutParams(-1, _dp(activity, 48))
                ok_lp.setMargins(0, _dp(activity, 18), 0, 0)
                root.addView(ok, ok_lp)
                builder = Builder(activity).setView(root).setCancelable(True)
                dialog = builder.create()
                state["dialog"] = dialog

                class OkListener(dynamic_proxy(OnClick)):
                    def __init__(self):
                        super().__init__()
                    def onClick(self, view):
                        if state["dialog"] is not None:
                            state["dialog"].dismiss()
                        done.set()
                class CancelListener(dynamic_proxy(OnCancel)):
                    def __init__(self):
                        super().__init__()
                    def onCancel(self, value):
                        done.set()
                ok_listener = OkListener()
                cancel_listener = CancelListener()
                refs.extend([ok_listener, cancel_listener])
                ok.setOnClickListener(ok_listener)
                dialog.setOnCancelListener(cancel_listener)
                dialog.show()
                _dialog_window(dialog, activity)
            except Exception as exc:
                print("Message dialog error: {}".format(exc))
                done.set()

    activity.runOnUiThread(BuildRunnable())
    done.wait(120)


def show_menu(title, subtitle, options):
    """Colorful native Android menu. Returns option key, or None on close."""
    activity = get_main_activity()
    if activity is None:
        raise RuntimeError("NexaBrowser MainActivity is not available.")
    Builder = jclass("android.app.AlertDialog$Builder")
    LinearLayout = jclass("android.widget.LinearLayout")
    LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
    ScrollView = jclass("android.widget.ScrollView")
    Button = jclass("android.widget.Button")
    Color = jclass("android.graphics.Color")
    OnClick = jclass("android.view.View$OnClickListener")
    OnCancel = jclass("android.content.DialogInterface$OnCancelListener")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()
    result = {"value": None, "error": None}
    refs = []
    state = {"dialog": None}

    class BuildRunnable(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                root = LinearLayout(activity)
                root.setOrientation(LinearLayout.VERTICAL)
                root.setPadding(_dp(activity, 17), _dp(activity, 16), _dp(activity, 17), _dp(activity, 14))
                root.setBackground(_background(activity, BG, 18, BORDER))
                eyebrow = _text_view(activity, "NEXA AURA  /  CONTROL PANEL", CYAN, 10, True)
                root.addView(eyebrow, LayoutParams(-1, -2))
                heading = _text_view(activity, title, WHITE, 20, True)
                hp = LayoutParams(-1, -2)
                hp.setMargins(0, _dp(activity, 6), 0, _dp(activity, 4))
                root.addView(heading, hp)
                if subtitle:
                    sub = _text_view(activity, subtitle, MUTED, 12, False)
                    sp = LayoutParams(-1, -2)
                    sp.setMargins(0, 0, 0, _dp(activity, 13))
                    root.addView(sub, sp)
                scroll = ScrollView(activity)
                scroll.setFillViewport(False)
                buttons = LinearLayout(activity)
                buttons.setOrientation(LinearLayout.VERTICAL)
                scroll.addView(buttons)
                root.addView(scroll, LayoutParams(-1, _dp(activity, min(470, max(190, 62 * len(options))))))
                close_button = Button(activity)
                close_button.setText("Close")
                _style_button(activity, close_button, "#334155", WHITE, BORDER)
                close_lp = LayoutParams(-1, _dp(activity, 46))
                close_lp.setMargins(0, _dp(activity, 10), 0, 0)
                root.addView(close_button, close_lp)
                dialog = Builder(activity).setView(root).setCancelable(True).create()
                state["dialog"] = dialog

                class CancelListener(dynamic_proxy(OnClick)):
                    def __init__(self):
                        super().__init__()
                    def onClick(self, view):
                        result["value"] = None
                        if state["dialog"] is not None:
                            state["dialog"].dismiss()
                        done.set()
                class BackListener(dynamic_proxy(OnCancel)):
                    def __init__(self):
                        super().__init__()
                    def onCancel(self, value):
                        result["value"] = None
                        done.set()
                close_listener = CancelListener()
                back_listener = BackListener()
                refs.extend([close_listener, back_listener])
                close_button.setOnClickListener(close_listener)
                dialog.setOnCancelListener(back_listener)

                for key, label in options:
                    button = Button(activity)
                    button.setText(str(label))
                    color = _menu_color(key)
                    _style_button(activity, button, color, WHITE, None, 12)
                    lp = LayoutParams(-1, _dp(activity, 48))
                    lp.setMargins(0, 0, 0, _dp(activity, 8))
                    class Choice(dynamic_proxy(OnClick)):
                        def __init__(self, selected_key):
                            super().__init__()
                            self.selected_key = selected_key
                        def onClick(self, view):
                            result["value"] = self.selected_key
                            if state["dialog"] is not None:
                                state["dialog"].dismiss()
                            done.set()
                    listener = Choice(key)
                    refs.append(listener)
                    button.setOnClickListener(listener)
                    buttons.addView(button, lp)
                dialog.show()
                _dialog_window(dialog, activity)
            except Exception as exc:
                result["error"] = str(exc)
                done.set()

    activity.runOnUiThread(BuildRunnable())
    done.wait()
    if result["error"]:
        raise RuntimeError(result["error"])
    return result["value"]


def _picker_initial_value(edit, picker_kind):
    raw = str(edit.getText().toString()).strip()
    now = datetime.now()
    try:
        if picker_kind == "datetime":
            parts = raw.split()
            d = datetime.strptime(parts[0], "%Y-%m-%d") if parts else now
            t = datetime.strptime(parts[1], "%H:%M") if len(parts) > 1 else now
            return d.year, d.month, d.day, t.hour, t.minute
        if picker_kind == "date":
            d = datetime.strptime(raw, "%Y-%m-%d")
            return d.year, d.month, d.day, now.hour, now.minute
        t = datetime.strptime(raw, "%H:%M")
        return now.year, now.month, now.day, t.hour, t.minute
    except Exception:
        return now.year, now.month, now.day, 14, 0


def show_form(title, subtitle, fields):
    """Colorful Android form with manual typing plus optional native date/time pickers."""
    activity = get_main_activity()
    if activity is None:
        raise RuntimeError("NexaBrowser MainActivity is not available.")
    Builder = jclass("android.app.AlertDialog$Builder")
    LinearLayout = jclass("android.widget.LinearLayout")
    LayoutParams = jclass("android.widget.LinearLayout$LayoutParams")
    ScrollView = jclass("android.widget.ScrollView")
    EditText = jclass("android.widget.EditText")
    Button = jclass("android.widget.Button")
    Color = jclass("android.graphics.Color")
    DatePickerDialog = jclass("android.app.DatePickerDialog")
    TimePickerDialog = jclass("android.app.TimePickerDialog")
    OnClick = jclass("android.view.View$OnClickListener")
    DialogClick = jclass("android.content.DialogInterface$OnClickListener")
    OnCancel = jclass("android.content.DialogInterface$OnCancelListener")
    DateSet = jclass("android.app.DatePickerDialog$OnDateSetListener")
    TimeSet = jclass("android.app.TimePickerDialog$OnTimeSetListener")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()
    result = {"value": None, "error": None}
    refs = []
    edit_fields = {}
    state = {"dialog": None}

    class BuildRunnable(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                root = LinearLayout(activity)
                root.setOrientation(LinearLayout.VERTICAL)
                root.setPadding(_dp(activity, 18), _dp(activity, 16), _dp(activity, 18), _dp(activity, 14))
                root.setBackground(_background(activity, BG, 18, BLUE))
                eyebrow = _text_view(activity, "NEXA AURA  /  SECURE INPUT", CYAN, 10, True)
                root.addView(eyebrow, LayoutParams(-1, -2))
                heading = _text_view(activity, title, WHITE, 21, True)
                hp = LayoutParams(-1, -2)
                hp.setMargins(0, _dp(activity, 6), 0, _dp(activity, 6))
                root.addView(heading, hp)
                if subtitle:
                    sub = _text_view(activity, subtitle, MUTED, 12, False)
                    sp = LayoutParams(-1, -2)
                    sp.setMargins(0, 0, 0, _dp(activity, 12))
                    root.addView(sub, sp)

                scroll = ScrollView(activity)
                scroll.setFillViewport(False)
                content = LinearLayout(activity)
                content.setOrientation(LinearLayout.VERTICAL)
                scroll.addView(content)

                for spec in fields:
                    label = _text_view(activity, spec.get("label", spec["key"]), WHITE, 13, True)
                    label_lp = LayoutParams(-1, -2)
                    label_lp.setMargins(0, _dp(activity, 9), 0, _dp(activity, 4))
                    content.addView(label, label_lp)

                    edit = EditText(activity)
                    edit.setSingleLine(True)
                    edit.setTextSize(15)
                    # Blank by default: labels identify fields; no unwanted example placeholders.
                    hint = str(spec.get("hint", "") or "")
                    if hint:
                        edit.setHint(hint)
                    edit.setText(str(spec.get("value", "")))
                    edit.setTextColor(Color.parseColor(INPUT_TEXT))
                    edit.setHintTextColor(Color.parseColor(INPUT_HINT))
                    edit.setHighlightColor(Color.parseColor("#93C5FD"))
                    edit.setPadding(_dp(activity, 12), _dp(activity, 10), _dp(activity, 12), _dp(activity, 10))
                    edit.setBackground(_background(activity, INPUT_BG, 10, "#B7C7DA"))
                    if spec.get("password"):
                        edit.setInputType(129)
                    elif spec.get("numeric"):
                        edit.setInputType(2)
                    else:
                        edit.setInputType(1)
                    content.addView(edit, LayoutParams(-1, _dp(activity, 48)))
                    edit_fields[spec["key"]] = edit

                    picker_kind = spec.get("picker")
                    if picker_kind in ("date", "time", "datetime"):
                        picker_row = LinearLayout(activity)
                        picker_row.setOrientation(LinearLayout.HORIZONTAL)
                        row_lp = LayoutParams(-1, -2)
                        row_lp.setMargins(0, _dp(activity, 5), 0, _dp(activity, 4))
                        if picker_kind in ("date", "datetime"):
                            date_button = Button(activity)
                            date_button.setText("▦  Select Date")
                            _style_button(activity, date_button, PURPLE, WHITE, None, 9)
                            date_lp = LayoutParams(0, _dp(activity, 40), 1.0)
                            if picker_kind == "datetime":
                                date_lp.setMargins(0, 0, _dp(activity, 6), 0)
                            picker_row.addView(date_button, date_lp)
                            class DateListener(dynamic_proxy(DateSet)):
                                def __init__(self, target_edit, kind):
                                    super().__init__()
                                    self.target_edit = target_edit
                                    self.kind = kind
                                def onDateSet(self, view, year, month, day):
                                    selected = "%04d-%02d-%02d" % (year, month + 1, day)
                                    if self.kind == "datetime":
                                        current = str(self.target_edit.getText().toString()).strip().split()
                                        time_value = current[1] if len(current) > 1 else "14:00"
                                        self.target_edit.setText(selected + " " + time_value)
                                    else:
                                        self.target_edit.setText(selected)
                            class DateButtonListener(dynamic_proxy(OnClick)):
                                def __init__(self, target_edit, kind):
                                    super().__init__()
                                    self.target_edit = target_edit
                                    self.kind = kind
                                def onClick(self, view):
                                    y, m, d, hh, mm = _picker_initial_value(self.target_edit, self.kind)
                                    listener = DateListener(self.target_edit, self.kind)
                                    refs.append(listener)
                                    picker_dialog = DatePickerDialog(activity, listener, y, m - 1, d)
                                    picker_dialog.show()
                                    try:
                                        picker_dialog.getButton(-1).setTextColor(Color.parseColor(CYAN))
                                        picker_dialog.getButton(-2).setTextColor(Color.parseColor(PURPLE))
                                    except Exception:
                                        pass
                            date_click = DateButtonListener(edit, picker_kind)
                            refs.append(date_click)
                            date_button.setOnClickListener(date_click)
                        if picker_kind in ("time", "datetime"):
                            time_button = Button(activity)
                            time_button.setText("◷  Select Time")
                            _style_button(activity, time_button, CYAN, WHITE, None, 9)
                            time_lp = LayoutParams(0, _dp(activity, 40), 1.0)
                            picker_row.addView(time_button, time_lp)
                            class TimeListener(dynamic_proxy(TimeSet)):
                                def __init__(self, target_edit, kind):
                                    super().__init__()
                                    self.target_edit = target_edit
                                    self.kind = kind
                                def onTimeSet(self, view, hour, minute):
                                    selected = "%02d:%02d" % (hour, minute)
                                    if self.kind == "datetime":
                                        current = str(self.target_edit.getText().toString()).strip().split()
                                        date_value = current[0] if current else datetime.now().strftime("%Y-%m-%d")
                                        self.target_edit.setText(date_value + " " + selected)
                                    else:
                                        self.target_edit.setText(selected)
                            class TimeButtonListener(dynamic_proxy(OnClick)):
                                def __init__(self, target_edit, kind):
                                    super().__init__()
                                    self.target_edit = target_edit
                                    self.kind = kind
                                def onClick(self, view):
                                    y, m, d, hh, mm = _picker_initial_value(self.target_edit, self.kind)
                                    listener = TimeListener(self.target_edit, self.kind)
                                    refs.append(listener)
                                    picker_dialog = TimePickerDialog(activity, listener, hh, mm, True)
                                    picker_dialog.show()
                                    try:
                                        picker_dialog.getButton(-1).setTextColor(Color.parseColor(CYAN))
                                        picker_dialog.getButton(-2).setTextColor(Color.parseColor(PURPLE))
                                    except Exception:
                                        pass
                            time_click = TimeButtonListener(edit, picker_kind)
                            refs.append(time_click)
                            time_button.setOnClickListener(time_click)
                        content.addView(picker_row, row_lp)

                height = min(490, max(210, 92 * len(fields) + 58))
                root.addView(scroll, LayoutParams(-1, _dp(activity, height)))
                footer = LinearLayout(activity)
                footer.setOrientation(LinearLayout.HORIZONTAL)
                cancel_button = Button(activity)
                cancel_button.setText("Cancel")
                _style_button(activity, cancel_button, "#334155", WHITE, BORDER)
                save_button = Button(activity)
                save_button.setText("Save Changes")
                _style_button(activity, save_button, BLUE, WHITE)
                cancel_lp = LayoutParams(0, _dp(activity, 46), 1.0)
                cancel_lp.setMargins(0, _dp(activity, 12), _dp(activity, 6), 0)
                save_lp = LayoutParams(0, _dp(activity, 46), 1.0)
                save_lp.setMargins(_dp(activity, 6), _dp(activity, 12), 0, 0)
                footer.addView(cancel_button, cancel_lp)
                footer.addView(save_button, save_lp)
                root.addView(footer, LayoutParams(-1, -2))

                dialog = Builder(activity).setView(root).setCancelable(True).create()
                state["dialog"] = dialog

                class SaveListener(dynamic_proxy(OnClick)):
                    def __init__(self):
                        super().__init__()
                    def onClick(self, view):
                        values = {}
                        for spec in fields:
                            value = str(edit_fields[spec["key"]].getText().toString()).strip()
                            if spec.get("required") and not value:
                                result["error"] = "{} is required.".format(spec.get("label", spec["key"]))
                                done.set()
                                if state["dialog"] is not None:
                                    state["dialog"].dismiss()
                                return
                            values[spec["key"]] = value
                        result["value"] = values
                        if state["dialog"] is not None:
                            state["dialog"].dismiss()
                        done.set()
                class CancelListener(dynamic_proxy(OnClick)):
                    def __init__(self):
                        super().__init__()
                    def onClick(self, view):
                        result["value"] = None
                        if state["dialog"] is not None:
                            state["dialog"].dismiss()
                        done.set()
                class BackListener(dynamic_proxy(OnCancel)):
                    def __init__(self):
                        super().__init__()
                    def onCancel(self, value):
                        result["value"] = None
                        done.set()
                save_listener = SaveListener()
                cancel_listener = CancelListener()
                back_listener = BackListener()
                refs.extend([save_listener, cancel_listener, back_listener])
                save_button.setOnClickListener(save_listener)
                cancel_button.setOnClickListener(cancel_listener)
                dialog.setOnCancelListener(back_listener)
                dialog.show()
                _dialog_window(dialog, activity)
            except Exception as exc:
                result["error"] = str(exc)
                done.set()

    activity.runOnUiThread(BuildRunnable())
    done.wait()
    if result["error"]:
        show_message("Input Error", result["error"], True)
        return None
    return result["value"]


# ======================== GITHUB + HIERARCHICAL ADMIN DATA ========================

def parse_expiry(value):
    cleaned = " ".join(str(value).strip().upper().split())
    formats = (
        "%Y-%m-%d %I:%M:%S %p", "%Y-%m-%d %I:%M %p",
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
    )
    for fmt in formats:
        try:
            dt = datetime.strptime(cleaned, fmt)
            if fmt == "%Y-%m-%d":
                dt = dt.replace(hour=23, minute=59, second=59)
            return dt.replace(tzinfo=BD_TZ)
        except ValueError:
            pass
    raise ValueError("Invalid date/time: {}. Use YYYY-MM-DD HH:MM (BD time).".format(value))


def api_request(token, method="GET", payload=None):
    url = API_URL + ("?ref=" + GITHUB_BRANCH if method == "GET" else "")
    headers = {
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "NexaAura-Hierarchical-Admin",
        "Cache-Control": "no-cache",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            body = response.read()
            parsed = json.loads(body.decode("utf-8")) if body else {}
            return parsed, response.headers.get("Date")
    except urllib.error.HTTPError as exc:
        messages = {
            401: "GitHub Token invalid or expired.",
            403: "GitHub permission denied or API rate limit reached. Token needs Contents: Read and write.",
            404: "GitHub Repository/File not found, or Token cannot access it. Check NexaAPK/main/AndroidDevicePermission.py.",
            409: "GitHub file changed. Refresh and retry.",
            422: "GitHub rejected the update. Check branch and repository permissions.",
        }
        raise RuntimeError(messages.get(exc.code, "GitHub HTTP error {}.".format(exc.code)))
    except urllib.error.URLError as exc:
        raise RuntimeError("Network error: {}".format(exc.reason))


def read_admins_from_source(source):
    if source.count(BEGIN_MARKER) != 1 or source.count(END_MARKER) != 1:
        raise ValueError("Managed data markers missing or duplicated in AndroidDevicePermission.py.")
    start = source.index(BEGIN_MARKER) + len(BEGIN_MARKER)
    stop = source.index(END_MARKER)
    if stop <= start:
        raise ValueError("Managed data marker order is invalid.")
    block = source[start:stop]
    tree = ast.parse(block)
    found = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id == "ADMINS":
                found.append(node)
    if len(found) != 1:
        raise ValueError("Expected exactly one ADMINS dictionary in managed data section.")
    node = found[0]
    admins = ast.literal_eval(node.value)
    if not isinstance(admins, dict):
        raise ValueError("ADMINS must be a Python dictionary.")
    lines = block.splitlines(keepends=True)
    left = start + sum(len(line) for line in lines[:node.lineno - 1])
    right = start + sum(len(line) for line in lines[:node.end_lineno])
    return admins, left, right


def read_setting(source, name):
    start = source.index(BEGIN_MARKER) + len(BEGIN_MARKER)
    end = source.index(END_MARKER)
    block = source[start:end]
    matches = [n for n in ast.parse(block).body if isinstance(n, ast.Assign)
               and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
               and n.targets[0].id == name]
    if len(matches) != 1:
        raise ValueError("Missing or duplicate setting: " + name)
    node = matches[0]
    lines = block.splitlines(keepends=True)
    left = start + sum(map(len, lines[:node.lineno - 1]))
    right = start + sum(map(len, lines[:node.end_lineno]))
    return ast.literal_eval(node.value), left, right


def normalize_parents(admins, owner):
    """Derive parent display names from immutable account IDs; never guess ownership."""
    if not isinstance(owner, str) or not owner.strip():
        raise ValueError("Invalid OWNER_USERNAME.")
    by_id = {OWNER_ID: owner}
    for name, record in admins.items():
        if not isinstance(record, dict):
            raise ValueError("Invalid account: " + str(name))
        aid = record.get("account_id")
        if not isinstance(aid, str) or not aid or aid in by_id:
            raise ValueError("Invalid or duplicate account_id: " + str(name))
        by_id[aid] = name
    for name, record in admins.items():
        pid = record.get("parent_id")
        if not isinstance(pid, str) or pid not in by_id or pid == record["account_id"]:
            raise ValueError("Invalid parent_id for " + str(name))
        record["parent"] = by_id[pid]
    return admins


def set_parent(admins, record, parent):
    record["parent_id"] = OWNER_ID if is_owner_name(parent) else admins[parent]["account_id"]
    record["parent"] = parent


def new_account_id():
    return "acct_" + uuid.uuid4().hex


def find_admin_key(admins, username):
    target = str(username).strip().casefold()
    for key in admins:
        if str(key).casefold() == target:
            return key
    return None


def role_of(record):
    return str(record.get("role", "admin")).strip().lower()


def parent_of(record):
    return str(record.get("parent", OWNER_USERNAME)).strip()


def is_owner_name(value):
    return str(value).strip().casefold() == OWNER_USERNAME.casefold()


def children_of(admins, power_name):
    return [name for name, record in admins.items()
            if role_of(record) == "admin" and parent_of(record) == power_name]


def all_device_ids(admins, exclude_admin=None, exclude_index=None):
    found = set()
    for name, record in admins.items():
        if role_of(record) != "admin" or (exclude_admin is not None and name != exclude_admin):
            continue
        for index, device in enumerate(record.get("devices", [])):
            if name == exclude_admin and index == exclude_index:
                continue
            found.add(str(device.get("device_id", "")).strip().casefold())
    return found


def validate_admins(admins):
    if not isinstance(admins, dict):
        raise ValueError("ADMINS must be a dictionary.")
    seen_names = set()
    power_names = set()
    normalize_parents(admins, OWNER_USERNAME)

    for username, record in admins.items():
        name = str(username).strip()
        if not name or name.casefold() in seen_names:
            raise ValueError("Admin username is empty or duplicated: {}".format(name))
        if name.casefold() == OWNER_USERNAME.casefold():
            raise ValueError("{} is reserved for the Super Admin.".format(OWNER_USERNAME))
        seen_names.add(name.casefold())
        if not isinstance(record, dict):
            raise ValueError("Invalid account record: {}".format(name))
        role = role_of(record)
        parent = parent_of(record)
        parse_expiry(record.get("expiry", ""))

        if role == "power_admin":
            if not is_owner_name(parent):
                raise ValueError("Power Admin {} must belong directly to {}.".format(name, OWNER_USERNAME))
            max_admins = record.get("max_admins")
            if max_admins is not None and (type(max_admins) is not int or max_admins < 0):
                raise ValueError("{}: max_admins must be a non-negative integer or None.".format(name))
            devices = record.get("devices", [])
            if not isinstance(devices, list) or devices:
                raise ValueError("Power Admin {} cannot own device records.".format(name))
            power_names.add(name)
        elif role == "admin":
            if not is_owner_name(parent):
                canonical_parent = find_admin_key(admins, parent)
                if canonical_parent is None or role_of(admins[canonical_parent]) != "power_admin":
                    raise ValueError("Admin {} must belong to {} or a Power Admin.".format(name, OWNER_USERNAME))
                if canonical_parent != parent:
                    raise ValueError("Parent name must match the exact Power Admin username: {}".format(canonical_parent))
            limit = record.get("max_devices")
            devices = record.get("devices")
            if type(limit) is not int or limit < 0:
                raise ValueError("{}: max_devices must be a non-negative integer.".format(name))
            if not isinstance(devices, list) or len(devices) > limit:
                raise ValueError("{}: Device list exceeds its Device Limit.".format(name))
            seen_device_ids = set()
            for device in devices:
                if not isinstance(device, dict):
                    raise ValueError("{}: invalid device record.".format(name))
                device_id = str(device.get("device_id", "")).strip().casefold()
                if not device_id or device_id in seen_device_ids:
                    raise ValueError("Empty or duplicate Android ID: {}".format(device_id))
                seen_device_ids.add(device_id)
                if not str(device.get("name", "Device")).strip():
                    raise ValueError("Device name cannot be empty.")
                parse_expiry((str(device.get("date", "")).strip() + " " + str(device.get("time", "")).strip()).strip())
        else:
            raise ValueError("Unknown role for {}: {}".format(name, role))

    for power_name in power_names:
        limit = admins[power_name].get("max_admins")
        child_count = len(children_of(admins, power_name))
        if limit is not None and child_count > limit:
            raise ValueError("{} has {} child Admins, exceeding its limit of {}.".format(power_name, child_count, limit))
    return True


def load_remote(token):
    global OWNER_USERNAME
    response, date_header = api_request(token, "GET")
    if response.get("encoding") != "base64":
        raise ValueError("GitHub did not return a Base64 file.")
    source = base64.b64decode(response.get("content", "")).decode("utf-8-sig")
    admins, left, right = read_admins_from_source(source)
    ast.parse(source)
    owner, _, _ = read_setting(source, "OWNER_USERNAME")
    version, _, _ = read_setting(source, "ADMIN_SCHEMA_VERSION")
    owner_id, _, _ = read_setting(source, "OWNER_ID")
    if version != 2 or owner_id != OWNER_ID:
        raise ValueError("Upload the matching Main File (schema 2) first.")
    if not isinstance(owner, str) or not owner.strip():
        raise ValueError("Invalid OWNER_USERNAME.")
    if OWNER_USERNAME is None:
        OWNER_USERNAME = owner
    elif OWNER_USERNAME != owner:
        raise PermissionError("Owner username changed. Close this session and log in again.")
    validate_admins(admins)
    if not date_header:
        raise RuntimeError("GitHub Server Date unavailable; cannot verify Admin expiry.")
    server_now = parsedate_to_datetime(date_header)
    if server_now.tzinfo is None:
        server_now = server_now.replace(tzinfo=timezone.utc)
    return {"source": source, "sha": response["sha"], "admins": admins,
            "server_now": server_now.astimezone(BD_TZ), "left": left, "right": right}


def account_is_active(record, server_now):
    return server_now <= parse_expiry(record.get("expiry", ""))


def authorize_change(old_admins, new_admins, actor):
    """Client-side role enforcement. Owner, Power Admin and Admin scopes differ."""
    if is_owner_name(actor):
        return True
    actor_key = find_admin_key(old_admins, actor)
    if actor_key is None:
        raise PermissionError("Account no longer exists.")
    actor_record = old_admins[actor_key]
    actor_role = role_of(actor_record)

    if actor_role == "power_admin":
        if not is_owner_name(parent_of(actor_record)):
            raise PermissionError("Invalid Power Admin parent.")
        old_children = set(children_of(old_admins, actor_key))
        new_children = set(children_of(new_admins, actor_key))
        for name in set(old_admins) | set(new_admins):
            if name == actor_key:
                if new_admins.get(name) != old_admins.get(name):
                    raise PermissionError("Power Admin cannot edit its own role, expiry or limits.")
            elif name in old_children or name in new_children:
                old_record = old_admins.get(name)
                new_record = new_admins.get(name)
                if new_record is not None and (role_of(new_record) != "admin" or parent_of(new_record) != actor_key):
                    raise PermissionError("Power Admin can only create/manage Admins under itself.")
                if old_record is not None and new_record is not None:
                    if role_of(old_record) != "admin" or parent_of(old_record) != actor_key:
                        raise PermissionError("Cannot change an account outside your own branch.")
            elif old_admins.get(name) != new_admins.get(name):
                raise PermissionError("Power Admin cannot change another Power Admin or another branch.")
        return True

    if actor_role == "admin":
        if set(old_admins) != set(new_admins):
            raise PermissionError("Normal Admin cannot create or delete Admin accounts.")
        for name in old_admins:
            if name != actor_key and old_admins[name] != new_admins.get(name):
                raise PermissionError("Normal Admin can only edit its own Device List.")
        old_record = old_admins[actor_key]
        new_record = new_admins.get(actor_key)
        if not isinstance(new_record, dict):
            raise PermissionError("Normal Admin account cannot be deleted.")
        for field in ("role", "parent", "expiry", "max_devices"):
            if new_record.get(field) != old_record.get(field):
                raise PermissionError("Normal Admin cannot change {}.".format(field))
        if set(new_record) != set(old_record):
            raise PermissionError("Normal Admin cannot add or remove account fields.")
        for field in old_record:
            if field != "devices" and new_record.get(field) != old_record.get(field):
                raise PermissionError("Normal Admin can only edit its Device List.")
        return True

    raise PermissionError("Unknown account role.")


def save_remote(token, snapshot, new_admins, actor):
    latest = load_remote(token)
    if latest["sha"] != snapshot["sha"]:
        raise RuntimeError("GitHub data changed since this screen opened. Refresh and retry.")
    if not is_owner_name(actor):
        actor_key = find_admin_key(latest["admins"], actor)
        if actor_key is None or not account_is_active(latest["admins"][actor_key], latest["server_now"]):
            raise PermissionError("Account expired or no longer exists.")
    validate_admins(new_admins)
    authorize_change(latest["admins"], new_admins, actor)
    _, left, right = read_admins_from_source(latest["source"])
    replacement = "ADMINS = " + pprint.pformat(new_admins, width=100, sort_dicts=False) + "\n"
    updated = latest["source"][:left] + replacement + latest["source"][right:]
    ast.parse(updated)
    for setting in ("MASTER_KEY", "MASTER_EXPIRY", "OWNER_USERNAME", "OWNER_ID", "ADMIN_SCHEMA_VERSION"):
        if read_setting(updated, setting)[0] != read_setting(latest["source"], setting)[0]:
            raise RuntimeError("Unexpected configuration change: " + setting)
    payload = {"message": "NexaAura: hierarchical Admin/device data update",
               "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"),
               "sha": latest["sha"], "branch": GITHUB_BRANCH}
    api_request(token, "PUT", payload)


# ======================== ACCOUNT / DEVICE FORMS ========================
def form_field(key, label, value="", required=True, password=False, numeric=False, hint=None):
    return {"key": key, "label": label, "value": value, "required": required,
            "password": password, "numeric": numeric, "hint": hint or ""}


def validate_username(username, admins):
    name = str(username).strip()
    if not name or any(ch.isspace() for ch in name):
        raise ValueError("Username is required and cannot contain spaces.")
    if not all(ch.isalnum() or ch in "_-" for ch in name):
        raise ValueError("Username may contain letters, numbers, underscore and hyphen only.")
    if name.casefold() == OWNER_USERNAME.casefold() or find_admin_key(admins, name) is not None:
        raise ValueError("Username already exists or is reserved.")
    return name


def ask_power_details(existing=None, creating=False):
    existing = existing or {}
    fields = []
    if creating:
        fields.append(form_field("username", "New Power Admin Username"))
    fields.extend([
        dict(form_field("expiry", "Power Admin Expiry (YYYY-MM-DD HH:MM)", existing.get("expiry", "2027-12-31 23:59")), picker="datetime"),
        form_field("max_admins", "Maximum Child Admins (blank = unlimited)",
                   "" if existing.get("max_admins") is None else str(existing.get("max_admins", "")), required=False),
    ])
    values = show_form("Add Power Admin" if creating else "Edit Power Admin", "Power Admin can manage only its own Normal Admins.", fields)
    if values is None:
        return None
    username = values.get("username", "").strip() if creating else None
    parse_expiry(values["expiry"])
    raw_limit = values.get("max_admins", "").strip()
    if raw_limit and not raw_limit.isdigit():
        raise ValueError("Maximum Child Admins must be a number or blank for unlimited.")
    limit = int(raw_limit) if raw_limit else None
    if limit is not None and limit < 0:
        raise ValueError("Maximum Child Admins cannot be negative.")
    return username, {"expiry": values["expiry"], "max_admins": limit}


def ask_admin_details(existing=None, creating=False):
    existing = existing or {}
    fields = []
    if creating:
        fields.append(form_field("username", "New Admin Username"))
    fields.extend([
        dict(form_field("expiry", "Admin Expiry (YYYY-MM-DD HH:MM)", existing.get("expiry", "2027-12-31 23:59")), picker="datetime"),
        form_field("max_devices", "Maximum Devices", str(existing.get("max_devices", 2)), numeric=True),
    ])
    values = show_form("Add Normal Admin" if creating else "Edit Admin Settings", "Bangladesh Time (UTC+6)", fields)
    if values is None:
        return None
    username = values.get("username", "").strip() if creating else None
    parse_expiry(values["expiry"])
    if not values["max_devices"].isdigit():
        raise ValueError("Maximum Devices must be a whole number.")
    limit = int(values["max_devices"])
    if limit < 0:
        raise ValueError("Maximum Devices cannot be negative.")
    return username, {"expiry": values["expiry"], "max_devices": limit}


def ask_device_details(existing=None):
    existing = existing or {}
    fields = [
        form_field("name", "Device Name", existing.get("name", "Device"), required=False),
        form_field("device_id", "Android ID", existing.get("device_id", "")),
        dict(form_field("date", "Expiry Date (YYYY-MM-DD)", existing.get("date", "2027-01-15")), picker="date"),
        dict(form_field("time", "Expiry Time (HH:MM, 24-hour)", existing.get("time", "14:00")), picker="time"),
    ]
    values = show_form("Device Details", "Enter device subscription details. Time zone: Bangladesh (UTC+6).", fields)
    if values is None:
        return None
    device_id = values["device_id"].strip().lower()
    if not device_id:
        raise ValueError("Android ID is required.")
    name = values["name"].strip() or "Device"
    datetime.strptime(values["date"], "%Y-%m-%d")
    dt = parse_expiry(values["date"] + " " + values["time"])
    return {"device_id": device_id, "date": dt.strftime("%Y-%m-%d"),
            "time": dt.strftime("%H:%M"), "name": name}


def choose_parent(admins, allow_owner=True, exclude=None):
    options = []
    excluded = set(exclude or [])
    if allow_owner:
        options.append((OWNER_USERNAME, "Directly under {} (Super Admin)".format(OWNER_USERNAME)))
    for name, record in admins.items():
        if role_of(record) == "power_admin" and name not in excluded:
            options.append((name, "Power Admin: {} | {} child Admin(s)".format(name, len(children_of(admins, name)))))
    if not options:
        raise ValueError("No available parent account.")
    return show_menu("Select Parent", "Choose who will manage this Normal Admin.", options)


# ======================== DEVICE OPERATIONS ========================
def device_summary(admin, server_now):
    lines = ["Admin: {}".format(admin.get("parent", "")),
             "Admin expiry: {}".format(admin.get("expiry", "")),
             "Devices: {} / {}".format(len(admin.get("devices", [])), admin.get("max_devices", 0))]
    for index, device in enumerate(admin.get("devices", []), 1):
        end = min(parse_expiry(admin["expiry"]), parse_expiry(device["date"] + " " + device["time"]))
        status = "Active" if server_now <= end else "Expired"
        lines.append("{}. {} | {} | {} {} | {}".format(
            index, device.get("name", "Device"), device.get("device_id", ""),
            device.get("date", ""), device.get("time", ""), status))
    if not admin.get("devices"):
        lines.append("No devices added yet.")
    return "\n".join(lines)


def choose_device(admin):
    devices = admin.get("devices", [])
    if not devices:
        show_message("Device List", "No devices available.")
        return None
    options = [(str(i), "{} — {}".format(d.get("name", "Device"), d.get("device_id", "")))
               for i, d in enumerate(devices)]
    selected = show_menu("Select Device", "Choose one device.", options)
    return int(selected) if selected is not None else None


def perform_device_action(token, snapshot, actor, target_admin, action):
    admins = copy.deepcopy(snapshot["admins"])
    key = find_admin_key(admins, target_admin)
    if key is None or role_of(admins[key]) != "admin":
        raise ValueError("Normal Admin account not found.")
    admin = admins[key]
    devices = admin["devices"]
    if action == "view":
        show_message("Device List — " + key, device_summary(admin, snapshot["server_now"]))
        return
    if action == "add":
        if len(devices) >= admin["max_devices"]:
            raise ValueError("Device limit reached: {} / {}".format(len(devices), admin["max_devices"]))
        new_device = ask_device_details()
        if new_device is None:
            return
        if new_device["device_id"] in all_device_ids(admins, exclude_admin=key):
            raise ValueError("This Android ID already exists under this Admin.")
        devices.append(new_device)
    elif action in ("edit", "delete"):
        index = choose_device(admin)
        if index is None:
            return
        if action == "edit":
            updated = ask_device_details(devices[index])
            if updated is None:
                return
            if updated["device_id"] in all_device_ids(admins, exclude_admin=key, exclude_index=index):
                raise ValueError("This Android ID already exists under this Admin.")
            devices[index] = updated
        else:
            target = devices[index]
            if not ask_confirm("Delete Device", "Delete {} ({})?".format(target.get("name", "Device"), target.get("device_id", ""))):
                return
            del devices[index]
    save_remote(token, snapshot, admins, actor)
    show_message("Saved", "Device information updated successfully on GitHub.")


# ======================== ACCOUNT MANAGEMENT ========================
def add_power_admin(token, snapshot):
    admins = copy.deepcopy(snapshot["admins"])
    details = ask_power_details(creating=True)
    if details is None:
        return
    username, settings = details
    username = validate_username(username, admins)
    admins[username] = {"account_id": new_account_id(), "parent_id": OWNER_ID, "role": "power_admin", "parent": OWNER_USERNAME,
                        "expiry": settings["expiry"], "max_admins": settings["max_admins"],
                        "max_devices": 0, "devices": []}
    save_remote(token, snapshot, admins, OWNER_USERNAME)
    show_message("Power Admin Added", "{} is now a Power Admin.".format(username))


def add_normal_admin(token, snapshot, actor, parent_name=None):
    admins = copy.deepcopy(snapshot["admins"])
    if is_owner_name(actor):
        parent = choose_parent(admins, True)
        if parent is None:
            return
    else:
        parent_key = find_admin_key(admins, actor)
        if parent_key is None or role_of(admins[parent_key]) != "power_admin":
            raise PermissionError("Only NexaBrowser or a Power Admin can create an Admin.")
        parent = parent_key
        parent_record = admins[parent]
        if not account_is_active(parent_record, snapshot["server_now"]):
            raise PermissionError("Your Power Admin subscription has expired.")
        max_admins = parent_record.get("max_admins")
        if max_admins is not None and len(children_of(admins, parent)) >= max_admins:
            raise ValueError("Your child Admin limit is full.")
    details = ask_admin_details(creating=True)
    if details is None:
        return
    username, settings = details
    username = validate_username(username, admins)
    admins[username] = {"account_id": new_account_id(), "parent_id": OWNER_ID if is_owner_name(parent) else admins[parent]["account_id"], "role": "admin", "parent": parent,
                        "expiry": settings["expiry"], "max_devices": settings["max_devices"],
                        "devices": []}
    save_remote(token, snapshot, admins, actor)
    show_message("Admin Added", "{} created under {}.".format(username, parent))


def edit_normal_admin_settings(token, snapshot, actor, target):
    admins = copy.deepcopy(snapshot["admins"])
    key = find_admin_key(admins, target)
    admin = admins[key]
    details = ask_admin_details(admin)
    if details is None:
        return
    _, settings = details
    if settings["max_devices"] < len(admin["devices"]):
        raise ValueError("Device Limit cannot be lower than the current device count.")
    admins[key]["expiry"] = settings["expiry"]
    admins[key]["max_devices"] = settings["max_devices"]
    save_remote(token, snapshot, admins, actor)
    show_message("Saved", "Admin settings updated.")


def edit_power_admin_settings(token, snapshot, target):
    admins = copy.deepcopy(snapshot["admins"])
    key = find_admin_key(admins, target)
    record = admins[key]
    details = ask_power_details(record)
    if details is None:
        return
    _, settings = details
    count = len(children_of(admins, key))
    if settings["max_admins"] is not None and settings["max_admins"] < count:
        raise ValueError("Maximum Child Admins cannot be lower than the current child count ({}).".format(count))
    admins[key]["expiry"] = settings["expiry"]
    admins[key]["max_admins"] = settings["max_admins"]
    save_remote(token, snapshot, admins, OWNER_USERNAME)
    show_message("Saved", "Power Admin settings updated.")


def delete_normal_admin(token, snapshot, actor, target):
    key = find_admin_key(snapshot["admins"], target)
    if key is None:
        return
    if not ask_confirm("Delete Admin", "Permanently delete '{}' and all its device records?".format(key)):
        return
    admins = copy.deepcopy(snapshot["admins"])
    del admins[key]
    save_remote(token, snapshot, admins, actor)
    show_message("Admin Deleted", "{} and its device records were deleted.".format(key))


def delete_power_admin(token, snapshot, target):
    key = find_admin_key(snapshot["admins"], target)
    if key is None:
        return
    children = children_of(snapshot["admins"], key)
    message = "Delete Power Admin '{}' and {} child Admin(s), including all their devices?".format(key, len(children))
    if not ask_confirm("Delete Power Admin Branch", message):
        return
    admins = copy.deepcopy(snapshot["admins"])
    for child in children:
        del admins[child]
    del admins[key]
    save_remote(token, snapshot, admins, OWNER_USERNAME)
    show_message("Power Admin Deleted", "{} and its complete branch were deleted.".format(key))


def change_admin_parent(token, snapshot, target):
    admins = copy.deepcopy(snapshot["admins"])
    key = find_admin_key(admins, target)
    parent = choose_parent(admins, True)
    if parent is None:
        return
    set_parent(admins, admins[key], parent)
    save_remote(token, snapshot, admins, OWNER_USERNAME)
    show_message("Parent Updated", "{} is now under {}.".format(key, parent))


def change_account_role(token, snapshot, target):
    admins = copy.deepcopy(snapshot["admins"])
    key = find_admin_key(admins, target)
    record = admins[key]
    if role_of(record) == "admin":
        if record.get("devices"):
            raise ValueError("Remove or reassign this Admin's devices before promoting it to Power Admin.")
        details = ask_power_details({"expiry": record["expiry"], "max_admins": None})
        if details is None:
            return
        _, settings = details
        admins[key] = {"account_id": record["account_id"], "parent_id": OWNER_ID, "role": "power_admin", "parent": OWNER_USERNAME,
                       "expiry": settings["expiry"], "max_admins": settings["max_admins"],
                       "max_devices": 0, "devices": []}
        save_remote(token, snapshot, admins, OWNER_USERNAME)
        show_message("Role Updated", "{} is now a Power Admin.".format(key))
    else:
        children = children_of(admins, key)
        if children:
            raise ValueError("Move or delete this Power Admin's child Admins before changing its role.")
        parent = choose_parent(admins, True, exclude=[key])
        if parent is None:
            return
        details = ask_admin_details({"expiry": record["expiry"], "max_devices": 2})
        if details is None:
            return
        _, settings = details
        admins[key] = {"account_id": record["account_id"], "parent_id": OWNER_ID if is_owner_name(parent) else admins[parent]["account_id"], "role": "admin", "parent": parent,
                       "expiry": settings["expiry"], "max_devices": settings["max_devices"],
                       "devices": []}
        save_remote(token, snapshot, admins, OWNER_USERNAME)
        show_message("Role Updated", "{} is now a Normal Admin under {}.".format(key, parent))


def renamed_accounts(admins, old_name, new_name):
    if new_name == old_name:
        return copy.deepcopy(admins)
    others = {k: v for k, v in admins.items() if k != old_name}
    name = validate_username(new_name, others)
    result = {name if k == old_name else k: copy.deepcopy(v) for k, v in admins.items()}
    return normalize_parents(result, OWNER_USERNAME)


def rename_account(token, snapshot, actor, target):
    old = find_admin_key(snapshot["admins"], target)
    if old is None:
        raise ValueError("Account not found.")
    record = snapshot["admins"][old]
    if not is_owner_name(actor):
        actor_key = find_admin_key(snapshot["admins"], actor)
        if (actor_key is None or role_of(snapshot["admins"][actor_key]) != "power_admin"
                or role_of(record) != "admin" or record["parent_id"] != snapshot["admins"][actor_key]["account_id"]):
            raise PermissionError("You may rename only your own child Admins.")
    values = show_form("Rename Account", "Device data and permanent ID stay unchanged.",
                       [form_field("username", "New Username", old)])
    if not values:
        return None
    new = values["username"].strip()
    if new == old:
        return old
    updated = renamed_accounts(snapshot["admins"], old, new)
    if not ask_confirm("Confirm Rename", "Rename '{}' to '{}'?".format(old, new)):
        return None
    save_remote(token, snapshot, updated, actor)
    show_message("Saved", "Account renamed. Use the new username to log in.")
    return new


def rename_owner(token, snapshot):
    """Owner display login rename. Stable root ID and every device remain unchanged."""
    values = show_form("Rename Super Admin", "The current session will close after saving.",
                       [form_field("username", "New Owner Username", OWNER_USERNAME)])
    if not values:
        return False
    new = values["username"].strip()
    if new == OWNER_USERNAME:
        return False
    if not new or not all(c.isalnum() or c in "_-" for c in new) or find_admin_key(snapshot["admins"], new) is not None:
        raise ValueError("Invalid or reserved owner username.")
    if not ask_confirm("Confirm Owner Rename", "Change owner login to '{}' and sign out?".format(new)):
        return False
    latest = load_remote(token)
    if latest["sha"] != snapshot["sha"]:
        raise RuntimeError("GitHub data changed. Refresh and retry.")
    updated_admins = normalize_parents(copy.deepcopy(latest["admins"]), new)
    source = latest["source"]
    _, left, right = read_admins_from_source(source)
    updated = source[:left] + "ADMINS = " + pprint.pformat(updated_admins, width=100, sort_dicts=False) + "\n" + source[right:]
    _, left, right = read_setting(updated, "OWNER_USERNAME")
    updated = updated[:left] + "OWNER_USERNAME = " + repr(new) + "\n" + updated[right:]
    ast.parse(updated)
    for setting in ("MASTER_KEY", "MASTER_EXPIRY", "OWNER_ID", "ADMIN_SCHEMA_VERSION"):
        if read_setting(updated, setting)[0] != read_setting(source, setting)[0]:
            raise RuntimeError("Unexpected change to " + setting)
    api_request(token, "PUT", {"message": "Rename owner display username", "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"), "sha": latest["sha"], "branch": GITHUB_BRANCH})
    show_message("Owner Renamed", "Log in again with the new owner username.")
    return True


def manage_normal_admin(token, actor, target, owner_mode=False):
    while True:
        fresh = load_remote(token)
        key = find_admin_key(fresh["admins"], target)
        if key is None or role_of(fresh["admins"][key]) != "admin":
            show_message("Admin Not Found", "This Normal Admin no longer exists.", True)
            return
        record = fresh["admins"][key]
        if not is_owner_name(actor) and parent_of(record) != actor:
            raise PermissionError("You can only manage Normal Admins under your own Power Admin account.")
        options = [("view", "View Device List"), ("add", "Add Device"),
                   ("edit", "Edit Device"), ("delete", "Delete Device"),
                   ("back", "Back")]
        if owner_mode or not is_owner_name(actor):
            options.insert(4, ("settings", "Edit Admin Expiry / Device Limit"))
            options.insert(5, ("rename", "Rename Admin"))
        if owner_mode:
            options.extend([("parent", "Change Parent / Assignment"),
                            ("role", "Change Role (Admin / Power Admin)"),
                            ("remove", "Delete Admin")])
        else:
            options.append(("remove", "Delete My Admin"))
        choice = show_menu("Manage Admin: " + key,
                           "Parent: {} | Expiry: {} | Devices: {}/{}".format(
                               parent_of(record), record["expiry"], len(record["devices"]), record["max_devices"]),
                           options)
        if choice in (None, "back"):
            return
        try:
            if choice in ("view", "add", "edit", "delete"):
                perform_device_action(token, fresh, actor, key, choice)
            elif choice == "settings":
                edit_normal_admin_settings(token, fresh, actor, key)
            elif choice == "rename":
                renamed = rename_account(token, fresh, actor, key)
                if renamed is not None:
                    target = renamed
            elif choice == "parent" and owner_mode:
                change_admin_parent(token, fresh, key)
            elif choice == "role" and owner_mode:
                change_account_role(token, fresh, key)
            elif choice == "remove":
                delete_normal_admin(token, fresh, actor, key)
                return
        except Exception as exc:
            show_message("Operation Failed", str(exc), True)


def manage_power_admin(token, target):
    while True:
        fresh = load_remote(token)
        key = find_admin_key(fresh["admins"], target)
        if key is None or role_of(fresh["admins"][key]) != "power_admin":
            show_message("Power Admin Not Found", "This Power Admin no longer exists.", True)
            return
        record = fresh["admins"][key]
        children = children_of(fresh["admins"], key)
        choice = show_menu("Power Admin: " + key,
                           "Expiry: {} | Child Admins: {} / {}".format(
                               record["expiry"], len(children),
                               "Unlimited" if record.get("max_admins") is None else record.get("max_admins")),
                           [("view", "View Child Admins"), ("edit", "Edit Power Admin Expiry / Admin Limit"),
                            ("manage_child", "Manage a Child Admin"), ("rename", "Rename Power Admin"), ("role", "Change Role to Normal Admin"),
                            ("delete", "Delete Power Admin + Child Admins"), ("back", "Back")])
        if choice in (None, "back"):
            return
        try:
            if choice == "view":
                if not children:
                    show_message("Child Admins", "No child Admins.")
                else:
                    lines = []
                    for child in children:
                        child_record = fresh["admins"][child]
                        lines.append("{} | Devices {}/{} | Expiry {}".format(
                            child, len(child_record["devices"]), child_record["max_devices"], child_record["expiry"]))
                    show_message("Child Admins — " + key, "\n".join(lines))
            elif choice == "edit":
                edit_power_admin_settings(token, fresh, key)
            elif choice == "rename":
                renamed = rename_account(token, fresh, OWNER_USERNAME, key)
                if renamed is not None:
                    target = renamed
            elif choice == "manage_child":
                if not children:
                    show_message("Child Admins", "No child Admins to manage.")
                    continue
                selected = show_menu("Select Child Admin", "Only this Power Admin's children are listed.",
                                     [(name, "Devices {}/{} | Expiry {}".format(
                                         len(fresh["admins"][name]["devices"]), fresh["admins"][name]["max_devices"],
                                         fresh["admins"][name]["expiry"])) for name in children])
                if selected is not None:
                    manage_normal_admin(token, OWNER_USERNAME, selected, owner_mode=True)
            elif choice == "role":
                change_account_role(token, fresh, key)
                return
            elif choice == "delete":
                delete_power_admin(token, fresh, key)
                return
        except Exception as exc:
            show_message("Operation Failed", str(exc), True)


def owner_dashboard(token):
    while True:
        snapshot = load_remote(token)
        admins = snapshot["admins"]
        power_count = sum(1 for record in admins.values() if role_of(record) == "power_admin")
        normal_count = len(admins) - power_count
        choice = show_menu(APP_TITLE + " — Super Admin",
                           "Owner: {} | Power Admins: {} | Normal Admins: {}".format(
                               OWNER_USERNAME, power_count, normal_count),
                           [("add_power", "Create Power Admin"), ("add_admin", "Create Normal Admin"),
                            ("manage", "View / Manage All Accounts"), ("rename_owner", "Rename Super Admin"), ("refresh", "Refresh GitHub Data"),
                            ("exit", "Exit")])
        if choice in (None, "exit"):
            return
        try:
            if choice == "refresh":
                show_message("Refreshed", "GitHub data refreshed.")
            elif choice == "rename_owner":
                if rename_owner(token, snapshot):
                    return
            elif choice == "add_power":
                add_power_admin(token, snapshot)
            elif choice == "add_admin":
                add_normal_admin(token, snapshot, OWNER_USERNAME)
            elif choice == "manage":
                if not admins:
                    show_message("Accounts", "No Admin accounts found.")
                    continue
                options = []
                for name, record in admins.items():
                    role_label = "POWER ADMIN" if role_of(record) == "power_admin" else "ADMIN"
                    if role_of(record) == "power_admin":
                        detail = "Children {}/{}".format(len(children_of(admins, name)),
                                                          "Unlimited" if record.get("max_admins") is None else record.get("max_admins"))
                    else:
                        detail = "Devices {}/{}".format(len(record["devices"]), record["max_devices"])
                    options.append((name, "[{}] {} | {} | Expiry {}".format(role_label, name, detail, record["expiry"])))
                selected = show_menu("All Admin Accounts", "Select an account to manage.", options)
                if selected is not None:
                    target = admins[selected]
                    if role_of(target) == "power_admin":
                        manage_power_admin(token, selected)
                    else:
                        manage_normal_admin(token, OWNER_USERNAME, selected, owner_mode=True)
        except Exception as exc:
            show_message("Operation Failed", str(exc), True)


def power_admin_dashboard(token, username):
    while True:
        snapshot = load_remote(token)
        key = find_admin_key(snapshot["admins"], username)
        if key is None or role_of(snapshot["admins"][key]) != "power_admin":
            raise ValueError("Power Admin account not found.")
        record = snapshot["admins"][key]
        if not account_is_active(record, snapshot["server_now"]):
            raise ValueError("Power Admin subscription expired. Admin management is disabled.")
        children = children_of(snapshot["admins"], key)
        choice = show_menu(APP_TITLE + " — Power Admin",
                           "Power Admin: {} | Child Admins: {} / {} | Expiry: {}".format(
                               key, len(children), "Unlimited" if record.get("max_admins") is None else record.get("max_admins"), record["expiry"]),
                           [("add", "Create Normal Admin"), ("manage", "Manage My Normal Admins"),
                            ("refresh", "Refresh GitHub Data"), ("exit", "Exit")])
        if choice in (None, "exit"):
            return
        try:
            if choice == "refresh":
                show_message("Refreshed", "GitHub data refreshed.")
            elif choice == "add":
                add_normal_admin(token, snapshot, key)
            elif choice == "manage":
                if not children:
                    show_message("My Admins", "You have not created any Normal Admin yet.")
                    continue
                selected = show_menu("My Normal Admins", "Only your own child Admins are shown.",
                                     [(name, "Devices {}/{} | Expiry {}".format(
                                         len(snapshot["admins"][name]["devices"]),
                                         snapshot["admins"][name]["max_devices"],
                                         snapshot["admins"][name]["expiry"])) for name in children])
                if selected is not None:
                    manage_normal_admin(token, key, selected, owner_mode=False)
        except Exception as exc:
            show_message("Operation Failed", str(exc), True)


def normal_admin_dashboard(token, username):
    while True:
        snapshot = load_remote(token)
        key = find_admin_key(snapshot["admins"], username)
        if key is None or role_of(snapshot["admins"][key]) != "admin":
            raise ValueError("Normal Admin account not found.")
        record = snapshot["admins"][key]
        if not account_is_active(record, snapshot["server_now"]):
            raise ValueError("Admin subscription expired. Device editing is disabled.")
        choice = show_menu(APP_TITLE + " — Admin",
                           "Admin: {} | Devices: {}/{} | Expiry: {}".format(
                               key, len(record["devices"]), record["max_devices"], record["expiry"]),
                           [("view", "View Device List"), ("add", "Add Device"),
                            ("edit", "Edit Device"), ("delete", "Delete Device"),
                            ("refresh", "Refresh GitHub Data"), ("exit", "Exit")])
        if choice in (None, "exit"):
            return
        if choice == "refresh":
            show_message("Refreshed", "GitHub data refreshed.")
            continue
        try:
            perform_device_action(token, snapshot, key, key, choice)
        except Exception as exc:
            show_message("Operation Failed", str(exc), True)


def main():
    global OWNER_USERNAME
    OWNER_USERNAME = None
    print("NexaAura Hierarchical Admin GUI starting...")
    credentials = show_form(
        "NexaAura Admin Login",
        "Sign in with your GitHub token and assigned account username.",
        [form_field("token", "GitHub API Token", password=True, required=True),
         form_field("username", "Username", required=True)])
    if not credentials:
        print("Login cancelled.")
        return
    token = credentials["token"].strip()
    username = credentials["username"].strip()
    try:
        snapshot = load_remote(token)
        if is_owner_name(username):
            owner_dashboard(token)
            return
        key = find_admin_key(snapshot["admins"], username)
        if key is None:
            raise ValueError("Username not found in the Admin hierarchy.")
        record = snapshot["admins"][key]
        if not account_is_active(record, snapshot["server_now"]):
            raise ValueError("Your account expiry has passed. Management access is disabled.")
        role = role_of(record)
        if role == "power_admin":
            if not is_owner_name(parent_of(record)):
                raise ValueError("Invalid Power Admin assignment. Contact NexaBrowser.")
            power_admin_dashboard(token, key)
        elif role == "admin":
            parent = parent_of(record)
            if not is_owner_name(parent):
                parent_key = find_admin_key(snapshot["admins"], parent)
                if parent_key is None or role_of(snapshot["admins"][parent_key]) != "power_admin":
                    raise ValueError("Your assigned Power Admin does not exist. Contact NexaBrowser.")
            normal_admin_dashboard(token, key)
        else:
            raise ValueError("Unknown account role. Contact NexaBrowser.")
    except Exception as exc:
        show_message("Login / Admin Error", str(exc), True)
        print("Admin control error: {}".format(exc))


if __name__ == "__main__":
    main()
