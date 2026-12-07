#!/usr/bin/env python3
"""
North Tools Loader
Thin client for Windows, Linux, macOS, and Termux (Android).

- Verifies Ed25519 cryptographic signatures + SHA-256 hashes (pure Python, no C compiler)
  using only the standard library, before any third-party package is ever installed.
- Only after that trust check passes does it install pinned runtime dependencies
  (requests, flask) needed to run the verified body.
- Contains zero tool source code and zero secrets.
- Authenticates via @NorthVerifierbot single-use Telegram codes.
- Enforces manual admin approval + strict single-device hardware binding.
- Decrypts and runs authorized tools strictly in RAM, with automatic signed updates.
"""
import os
import sys
import sysconfig

_KEEP = {os.path.realpath(v) for k, v in sysconfig.get_paths().items() if k in ("stdlib", "platstdlib", "purelib", "platlib")}
_UNTRUSTED = {os.path.realpath(p) for p in [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
              + os.environ.get("PYTHONPATH", "").split(os.pathsep) if p} - _KEEP
sys.path[:] = [p for p in sys.path if p and os.path.realpath(p) not in _UNTRUSTED]

import argparse
import base64
from collections import OrderedDict
import gc
import gzip
import hashlib
import hmac
import importlib.metadata as md
import importlib.util
import json
import platform
import re
import secrets
import shutil
import site
import socket
import struct
import subprocess
import tempfile
import threading
import time
import urllib.parse
import uuid
import webbrowser
from pathlib import Path

LOADER_VERSION = "1.1.8"
MAX_LOADED_TOOLS = 3
BOOT_ID = f"{os.getpid()}-{int(time.time() * 1000)}"
DEFAULT_TOOL_ID = "url_cleaner"
API_BASE = "https://north-verifier.northverifier.workers.dev"
BOT_USERNAME = "NorthVerifierbot"
BOT_URL = f"https://t.me/{BOT_USERNAME}"

ED25519_PUBLIC_KEY_HEX = "0450961f966fb97d2fc4a6cb5fb38c738ccab80921b044b23e9c4b819bce7cbe"

SCRIPT_PATH = Path(__file__).resolve()
STATE_DIR = Path.home() / ".north_tools"
SESSION_FILE = STATE_DIR / "session.json"
SALT_FILE = STATE_DIR / ".device_salt"
VERSION_FILE = STATE_DIR / ".body_version"
LEGACY_SESSION_PATHS = (
    Path.home() / ".north_suite" / "session.json",
    Path.home() / ".north_url_cleaner" / "session.json",
)


def _secure_state_dir():
    """Private state folder (0700 / 0600 on POSIX), and never follow a symlink planted in its place."""
    if STATE_DIR.is_symlink() or any(p.is_symlink() for p in (SESSION_FILE, SALT_FILE, VERSION_FILE)):
        print("[!] A North state path is a symlink. Refusing to use it.")
        sys.exit(1)
    STATE_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "posix":
        if os.getuid() != 0 and STATE_DIR.stat().st_uid != os.getuid():
            print("[!] ~/.north_tools belongs to another user. Refusing to use it.")
            sys.exit(1)
        os.chmod(STATE_DIR, 0o700)
        for p in (SESSION_FILE, SALT_FILE, VERSION_FILE):
            if p.exists():
                os.chmod(p, 0o600)


def _safe_state_write(path: Path, text: str) -> None:
    """Atomic write: private temp file next to the target, fsync, then replace. Raises on any failure."""
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(4)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


_secure_state_dir()


def is_termux() -> bool:
    return "com.termux" in os.environ.get("PREFIX", "") or os.path.isdir("/data/data/com.termux")


PINNED_DEPS = (("requests", "requests==2.32.3"), ("flask", "flask==3.0.3"))


def _dep_state(mod: str, pin: str) -> str:
    """'ok', 'missing' or 'bad': wrong version, a module that is not the package's own file, or an
    entry file that no longer matches the hash pip recorded when it installed it."""
    name, _, want = pin.partition("==")
    try:
        dist = md.distribution(name)
    except md.PackageNotFoundError:
        return "missing"
    if dist.version != want:
        return "bad"
    try:
        spec = importlib.util.find_spec(mod)
        origin = os.path.realpath(spec.origin) if spec and spec.origin else ""
        if dist.files is None:
            return "ok" if origin else "bad"
        for f in dist.files:
            if os.path.realpath(dist.locate_file(f)) == origin:
                if f.hash and f.hash.mode == "sha256":
                    got = base64.urlsafe_b64encode(hashlib.sha256(Path(origin).read_bytes()).digest()).rstrip(b"=")
                    return "ok" if got.decode() == f.hash.value else "bad"
                return "ok"
    except Exception:
        pass
    return "bad"


def ensure_dependencies():
    state = {pin: _dep_state(mod, pin) for mod, pin in PINNED_DEPS}
    missing = [p for p, s in state.items() if s == "missing"]
    bad = [p for p, s in state.items() if s == "bad"]
    if not (missing or bad):
        return

    print(f"[*] Installing/repairing packages ({', '.join(missing + bad)})...", flush=True)
    base_cmd = [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check"]
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    for extra, pins in ((["--force-reinstall", "--no-deps"], bad), ([], missing)):
        for mode in ([], ["--user"], ["--break-system-packages"]):
            if not pins:
                break
            try:
                res = subprocess.run(base_cmd + extra + mode + pins, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     text=True, cwd=str(STATE_DIR), env=env)
                if res.returncode == 0:
                    break
            except FileNotFoundError:
                break
            except Exception:
                continue
    user_site = site.getusersitepackages()
    if os.path.isdir(user_site) and user_site not in sys.path:
        sys.path.append(user_site)
    importlib.invalidate_caches()

    if all(_dep_state(mod, pin) == "ok" for mod, pin in PINNED_DEPS):
        print("[+] Packages installed cleanly.", flush=True)
        return
    print("[!] Automatic package install/repair failed. Refusing to run with unverified packages.")
    if is_termux():
        print("    On Termux run: pkg install python && pip install --force-reinstall " + " ".join(p for _, p in PINNED_DEPS))
    else:
        print(f"    Run manually: {sys.executable} -m pip install --force-reinstall {' '.join(p for _, p in PINNED_DEPS)}")
    sys.exit(1)


_P = (1 << 255) - 19
_L = (1 << 252) + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_I = pow(2, (_P - 1) // 4, _P)
_By = (4 * pow(5, _P - 2, _P)) % _P


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P)
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P != 0:
        x = (x * _I) % _P
    if x % 2 != 0:
        x = _P - x
    return x


_Bx = _xrecover(_By)
_B = (_Bx % _P, _By % _P, 1, (_Bx * _By) % _P)


def _padd(P, Q):
    A = ((P[1] - P[0]) * (Q[1] - Q[0])) % _P
    B = ((P[1] + P[0]) * (Q[1] + Q[0])) % _P
    C = (2 * P[3] * Q[3] * _D) % _P
    D = (2 * P[2] * Q[2]) % _P
    E, F, G, H = (B - A) % _P, (D - C) % _P, (D + C) % _P, (B + A) % _P
    return ((E * F) % _P, (G * H) % _P, (F * G) % _P, (E * H) % _P)


def _pmul(P, e: int):
    Q = (0, 1, 1, 0)
    while e > 0:
        if e & 1:
            Q = _padd(Q, P)
        P = _padd(P, P)
        e >>= 1
    return Q


def _penc(P) -> bytes:
    zi = pow(P[2], _P - 2, _P)
    x, y = (P[0] * zi) % _P, (P[1] * zi) % _P
    b = bytearray(y.to_bytes(32, "little"))
    b[31] |= (x & 1) << 7
    return bytes(b)


def _pdec(s: bytes):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little") & ((1 << 255) - 1)
    if y >= _P:
        return None
    sign = (s[31] >> 7) & 1
    u = (y * y - 1) % _P
    v = (_D * y * y + 1) % _P
    xx = (u * pow(v, _P - 2, _P)) % _P
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P != 0:
        x = (x * _I) % _P
        if (x * x - xx) % _P != 0:
            return None
    if x == 0 and sign:
        return None
    if (x & 1) != sign:
        x = _P - x
    return (x, y, 1, (x * y) % _P)


def ed25519_verify(pub_hex: str, msg: bytes, sig_hex: str) -> bool:
    try:
        pub = bytes.fromhex(pub_hex)
        sig = bytes.fromhex(sig_hex)
        if len(pub) != 32 or len(sig) != 64:
            return False
        A = _pdec(pub)
        R = _pdec(sig[:32])
        S = int.from_bytes(sig[32:], "little")
        if A is None or R is None or S >= _L:
            return False
        k = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % _L
        lhs = _pmul(_B, S)
        rhs = _padd(R, _pmul(A, k))
        return hmac.compare_digest(_penc(lhs), _penc(rhs))
    except Exception:
        return False


def stream_xor_decrypt(enc_bytes: bytes, key_material: str) -> bytes:
    key = hashlib.sha256(key_material.encode("utf-8")).digest()
    out = bytearray(len(enc_bytes))
    pos = 0
    blk = 0
    n = len(enc_bytes)
    while pos < n:
        ks = hmac.new(key, struct.pack(">I", blk), hashlib.sha256).digest()
        blk += 1
        take = min(32, n - pos)
        for i in range(take):
            out[pos + i] = enc_bytes[pos + i] ^ ks[i]
        pos += take
    return bytes(out)


def verify_signed_bytes(target: str, version: str, expected_sha256: str, signature_hex: str, raw_bytes: bytes) -> tuple[bool, str]:
    actual_sha = hashlib.sha256(raw_bytes).hexdigest()
    if not hmac.compare_digest(actual_sha.lower(), str(expected_sha256 or "").lower()):
        return False, "SHA-256 integrity check failed (file corrupted or modified)."
    msg = f"{target}|{version}|{actual_sha}".encode("utf-8")
    if not ed25519_verify(ED25519_PUBLIC_KEY_HEX, msg, str(signature_hex or "")):
        return False, "Ed25519 signature check failed (untrusted or tampered release)."
    return True, "Verified"


def _version_tuple(v: str):
    m = re.fullmatch(r"(\d{1,6})\.(\d{1,6})\.(\d{1,6})", v or "")
    return tuple(int(x) for x in m.groups()) if m else None


def _self_test_ed25519() -> None:
    pub = "3b6a27bcceb6a42d62a3a8d02a6f0d73653215771de243a63ac048a18b59da29"[:64]
    msg = b"north-kat"
    sig = (
        "06508ef5d6200b9f35e63fc83236381061be9e0f995b746aca81285620121ab"
        "46fb7d8920395154b6aa1eb7b408f6877665044f8f311b014cc1f315c91fbac06"
    )
    checks = (
        ed25519_verify(pub, msg, sig) is True,
        ed25519_verify(pub, b"different", sig) is False,
        ed25519_verify(pub, msg, sig[:-2] + ("00" if sig[-2:] != "00" else "01")) is False,
        ed25519_verify("00" * 32, msg, sig) is False,
        ed25519_verify(pub, msg, "00" * 64) is False,
        ed25519_verify("ab" * 16, msg, sig) is False,
        ed25519_verify(pub, msg, "ab" * 32) is False,
    )
    k1 ="d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    s1 = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    k2 = "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c"
    s2 = "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"
    s_int = int.from_bytes(s1[32:], "little")
    checks += (
        ed25519_verify(k1, b"", s1.hex()) is True,
        ed25519_verify(k2, b"\x72", s2) is True,
        ed25519_verify(k1, b"", (s1[:32] + (s_int + _L).to_bytes(32, "little")).hex()) is False,
        ed25519_verify(k1, b"", (s1[:32] + _L.to_bytes(32, "little")).hex()) is False,
        ed25519_verify(k1, b"", ((_P + 1).to_bytes(32, "little") + s1[32:]).hex()) is False,
    )
    if not all(checks):
        print("[!] FATAL: Ed25519 verifier failed its self-test. Refusing to run for safety.")
        sys.exit(1)


MAX_RELEASE_HTTP_BYTES = 64 * 1024 * 1024
MAX_RELEASE_RAW_BYTES = 48 * 1024 * 1024


def _download_release_json(url: str, timeout: float = 25) -> dict:
    import io
    import urllib.request
    import urllib.error

    req = urllib.request.Request(url, headers={"User-Agent": "north-loader"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "application/json" not in ctype:
                print(f"[!] Unexpected response content-type: {ctype or '(none)'}")
                sys.exit(1)
            clen = resp.headers.get("Content-Length")
            if clen is not None and int(clen) > MAX_RELEASE_HTTP_BYTES:
                print("[!] Server response declared an oversized body. Refusing to download.")
                sys.exit(1)
            chunks = []
            total = 0
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_RELEASE_HTTP_BYTES:
                    print("[!] Server response exceeded the maximum allowed size. Refusing to download.")
                    sys.exit(1)
                chunks.append(chunk)
            raw = b"".join(chunks)
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8", "replace"))
            print(f"[!] {body.get('error') or f'Download failed (HTTP {exc.code}).'}")
        except Exception:
            print(f"[!] Download failed (HTTP {exc.code}).")
        sys.exit(1)
    except Exception as exc:
        print(f"[!] Could not reach the server: {exc}")
        sys.exit(1)

    try:
        return json.loads(raw.decode("utf-8"))
    except Exception as exc:
        print(f"[!] Could not decode the server response: {exc}")
        sys.exit(1)


def _fetch_and_run_body():
    _self_test_ed25519()

    d = _download_release_json(f"{API_BASE}/api/releases/download/loader_body")
    if not d.get("ok"):
        print(f"[!] {d.get('error') or 'Download failed.'}")
        sys.exit(1)

    version = str(d.get("version") or "")
    sha256_hex = str(d.get("sha256") or "")
    sig_hex = str(d.get("signature") or "")
    payload_b64 = str(d.get("payload_b64") or "")
    if not (version and sha256_hex and sig_hex and payload_b64):
        print("[!] Incomplete release metadata from server.")
        sys.exit(1)

    if len(payload_b64) > MAX_RELEASE_HTTP_BYTES:
        print("[!] Release payload exceeds the maximum allowed size. Refusing to decode.")
        sys.exit(1)

    try:
        compressed = base64.b64decode(payload_b64, validate=True)
    except Exception as exc:
        print(f"[!] Could not decode the server response: {exc}")
        sys.exit(1)

    try:
        import io
        with gzip.GzipFile(fileobj=io.BytesIO(compressed)) as gz:
            raw_bytes = gz.read(MAX_RELEASE_RAW_BYTES + 1)
    except Exception as exc:
        print(f"[!] Could not decode the server response: {exc}")
        sys.exit(1)
    if len(raw_bytes) > MAX_RELEASE_RAW_BYTES:
        print("[!] Decompressed release exceeds the maximum allowed size. Refusing to run.")
        sys.exit(1)

    ok, msg = verify_signed_bytes("loader_body", version, sha256_hex, sig_hex, raw_bytes)
    if not ok:
        print(f"[!] {msg}")
        sys.exit(1)

    current = _version_tuple(version)
    if current is None:
        print(f"[!] Signed loader_body has an invalid version string ({version!r}). Refusing to run.")
        sys.exit(1)
    try:
        last = _version_tuple(VERSION_FILE.read_bytes().decode("utf-8", "replace").strip())
    except FileNotFoundError:
        last = None
    except OSError as exc:
        print(f"[!] Cannot read the anti-rollback state ({exc}). Refusing to run.")
        sys.exit(1)
    if last and current < last:
        print(f"[!] Refusing an older signed loader_body (v{version} < previously seen v{'.'.join(map(str, last))}).")
        sys.exit(1)

    try:
        code_obj = compile(raw_bytes.decode("utf-8"), "<north-body>", "exec")
    except Exception as exc:
        print(f"[!] Verified body failed to compile: {exc}")
        sys.exit(1)

    if last is None or current > last:
        try:
            _safe_state_write(VERSION_FILE, version)
        except OSError as exc:
            print(f"[!] Cannot save the anti-rollback state ({exc}). Refusing to run.")
            sys.exit(1)

    ensure_dependencies()

    import requests
    from flask import Flask, jsonify, render_template_string, request
    from werkzeug.serving import make_server
    import logging

    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    try:
        import flask.cli as _flask_cli
        _flask_cli.show_server_banner = lambda *a, **k: None
    except Exception:
        pass

    globals().update({
        "requests": requests, "Flask": Flask, "jsonify": jsonify,
        "render_template_string": render_template_string, "request": request,
        "make_server": make_server, "logging": logging,
    })
    exec(code_obj, globals())


if __name__ == "__main__":
    _fetch_and_run_body()
    main()
