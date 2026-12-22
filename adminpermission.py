"""Nexa Aura admin manager for AndroidDevicePermission.py (native Android GUI)."""
import threading
from java import jclass, dynamic_proxy
import ast
import base64
import copy
import json
import pprint
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

URL = 'https://api.github.com/repos/sowrovray37771-glitch/NexaAPK/contents/AndroidDevicePermission.py'
BRANCH = 'main'
BD = timezone(timedelta(hours=6))
BEGIN = '# === BEGIN MANAGED DATA ==='
END = '# === END MANAGED DATA ==='


def expiry(value):
    value = ' '.join(str(value).strip().upper().split())
    for fmt in ('%Y-%m-%d %I:%M:%S %p', '%Y-%m-%d %I:%M %p', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try:
            dt = datetime.strptime(value, fmt)
            if fmt == '%Y-%m-%d':
                dt = dt.replace(hour=23, minute=59, second=59)
            return dt.replace(tzinfo=BD)
        except ValueError:
            continue
    raise ValueError('Invalid date/time. Use YYYY-MM-DD and HH:MM.')


def api(token, method='GET', payload=None):
    headers = {'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'Nexa-Aura-Admin', 'Cache-Control': 'no-cache'}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(URL + ('?ref=' + BRANCH if method == 'GET' else ''), data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            result = json.load(response)
            date = response.headers.get('Date')
    except urllib.error.HTTPError as exc:
        messages = {401:'Invalid or expired GitHub token.', 403:'GitHub permission denied or rate limit reached.', 404:'Repository/file not found or token has no access.', 409:'File changed. Refresh and try again.', 422:'GitHub rejected the update. Check branch and permissions.'}
        raise RuntimeError(messages.get(exc.code, 'GitHub HTTP error: ' + str(exc.code))) from None
    except urllib.error.URLError:
        raise RuntimeError('Connection error. Check internet and refresh before retrying.') from None
    if method == 'GET':
        if not date:
            raise RuntimeError('Online time unavailable.')
        now = parsedate_to_datetime(date)
        if now.tzinfo is None:
            raise RuntimeError('Invalid online time.')
        return result, now.astimezone(BD)
    return result


def read_admins(source):
    if source.count(BEGIN) != 1 or source.count(END) != 1:
        raise ValueError('Managed data markers missing or duplicated.')
    start = source.index(BEGIN) + len(BEGIN)
    stop = source.index(END)
    if stop <= start:
        raise ValueError('Invalid managed data markers.')
    block = source[start:stop]
    tree = ast.parse(block)
    nodes = [n for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'ADMINS']
    if len(nodes) != 1:
        raise ValueError('Expected one literal ADMINS assignment.')
    node = nodes[0]
    admins = ast.literal_eval(node.value)
    if not isinstance(admins, dict):
        raise ValueError('Invalid ADMINS structure.')
    lines = block.splitlines(keepends=True)
    left = start + sum(map(len, lines[:node.lineno-1]))
    right = start + sum(map(len, lines[:node.end_lineno]))
    return admins, left, right


def load(token):
    data, now = api(token)
    if data.get('encoding') != 'base64':
        raise ValueError('Unsupported GitHub file encoding.')
    source = base64.b64decode(data['content']).decode('utf-8')
    admins, _, _ = read_admins(source)
    return source, data['sha'], admins, now


def own_admin(admins, username, now):
    if username not in admins:
        raise ValueError('Username not found.')
    admin = admins[username]
    if now > expiry(admin['expiry']):
        raise ValueError('Admin subscription expired. Contact owner.')
    if type(admin['max_devices']) is not int or admin['max_devices'] < 0 or not isinstance(admin['devices'], list):
        raise ValueError('Invalid admin configuration.')
    return admin


def save(token, username, original, devices):
    source, sha, admins, now = load(token)
    admin = own_admin(admins, username, now)
    if sha != original[1]:
        raise RuntimeError('File changed since menu loaded. Refresh and repeat the operation.')
    if len(devices) > admin['max_devices'] and len(devices) > len(admin['devices']):
        raise ValueError('Device limit reached.')
    ids = [d['device_id'].strip().lower() for d in devices]
    if not all(ids) or len(ids) != len(set(ids)):
        raise ValueError('Empty or duplicate Android ID within this admin.')
    admin['devices'] = devices
    _, left, right = read_admins(source)
    updated = source[:left] + 'ADMINS = ' + pprint.pformat(admins, width=100, sort_dicts=False) + '\n' + source[right:]
    ast.parse(updated)
    api(token, 'PUT', {'message':'Update admin device records', 'content':base64.b64encode(updated.encode('utf-8')).decode('ascii'), 'sha':sha, 'branch':BRANCH})
    print('Saved to GitHub successfully.')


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
        bridge_cls = app.getClassLoader().loadClass(
            "com.nexabrowse01.app.BrowserBridge"
        )

        try:
            field = bridge_cls.getDeclaredField("activityRef")
            field.setAccessible(True)
            ref = field.get(None)
            if ref is not None:
                activity = ref.get()
                if activity is not None:
                    return activity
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
                value = field.get(None)
                if value is None:
                    continue
                if isinstance(value, WeakReference):
                    value = value.get()
                if value is not None and isinstance(value, Activity):
                    return value
            except Exception:
                continue
    except Exception:
        pass

    return None



# Native GUI: all views and callbacks run on Android's UI thread.
# GitHub requests run on the Aura worker, never inside a click callback.
def dialog(title, subtitle='', fields=(), actions=(), message='', picker=None):
    activity = get_main_activity()
    if activity is None:
        raise RuntimeError('MainActivity unavailable. Open NexaBrowser and run Aura in foreground.')
    Looper = jclass('android.os.Looper')
    if Looper.myLooper() == Looper.getMainLooper():
        raise RuntimeError('Run this script on the Aura worker, not the UI thread.')
    Runnable = jclass('java.lang.Runnable')
    Listener = jclass('android.view.View$OnClickListener')
    Dismiss = jclass('android.content.DialogInterface$OnDismissListener')
    done = threading.Event()
    result = {'action': None, 'values': {}, 'error': None}
    refs = []

    class Build(dynamic_proxy(Runnable)):
        def __init__(self):
            super().__init__()
        def run(self):
            try:
                if activity.isFinishing():
                    raise RuntimeError('Activity is closing.')
                LL = jclass('android.widget.LinearLayout')
                LP = jclass('android.widget.LinearLayout$LayoutParams')
                TV = jclass('android.widget.TextView')
                Edit = jclass('android.widget.EditText')
                Button = jclass('android.widget.Button')
                Scroll = jclass('android.widget.ScrollView')
                Color = jclass('android.graphics.Color')
                GD = jclass('android.graphics.drawable.GradientDrawable')
                CD = jclass('android.graphics.drawable.ColorDrawable')
                Builder = jclass('android.app.AlertDialog$Builder')
                Typeface = jclass('android.graphics.Typeface')
                density = activity.getResources().getDisplayMetrics().density
                def dp(n): return int(round(n * density))
                def color(s): return Color.parseColor(s)
                def bg(s, stroke=None):
                    d = GD(); d.setColor(color(s)); d.setCornerRadius(float(dp(10)))
                    if stroke: d.setStroke(dp(1), color(stroke))
                    return d
                def add(parent, view, margin=8):
                    lp = LP(LP.MATCH_PARENT, LP.WRAP_CONTENT)
                    lp.setMargins(0, 0, 0, dp(margin)); parent.addView(view, lp)
                def text(parent, value, size=14, shade='#F8FAFC', bold=False):
                    v = TV(activity); v.setText(str(value)); v.setTextColor(color(shade)); v.setTextSize(float(size))
                    if bold: v.setTypeface(Typeface.DEFAULT_BOLD)
                    add(parent, v); return v
                root = LL(activity); root.setOrientation(LL.VERTICAL)
                root.setPadding(dp(16), dp(16), dp(16), dp(10)); root.setBackground(bg('#0F172A','#334155'))
                text(root, title, 20, bold=True)
                scroll = Scroll(activity); body = LL(activity); body.setOrientation(LL.VERTICAL)
                scroll.addView(body); root.addView(scroll, LP(LP.MATCH_PARENT, 0, 1.0))
                if subtitle: text(body, subtitle, 13, '#94A3B8')
                if message: text(body, message)
                widgets = {}
                picker_view = None
                if picker:
                    kind, initial = picker
                    if kind == 'date':
                        picker_view = jclass('android.widget.DatePicker')(activity)
                        dt = datetime.strptime(initial, '%Y-%m-%d')
                        picker_view.init(dt.year, dt.month-1, dt.day, None)
                    else:
                        picker_view = jclass('android.widget.TimePicker')(activity)
                        dt = expiry('2027-01-01 '+initial)
                        picker_view.setIs24HourView(True); picker_view.setHour(dt.hour); picker_view.setMinute(dt.minute)
                    add(body, picker_view)
                for key, label, value, secret in fields:
                    text(body, label, 13, '#94A3B8')
                    e = Edit(activity); e.setSingleLine(True); e.setTextColor(color('#F8FAFC'))
                    e.setTextSize(15.0); e.setBackground(bg('#1E293B','#475569')); e.setPadding(dp(10),dp(10),dp(10),dp(10))
                    e.setInputType(129 if secret else 1)
                    if secret:
                        e.setTransformationMethod(jclass('android.text.method.PasswordTransformationMethod').getInstance())
                    e.setText(str(value)); add(body,e); widgets[key]=e
                d = Builder(activity).setView(root).setCancelable(True).create()
                class OnDismiss(dynamic_proxy(Dismiss)):
                    def __init__(self): super().__init__()
                    def onDismiss(self, ignored): done.set()
                listener = OnDismiss(); refs.append(listener); d.setOnDismissListener(listener)
                class Click(dynamic_proxy(Listener)):
                    def __init__(self, action): super().__init__(); self.action=action
                    def onClick(self, ignored):
                        try:
                            result['values'] = {k:str(v.getText()).strip() for k,v in widgets.items()}
                            if picker_view is not None:
                                if picker[0]=='date':
                                    result['values']['picked'] = '%04d-%02d-%02d' % (picker_view.getYear(),picker_view.getMonth()+1,picker_view.getDayOfMonth())
                                else:
                                    result['values']['picked'] = '%02d:%02d' % (picker_view.getHour(),picker_view.getMinute())
                            result['action']=self.action
                        except Exception as exc: result['error']=str(exc)
                        finally:
                            d.dismiss(); done.set()
                for action, label, shade in actions:
                    b=Button(activity); b.setText(label); b.setAllCaps(False); b.setTextColor(color('#FFFFFF')); b.setBackground(bg(shade)); b.setTextSize(14.0)
                    l=Click(action); refs.append(l); b.setOnClickListener(l); add(body,b)
                close=Button(activity); close.setText('Cancel / Close'); close.setAllCaps(False); close.setTextColor(color('#F8FAFC')); close.setBackground(bg('#334155'))
                l=Click(None); refs.append(l); close.setOnClickListener(l); add(root,close,0)
                d.show(); win=d.getWindow()
                if win is not None:
                    win.setBackgroundDrawable(CD(Color.TRANSPARENT))
                    win.setSoftInputMode(16)  # ADJUST_RESIZE
                    metrics=activity.getResources().getDisplayMetrics()
                    win.setLayout(int(metrics.widthPixels*0.94), int(metrics.heightPixels*0.78))
            except Exception as exc:
                result['error']=str(exc); done.set()
    task=Build(); refs.append(task); activity.runOnUiThread(task)
    while not done.wait(0.2):
        if activity.isFinishing(): raise RuntimeError('Activity closed.')
    if result['error']: raise RuntimeError(result['error'])
    return result['action'], result['values']


def notice(title, message):
    print(title + ': ' + str(message))
    dialog(title, message=str(message), actions=[('ok','OK','#2563EB')])


def device_form(old=None):
    d=dict(old or {})
    d.setdefault('name',''); d.setdefault('device_id',''); d.setdefault('date',''); d.setdefault('time','')
    while True:
        action, values=dialog('Edit Device' if old else 'Add Device', 'Expiry uses Bangladesh time (UTC+6).',
            fields=[('name','Device Name',d['name'],False),('device_id','Android ID',d['device_id'],False),('date','Expiry Date (YYYY-MM-DD)',d['date'],False),('time','Expiry Time (HH:MM or AM/PM)',d['time'],False)],
            actions=[('date','Choose Date','#334155'),('time','Choose Time','#334155'),('save','Save Device','#10B981')])
        if action is None: return None
        d.update(values)
        if action in ('date','time'):
            initial=d[action]
            try:
                if action=='date': datetime.strptime(initial,'%Y-%m-%d')
                else: expiry('2027-01-01 '+initial); assert initial
            except Exception:
                initial=datetime.now(BD).strftime('%Y-%m-%d' if action=='date' else '%H:%M')
            selected, val=dialog('Choose '+action.title(), picker=(action,initial), actions=[('ok','Apply','#2563EB')])
            if selected=='ok': d[action]=val['picked']
            continue
        try:
            if not all(d[k] for k in ('device_id','date','time')): raise ValueError('Android ID, date and time are required.')
            datetime.strptime(d['date'],'%Y-%m-%d')
            dt=expiry(d['date']+' '+d['time'])
            d['device_id']=d['device_id'].lower(); d['date']=dt.strftime('%Y-%m-%d'); d['time']=dt.strftime('%H:%M:%S' if dt.second else '%H:%M')
            return d
        except ValueError as exc: notice('Invalid Input',str(exc))


def device_label(d, admin, now):
    try:
        end=min(expiry(admin['expiry']),expiry(d['date']+' '+d.get('time','')))
        status='Active' if now<=end else 'Expired'
        effective=end.strftime('%Y-%m-%d %I:%M %p')
    except Exception: status='Invalid record'; effective='-'
    return '{} | {}\n{} {} | {}\nEffective: {} (BD)'.format(d.get('name','') or 'Unnamed',d.get('device_id',''),d.get('date',''),d.get('time',''),status,effective)


def main():
    print('NEXA AURA - ADMIN GUI')
    while True:
        action, values=dialog('NexaAura Admin Login','Use only your authorized repository token.',fields=[('token','GitHub API Token','',True),('username','Admin Username','',False)],actions=[('login','LOGIN','#10B981')])
        if action!='login': return
        token=values['token']; username=values['username']
        if not token or not username:
            notice('Login Error','Token and username required.'); continue
        try:
            print('Connecting to GitHub...'); snapshot=load(token); own_admin(snapshot[2],username,snapshot[3])
        except Exception as exc:
            notice('Login Failed',str(exc)); continue
        while True:
            try:
                admin=own_admin(snapshot[2],username,snapshot[3]); devices=copy.deepcopy(admin['devices'])
                subtitle='Admin: {}\nExpiry: {} (BD)\nDevices: {} / {} | Available: {}'.format(username,admin['expiry'],len(devices),admin['max_devices'],max(0,admin['max_devices']-len(devices)))
                action,_=dialog('NexaAura Admin Panel',subtitle,actions=[('view','View Devices','#2563EB'),('add','Add Device','#10B981'),('edit','Edit Device','#334155'),('delete','Delete Device','#991B1B'),('refresh','Refresh Data','#334155'),('logout','Logout','#334155')])
                if action is None: return
                if action=='logout': break
                if action=='refresh':
                    print('Refreshing GitHub data...'); snapshot=load(token); continue
                if action=='view':
                    notice('Device List','\n\n'.join(device_label(d,admin,snapshot[3]) for d in devices) or 'No devices.'); continue
                if action=='add':
                    if len(devices)>=admin['max_devices']: raise ValueError('Device limit reached.')
                    d=device_form()
                    if d is None: continue
                    devices.append(d)
                elif action in ('edit','delete'):
                    if not devices: raise ValueError('No devices to select.')
                    selected,_=dialog('Select Device',actions=[(str(i),device_label(d,admin,snapshot[3]),'#334155') for i,d in enumerate(devices)])
                    if selected is None: continue
                    i=int(selected)
                    if action=='edit':
                        d=device_form(devices[i])
                        if d is None: continue
                        devices[i]=d
                    else:
                        confirmed,_=dialog('Delete Device?',message=device_label(devices[i],admin,snapshot[3]),actions=[('yes','Confirm Delete','#991B1B')])
                        if confirmed!='yes': continue
                        del devices[i]
                else: continue
                confirmed,_=dialog('Save Changes?',message='Update your device records on GitHub?',actions=[('yes','Save to GitHub','#10B981')])
                if confirmed!='yes': continue
                print('Saving to GitHub...'); save(token,username,snapshot,devices)
                snapshot=load(token); notice('Success','Device records updated on GitHub.')
            except Exception as exc:
                notice('Operation Failed',str(exc))
                try: snapshot=load(token); own_admin(snapshot[2],username,snapshot[3])
                except Exception as refresh_error:
                    notice('Refresh Failed',str(refresh_error)); break


if __name__ == '__main__':
    main()
