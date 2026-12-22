"""HTTP JSON con cache su disco e rate limit condiviso tra processi (solo stdlib)."""
import fcntl
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / ".cache" / "mtg"
TTL = 24 * 3600
MIN_INTERVAL = 0.55  # secondi tra due richieste, sommando tutti gli agenti in parallelo


class NetError(Exception):
    def __init__(self, msg, status=None):
        super().__init__(msg)
        self.status = status


def _throttle():
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(CACHE / "throttle.lock", "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        last = float(fh.read() or 0)
        wait = last + MIN_INTERVAL - time.time()
        if 0 < wait <= MIN_INTERVAL:
            time.sleep(wait)
        fh.seek(0)
        fh.truncate()
        fh.write(str(time.time()))


def get_json(url, body=None):
    data = json.dumps(body, sort_keys=True).encode() if body is not None else None
    key = hashlib.sha256(url.encode() + (data or b"")).hexdigest()
    path = CACHE / f"{key}.json"
    if path.exists() and time.time() - path.stat().st_mtime < TTL:
        return json.loads(path.read_text())
    headers = {"User-Agent": "mtg-deck-agents/1.0", "Accept": "application/json"}
    if data:
        headers["Content-Type"] = "application/json"
    for attempt in range(3):
        _throttle()
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                out = json.loads(resp.read())
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            try:
                detail = json.loads(e.read()).get("details", "")
            except (ValueError, AttributeError):
                detail = ""
            raise NetError(f"HTTP {e.code} {url} {detail}".strip(), e.code) from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as e:
            if attempt < 2 and "403" not in str(e):
                time.sleep(attempt + 1)
                continue
            raise NetError(f"Host non raggiungibile o risposta non valida: {url} ({e})") from e
    tmp = path.with_suffix(f".{time.time_ns()}.tmp")
    tmp.write_text(json.dumps(out))
    tmp.replace(path)
    return out


def run(main):
    """Errori di rete e di input -> messaggio esplicito ed exit 2, mai risultati vuoti silenziosi."""
    try:
        sys.exit(main())
    except (NetError, ValueError, OSError) as e:
        print(f"ERRORE: {e}", file=sys.stderr)
        sys.exit(2)
