import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import nexa
from java import jclass, dynamic_proxy

# NEXA AURA Remote Lock API v1. Preserve get_lock_result() for APK compatibility.
LOCK_API_VERSION = 1

# === BEGIN MANAGED DATA ===
OWNER_USERNAME = 'NexaBrowser'
POWER_ADMIN_ROLE = "power_admin"
ADMIN_ROLE = "admin"

# Master Trial: checked before any Android ID lookup.
# Keep MASTER_KEY and MASTER_EXPIRY as the global trial settings.
MASTER_KEY = "PREYONKORNEXATRIAL"
MASTER_EXPIRY = "2026-12-20 11:59 PM"

# Demo hierarchy: 5 Power Admins, 10 child Admins, 5 direct Admins, 30 demo devices.
# Add more records to ADMINS as needed. max_admins=None means unlimited child Admins.
ADMINS = {'Sakil': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': []},
 'sakil_admin01': {'role': 'admin',
                   'parent': 'Sakil',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000001',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Sakil Demo Device 1'},
                               {'device_id': 'DEMO000000000002',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Sakil Demo Device 2'}]},
 'sakil_admin02': {'role': 'admin',
                   'parent': 'Sakil',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000003',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Sakil Demo Device 1'},
                               {'device_id': 'DEMO000000000004',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Sakil Demo Device 2'}]},
 'Rafi': {'role': 'power_admin',
          'parent': 'NexaBrowser',
          'expiry': '2026-12-27 15:30',
          'max_admins': None,
          'max_devices': 0,
          'devices': []},
 'rafi_admin01': {'role': 'admin',
                  'parent': 'Rafi',
                  'expiry': '2026-12-27 15:30',
                  'max_devices': 2,
                  'devices': [{'device_id': 'DEMO000000000005',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 1'},
                              {'device_id': 'DEMO000000000006',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 2'}]},
 'rafi_admin02': {'role': 'admin',
                  'parent': 'Rafi',
                  'expiry': '2026-12-27 15:30',
                  'max_devices': 2,
                  'devices': [{'device_id': 'DEMO000000000007',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 1'},
                              {'device_id': 'DEMO000000000008',
                               'date': '2027-01-15',
                               'time': '14:00',
                               'name': 'Rafi Demo Device 2'}]},
 'Nabil': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': []},
 'nabil_admin01': {'role': 'admin',
                   'parent': 'Nabil',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000009',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 1'},
                               {'device_id': 'DEMO000000000010',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 2'}]},
 'nabil_admin02': {'role': 'admin',
                   'parent': 'Nabil',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000011',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 1'},
                               {'device_id': 'DEMO000000000012',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Nabil Demo Device 2'}]},
 'Fahim': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': []},
 'fahim_admin01': {'role': 'admin',
                   'parent': 'Fahim',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000013',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 1'},
                               {'device_id': 'DEMO000000000014',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 2'}]},
 'fahim_admin02': {'role': 'admin',
                   'parent': 'Fahim',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000015',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 1'},
                               {'device_id': 'DEMO000000000016',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Fahim Demo Device 2'}]},
 'Imran': {'role': 'power_admin',
           'parent': 'NexaBrowser',
           'expiry': '2026-12-27 15:30',
           'max_admins': None,
           'max_devices': 0,
           'devices': []},
 'imran_admin01': {'role': 'admin',
                   'parent': 'Imran',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000017',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 1'},
                               {'device_id': 'DEMO000000000018',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 2'}]},
 'imran_admin02': {'role': 'admin',
                   'parent': 'Imran',
                   'expiry': '2026-12-27 15:30',
                   'max_devices': 2,
                   'devices': [{'device_id': 'DEMO000000000019',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 1'},
                               {'device_id': 'DEMO000000000020',
                                'date': '2027-01-15',
                                'time': '14:00',
                                'name': 'Imran Demo Device 2'}]},
 'sowrov01': {'role': 'admin',
              'parent': 'NexaBrowser',
              'expiry': '2026-12-27 15:30',
              'max_devices': 2,
              'devices': [{'device_id': '410728cb4351e78c',
                           'date': '2027-01-20',
                           'time': '14:00',
                           'name': 'sbsbsh'},
                          {'device_id': 'grheh',
                           'date': '2027-01-15',
                           'time': '14:00',
                           'name': 'Devicedhhs'}]},
 'direct_admin02': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000023',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 2 Demo Device 1'},
                                {'device_id': 'DEMO000000000024',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 2 Demo Device 2'}]},
 'direct_admin03': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000025',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 3 Demo Device 1'},
                                {'device_id': 'DEMO000000000026',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 3 Demo Device 2'}]},
 'direct_admin04': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000027',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 4 Demo Device 1'},
                                {'device_id': 'DEMO000000000028',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 4 Demo Device 2'}]},
 'direct_admin05': {'role': 'admin',
                    'parent': 'NexaBrowser',
                    'expiry': '2026-12-27 15:30',
                    'max_devices': 2,
                    'devices': [{'device_id': 'DEMO000000000029',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 5 Demo Device 1'},
                                {'device_id': 'DEMO000000000030',
                                 'date': '2027-01-15',
                                 'time': '14:00',
                                 'name': 'Direct Admin 5 Demo Device 2'}]},
 'shuvo': {'role': 'admin',
           'parent': 'Sakil',
           'expiry': '2027-01-16 23:59',
           'max_devices': 10,
           'devices': []}}
# === END MANAGED DATA ===

CHANNEL_URL = "https://t.me/auranumberbot"
CONTACT_INFO = (
    "AURA FAMILY\n"
    "Telegram: @NexaSupport134\n"
    "Telegram: @FACEBOOK983\n"
    "Channel: https://t.me/auranumberbot\n"
    "Group: https://t.me/FBID1M"
)
BD_TZ = timezone(timedelta(hours=6))


def get_android_context():
    context = None
    try:
        context = jclass("com.chaquo.python.Python").getPlatform().getApplication()
    except Exception:
        pass
    if context is None:
        context = jclass("android.app.ActivityThread").currentApplication()
    if context is None:
        raise RuntimeError("Unable to access Android context.")
    return context


def get_main_activity():
    try:
        app = get_android_context()
        bridge = app.getClassLoader().loadClass("com.nexabrowse01.app.BrowserBridge")
        field = bridge.getDeclaredField("activityRef")
        field.setAccessible(True)
        ref = field.get(None)
        return ref.get() if ref is not None else None
    except Exception:
        return None


def show_native_alert(title, message):
    activity = get_main_activity()
    if activity is None:
        nexa.gui.alert(title, message)
        return
    Builder = jclass("android.app.AlertDialog$Builder")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()
    errors = []

    class ShowAlert(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                if not activity.isFinishing():
                    (Builder(activity).setTitle(str(title)).setMessage(str(message))
                     .setCancelable(True).setPositiveButton("OK", None).show())
            except Exception as exc:
                errors.append(str(exc))
            finally:
                done.set()

    activity.runOnUiThread(ShowAlert())
    done.wait(3.0)
    if errors:
        print("Native alert error: {}".format(errors[0]))
        nexa.gui.alert(title, message)


def show_native_toast(message):
    activity = get_main_activity()
    if activity is None:
        return
    Toast = jclass("android.widget.Toast")
    Runnable = jclass("java.lang.Runnable")
    done = threading.Event()

    class ShowToast(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                Toast.makeText(activity, str(message), Toast.LENGTH_SHORT).show()
            except Exception:
                pass
            finally:
                done.set()

    activity.runOnUiThread(ShowToast())
    done.wait(2.0)


def get_android_id():
    context = get_android_context()
    Secure = jclass("android.provider.Settings$Secure")
    value = Secure.getString(context.getContentResolver(), Secure.ANDROID_ID)
    return str(value).strip() if value is not None else ""


def copy_android_id(android_id):
    value = str(android_id).strip()
    if not value:
        print("Android ID copy failed: Android ID is empty.")
        return False
    try:
        context = get_main_activity() or get_android_context()
        Context = jclass("android.content.Context")
        ClipData = jclass("android.content.ClipData")
        Toast = jclass("android.widget.Toast")
        Runnable = jclass("java.lang.Runnable")
        Looper = jclass("android.os.Looper")
        Handler = jclass("android.os.Handler")
        done = threading.Event()
        result = {"ok": False}

        class CopyText(dynamic_proxy(Runnable)):
            def __init__(self):
                super().__init__()
            def run(self):
                try:
                    manager = context.getSystemService(Context.CLIPBOARD_SERVICE)
                    if manager is None:
                        raise RuntimeError("Clipboard service unavailable.")
                    manager.setPrimaryClip(ClipData.newPlainText("Android ID", value))
                    result["ok"] = True
                    Toast.makeText(context, "Android ID copied", Toast.LENGTH_SHORT).show()
                    print("Android ID copied")
                except Exception as exc:
                    print("Android ID copy failed: {}".format(exc))
                finally:
                    done.set()

        task = CopyText()
        main = Looper.getMainLooper()
        current = Looper.myLooper()
        if current is not None and main.equals(current):
            task.run()
        elif not Handler(main).post(task):
            raise RuntimeError("Could not schedule clipboard operation.")
        if not done.wait(5.0):
            print("Android ID copy timed out.")
            return False
        return result["ok"]
    except Exception as exc:
        print("Android ID copy failed: {}".format(exc))
        return False


def open_external_url(url):
    try:
        Intent = jclass("android.content.Intent")
        Uri = jclass("android.net.Uri")
        intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        get_android_context().startActivity(intent)
    except Exception as exc:
        print("Could not open external link: {}".format(exc))


def get_online_bd_datetime():
    for url in (
        "https://www.google.com/generate_204",
        "https://www.cloudflare.com",
        "https://1.1.1.1",
        "https://www.microsoft.com",
    ):
        try:
            request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=10) as response:
                header = response.headers.get("Date")
        except urllib.error.HTTPError as error:
            header = error.headers.get("Date") if error.headers else None
        except Exception:
            continue
        if header:
            try:
                value = parsedate_to_datetime(header)
                if value.tzinfo is None:
                    value = value.replace(tzinfo=timezone.utc)
                return value.astimezone(BD_TZ)
            except Exception:
                continue
    return None


def parse_expiry_datetime(value):
    cleaned = " ".join(str(value).strip().upper().split())
    patterns = (
        "%Y-%m-%d %I:%M:%S %p", "%Y-%m-%d %I:%M %p",
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
    )
    for pattern in patterns:
        try:
            result = datetime.strptime(cleaned, pattern)
            if pattern == "%Y-%m-%d":
                result = result.replace(hour=23, minute=59, second=59)
            return result.replace(tzinfo=BD_TZ)
        except ValueError:
            continue
    raise ValueError("Invalid date/time format: {}".format(value))


def get_device_expiry(device):
    date_text = str(device.get("date", "")).strip()
    time_text = str(device.get("time", "")).strip()
    if not date_text:
        raise ValueError("Device date is missing.")
    return parse_expiry_datetime((date_text + " " + time_text).strip())


def is_valid_admin_parent(admin_name, admin):
    """Only the owner or a Power Admin may be the parent of a normal Admin."""
    parent = str(admin.get("parent", OWNER_USERNAME)).strip()
    if parent.lower() == OWNER_USERNAME.lower():
        return True
    parent_record = ADMINS.get(parent)
    if not isinstance(parent_record, dict):
        return False
    return str(parent_record.get("role", "")).strip().lower() == POWER_ADMIN_ROLE


def find_device_records(android_id):
    """Find device assignments belonging to normal Admins only.

    Legacy records without a role are treated as normal Admin records so an
    older flat ADMINS list remains compatible during migration.
    """
    target = str(android_id).strip().lower()
    matches = []
    for admin_name, admin in ADMINS.items():
        if not isinstance(admin, dict):
            continue
        role = str(admin.get("role", ADMIN_ROLE)).strip().lower()
        if role not in (ADMIN_ROLE, "normal_admin"):
            continue
        devices = admin.get("devices", [])
        if not isinstance(devices, list):
            continue
        for device in devices:
            if not isinstance(device, dict):
                continue
            saved_id = str(device.get("device_id", "")).strip().lower()
            if saved_id and saved_id == target:
                matches.append((admin_name, admin, device))
    return matches



def validate_admin_hierarchy():
    """Raise ValueError for malformed roles, parents, limits, or device IDs."""
    seen_device_ids = set()
    for username, record in ADMINS.items():
        if not isinstance(username, str) or not username.strip() or not isinstance(record, dict):
            raise ValueError("Invalid Admin record.")
        role = str(record.get("role", ADMIN_ROLE)).strip().lower()
        parent = str(record.get("parent", OWNER_USERNAME)).strip()
        if role == POWER_ADMIN_ROLE:
            if parent.lower() != OWNER_USERNAME.lower():
                raise ValueError("Power Admin must belong directly to the owner: {}".format(username))
            if not isinstance(record.get("devices", []), list):
                raise ValueError("Invalid Power Admin device list: {}".format(username))
            limit = record.get("max_admins")
            if limit is not None and (type(limit) is not int or limit < 0):
                raise ValueError("Invalid Power Admin limit: {}".format(username))
        elif role in (ADMIN_ROLE, "normal_admin"):
            if parent.lower() != OWNER_USERNAME.lower():
                parent_record = ADMINS.get(parent)
                if not isinstance(parent_record, dict) or str(parent_record.get("role", "")).lower() != POWER_ADMIN_ROLE:
                    raise ValueError("Normal Admin has an invalid Power Admin parent: {}".format(username))
            limit = record.get("max_devices")
            devices = record.get("devices", [])
            if type(limit) is not int or limit < 0 or not isinstance(devices, list) or len(devices) > limit:
                raise ValueError("Invalid device limit/list: {}".format(username))
            for device in devices:
                if not isinstance(device, dict):
                    raise ValueError("Invalid device entry: {}".format(username))
                device_id = str(device.get("device_id", "")).strip().lower()
                if not device_id:
                    raise ValueError("Empty device ID: {}".format(username))
                if device_id in seen_device_ids:
                    raise ValueError("Duplicate device ID: {}".format(device_id))
                seen_device_ids.add(device_id)
        else:
            raise ValueError("Unknown Admin role for {}: {}".format(username, role))
    return True


def _result(ok, reason, server_now, expiry=None, access_type=None, message=""):
    data = {
        "api_version": LOCK_API_VERSION,
        "ok": bool(ok),
        "reason_code": reason,
        "server_now_epoch_ms": int(server_now.timestamp() * 1000) if server_now else 0,
        "message": str(message or ""),
    }
    if expiry is not None:
        data["expiry_epoch_ms"] = int(expiry.timestamp() * 1000)
        data["expiry_text"] = expiry.strftime("%Y-%m-%d %I:%M %p (BD)")
    if access_type:
        data["access_type"] = access_type
    return data


def _show_result(data, show_messages, android_id=""):
    if not show_messages:
        return
    code = data["reason_code"]
    message = data.get("message", "").replace("{android_id}", android_id)
    if data["ok"]:
        title = "Trial On" if data.get("access_type") == "trial" else "Subscription On"
        print(message)
        show_native_alert(title, message)
    elif code in ("access_denied", "expired") and android_id:
        copy_android_id(android_id)
        print(message)
        show_native_alert("Access Denied" if code == "access_denied" else "Subscription Expired", message)
        time.sleep(0.3)
        open_external_url(CHANNEL_URL)
    else:
        title = "Connection Error" if code == "network_error" else "Configuration Error" if code == "configuration_error" else "Device Error"
        print(message)
        show_native_alert(title, message)


def get_lock_result(show_messages=False):
    """Stable API v1 used by the APK; returns exact access type and expiry."""
    server_now = get_online_bd_datetime()
    if server_now is None:
        data = _result(False, "network_error", None,
                       message="Internet connection required to verify online date and time.")
        _show_result(data, show_messages)
        return data

    # Trial is checked before Android ID. It applies to every device.
    if str(MASTER_KEY).strip() and str(MASTER_EXPIRY).strip():
        try:
            trial_expiry = parse_expiry_datetime(MASTER_EXPIRY)
        except Exception as exc:
            data = _result(False, "configuration_error", server_now,
                           message="Master expiry configuration error: {}".format(exc))
            _show_result(data, show_messages)
            return data
        if server_now <= trial_expiry:
            android_id = ""
            if show_messages:
                try:
                    android_id = get_android_id()
                except Exception:
                    pass
            formatted = trial_expiry.strftime("%Y-%m-%d %I:%M %p (BD)")
            message = "Trial On\nDate, time: {}".format(formatted)
            if android_id:
                message = "Trial On\nAndroid Id: {}\nDate, time: {}".format(android_id, formatted)
            data = _result(True, "ok", server_now, trial_expiry, "trial", message)
            _show_result(data, show_messages, android_id)
            return data

    try:
        android_id = get_android_id()
    except Exception as exc:
        data = _result(False, "device_error", server_now,
                       message="Unable to read Android ID: {}".format(exc))
        _show_result(data, show_messages)
        return data
    if not android_id:
        data = _result(False, "device_error", server_now, message="Unable to read Android ID.")
        _show_result(data, show_messages)
        return data

    matches = find_device_records(android_id)
    if not matches:
        data = _result(False, "access_denied", server_now,
                       message="Android id: {}\n{}".format(android_id, CONTACT_INFO))
        _show_result(data, show_messages, android_id)
        return data

    active = []
    errors = []
    for admin_name, admin, device in matches:
        try:
            if not is_valid_admin_parent(admin_name, admin):
                raise ValueError("Admin parent/role configuration is invalid.")
            admin_expiry = parse_expiry_datetime(admin.get("expiry", ""))
            device_expiry = get_device_expiry(device)
            # A Power Admin expiry controls its management authority. A child
            # Admin's own expiry and device expiry control device access.
            if server_now <= admin_expiry and server_now <= device_expiry:
                active.append(min(admin_expiry, device_expiry))
        except Exception as exc:
            errors.append("{}: {}".format(admin_name, exc))

    if active:
        effective = max(active)
        formatted = effective.strftime("%Y-%m-%d %I:%M %p (BD)")
        message = "Subscription On\nAndroid Id: {}\nDate, time: {}".format(android_id, formatted)
        data = _result(True, "ok", server_now, effective, "subscription", message)
        _show_result(data, show_messages, android_id)
        return data

    if errors and len(errors) == len(matches):
        data = _result(False, "configuration_error", server_now,
                       message="Subscription configuration error.\n" + "\n".join(errors))
        _show_result(data, show_messages)
        return data

    data = _result(False, "expired", server_now,
                   message="Date is over.\nAndroid id: {}\n{}".format(android_id, CONTACT_INFO))
    _show_result(data, show_messages, android_id)
    return data


def verify_subscription():
    """Manual Aura entry point retaining boolean pass/fail semantics."""
    return bool(get_lock_result(show_messages=True).get("ok"))


if __name__ == "__main__":
    if verify_subscription():
        pass
