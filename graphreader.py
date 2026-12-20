import os
import tempfile
import urllib.request
import nexa

raw_url = "https://raw.githubusercontent.com/sowrovray37771-glitch/NexaAPK/main/Hotmailreader.zip"
zip_path = os.path.join(tempfile.gettempdir(), "Hotmailreader.zip")

print("Downloading ZIP from GitHub...")
urllib.request.urlretrieve(raw_url, zip_path)
print("Saved to:", zip_path, "| Size:", os.path.getsize(zip_path), "bytes")

print("Installing extension...")
result = nexa.extensions.upload_zip(zip_path)
print("Installed:", result)
