#!/usr/bin/env python3
"""Meldet alle Seiten aus dist/live/sitemap.xml per IndexNow an Bing & Co.

Läuft nach jedem neuen Stand (server/update.sh). Meldet nur, wenn die Domain
schon auf diesen Server zeigt, also die Schlüsseldatei unter der echten Adresse
erreichbar ist. Vorher (Domain noch bei webgo) passiert nichts.

Ausgabe: eine Zeile für die Statusdatei /indexnow-check.txt
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build import SITE, INDEXNOW_KEY  # noqa: E402

now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
key_url = f"{SITE}/{INDEXNOW_KEY}.txt"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ewf-indexnow"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", "replace").strip()


try:
    live_key = get(key_url)
except Exception:
    live_key = ""
if live_key != INDEXNOW_KEY:
    print(f"übersprungen {now} - {key_url} noch nicht erreichbar (Domain zeigt noch nicht auf diesen Server)")
    sys.exit(0)

sitemap = (ROOT / "dist" / "live" / "sitemap.xml").read_text(encoding="utf-8")
urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
host = SITE.split("//", 1)[1]
data = json.dumps({"host": host, "key": INDEXNOW_KEY, "keyLocation": key_url, "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=data,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        print(f"ok {now} - {len(urls)} Adressen gemeldet (HTTP {r.status})")
except urllib.error.HTTPError as e:
    print(f"FEHLER {now} - HTTP {e.code} {e.reason}")
except Exception as e:
    print(f"FEHLER {now} - {e}")
