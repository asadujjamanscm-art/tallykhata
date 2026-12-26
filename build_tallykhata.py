#!/usr/bin/env python3
"""Build standalone TallyKhata APK by deriving it from Business Tools v2.61.

Manual packaging (Gradle daemon is blocked in this environment): every dex,
native library and resource entry is carried over byte-identical from the
verified v2.60 APK except the deliberate changes below. The result is
zipaligned and signed with the real apksigner + pinned keystore
(signing/debug.keystore, same certificate as Business Tools). No signature
is ever hand-rolled. Keystore passwords come from the environment
(KS_PASS / KEY_PASS / KEY_ALIAS), never from this file.

Deliberate changes vs business-tools-v2.61.apk:
  * AndroidManifest.xml (binary): package -> com.salamtraders.tallykhata,
    versionCode 73 -> 6, versionName 2.61 -> 1.5, FileProvider/startup/
    dynamic-receiver authorities re-based to the new package,
    MANAGE_EXTERNAL_STORAGE permission removed (khata does not use
    Downloads auto-detect; exports go through MediaStore), debuggable
    true -> false. The activity class name stays
    com.salamtraders.cashkyc.MainActivity (that is the class in the dex;
    an activity class may live outside the application package).
  * resources.arsc: package name + app label "Business Tools" ->
    "TallyKhata" + package_name/custom_url_scheme strings re-based.
    Resource IDs are untouched.
  * classes10.dex: MainActivity recompiled (javac + d8, isolated class)
    so Android back at the khata root exits/minimizes in ONE press
    instead of the Business Tools double-back toast. Inner screens still
    walk WebView history back to the root. All other dexes byte-identical.
  * assets/public/index.html: dashboard replaced by a location.replace()
    shim into ./khata/index.html (replace = no extra history entry, so
    back at khata root cannot loop into a dashboard).
  * Other tools' web assets removed (b2b/cash/dso/history/incentive/kyc/
    performance/qr/salam/upay + vendor html2canvas/jsqr which khata does
    not load). khata/index.html, theme.js, native-export.js, jspdf and
    the four font files are carried over byte-identical.
  * Launcher icons (all densities + adaptive foreground/background +
    round) and splash images regenerated as a lavender/indigo ledger.
  * assets/capacitor.config.json: appId/appName updated.
"""
import io
import os
import struct
import subprocess
import sys
import zipfile

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_APK = os.path.join(ROOT, "business-tools-v2.61.apk")
OUT_UNSIGNED = "/tmp/tallykhata-build/tallykhata-unsigned.apk"
OUT_ALIGNED = "/tmp/tallykhata-build/tallykhata-aligned.apk"
OUT_APK = os.path.join(ROOT, "tallykhata-v1.5.apk")
BT = os.path.expanduser("~/android-sdk/build-tools/35.0.0")
JAVA_HOME = os.path.expanduser("~/jdk-21")
ANDROID_JAR = os.path.expanduser("~/android-sdk/platforms/android-36/android.jar")
KEYSTORE = os.path.join(ROOT, "signing", "debug.keystore")

OLD_PKG = "com.salamtraders.cashkyc"
NEW_PKG = "com.salamtraders.tallykhata"

# --------------------------------------------------------------------------
# Binary string-pool handling (AndroidManifest.xml is UTF-16, resources.arsc
# global pool is UTF-8; both have styleCount == 0 in this APK).
# --------------------------------------------------------------------------

def parse_pool(data, off):
    typ, hs, size, sc, stc, flags, ss, sts = struct.unpack_from("<HHIIIIII", data, off)
    assert typ == 0x0001, hex(typ)
    utf8 = bool(flags & 0x100)
    strings = []
    for i in range(sc):
        o = struct.unpack_from("<I", data, off + hs + i * 4)[0]
        p = off + ss + o
        if utf8:
            def rd(p):
                b = data[p]
                return (((b & 0x7F) << 8) | data[p + 1], p + 2) if b & 0x80 else (b, p + 1)
            _, p = rd(p)
            bl, p = rd(p)
            strings.append(data[p:p + bl].decode("utf-8"))
        else:
            ln = struct.unpack_from("<H", data, p)[0]
            p += 2
            if ln & 0x8000:
                ln = ((ln & 0x7FFF) << 16) | struct.unpack_from("<H", data, p)[0]
                p += 2
            strings.append(data[p:p + ln * 2].decode("utf-16-le"))
    return dict(hs=hs, size=size, sc=sc, stc=stc, flags=flags, utf8=utf8,
                strings=strings)


def build_pool(strings, utf8, flags):
    """Rebuild a styleCount==0 string pool chunk with the same string order."""
    def enc_len8(n):
        return bytes([0x80 | (n >> 8), n & 0xFF]) if n >= 0x80 else bytes([n])

    blob = b""
    offsets = []
    for s in strings:
        offsets.append(len(blob))
        if utf8:
            b = s.encode("utf-8")
            blob += enc_len8(len(s)) + enc_len8(len(b)) + b + b"\x00"
        else:
            b = s.encode("utf-16-le")
            n = len(b) // 2
            if n >= 0x8000:
                blob += struct.pack("<HH", 0x8000 | (n >> 16), n & 0xFFFF)
            else:
                blob += struct.pack("<H", n)
            blob += b + b"\x00\x00"
    hs = 28
    strings_start = hs + len(strings) * 4
    size = strings_start + len(blob)
    size = (size + 3) & ~3
    out = struct.pack("<HHIIIIII", 0x0001, hs, size, len(strings), 0, flags,
                      strings_start, 0)
    out += b"".join(struct.pack("<I", o) for o in offsets)
    out += blob
    out += b"\x00" * (size - len(out))
    return out


def replace_exact(strings, mapping):
    hits = {k: 0 for k in mapping}
    out = []
    for s in strings:
        if s in mapping:
            hits[s] += 1
            out.append(mapping[s])
        else:
            out.append(s)
    return out, hits

# --------------------------------------------------------------------------
# AndroidManifest.xml (binary XML)
# --------------------------------------------------------------------------

def patch_manifest(data):
    assert struct.unpack_from("<H", data, 0)[0] == 0x0003
    pool = parse_pool(data, 8)
    assert pool["stc"] == 0
    mapping = {
        OLD_PKG: NEW_PKG,
        OLD_PKG + ".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION":
            NEW_PKG + ".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",
        OLD_PKG + ".fileprovider": NEW_PKG + ".fileprovider",
        OLD_PKG + ".androidx-startup": NEW_PKG + ".androidx-startup",
        "2.61": "1.5",
        # NOTE: OLD_PKG + ".MainActivity" intentionally NOT renamed:
        # that is the real class name inside classes10.dex.
    }
    new_strings, hits = replace_exact(pool["strings"], mapping)
    assert all(v == 1 for v in hits.values()), hits
    assert OLD_PKG + ".MainActivity" in new_strings
    new_pool = build_pool(new_strings, pool["utf8"], pool["flags"])

    # Walk the remaining chunks; drop the MANAGE_EXTERNAL_STORAGE
    # uses-permission element; patch versionCode / debuggable typed values.
    chunks = []
    off = 8 + pool["size"]
    drop_next_end = False
    patched = {"versionCode": 0, "debuggable": 0, "dropped_permission": 0}
    while off < len(data):
        typ, hs, size = struct.unpack_from("<HHI", data, off)
        chunk = bytearray(data[off:off + size])
        if typ == 0x0102:  # start element
            name_idx = struct.unpack_from("<I", chunk, 20)[0]
            el = pool["strings"][name_idx]
            attr_start, attr_size, attr_count = struct.unpack_from("<HHH", chunk, 24)
            attrs = {}
            for i in range(attr_count):
                a = 16 + attr_start + i * attr_size
                a_name = struct.unpack_from("<I", chunk, a + 4)[0]
                a_raw = struct.unpack_from("<I", chunk, a + 8)[0]
                a_type = chunk[a + 15]
                a_data = struct.unpack_from("<I", chunk, a + 16)[0]
                attrs[pool["strings"][a_name]] = (a, a_raw, a_type, a_data)
            if el == "uses-permission" and "name" in attrs:
                raw = attrs["name"][1]
                if raw != 0xFFFFFFFF and pool["strings"][raw] == \
                        "android.permission.MANAGE_EXTERNAL_STORAGE":
                    drop_next_end = True
                    patched["dropped_permission"] += 1
                    off += size
                    continue
            if "versionCode" in attrs:
                a, _, a_type, a_data = attrs["versionCode"]
                assert a_type == 0x10 and a_data == 73, (a_type, a_data)
                struct.pack_into("<I", chunk, a + 16, 6)
                patched["versionCode"] += 1
            if "debuggable" in attrs:
                a, _, a_type, a_data = attrs["debuggable"]
                assert a_type == 0x12 and a_data == 0xFFFFFFFF, (a_type, a_data)
                struct.pack_into("<I", chunk, a + 16, 0)
                patched["debuggable"] += 1
        elif typ == 0x0103 and drop_next_end:  # end element of dropped node
            drop_next_end = False
            off += size
            continue
        chunks.append(bytes(chunk))
        off += size
    assert patched == {"versionCode": 1, "debuggable": 1,
                       "dropped_permission": 1}, patched
    body = new_pool + b"".join(chunks)
    return struct.pack("<HHI", 0x0003, 8, 8 + len(body)) + body

# --------------------------------------------------------------------------
# resources.arsc
# --------------------------------------------------------------------------

def patch_arsc(data):
    typ, hs, size, pkg_count = struct.unpack_from("<HHII", data, 0)
    assert typ == 0x0002 and pkg_count == 1
    pool = parse_pool(data, hs)
    assert pool["stc"] == 0
    mapping = {"Business Tools": "TallyKhata", OLD_PKG: NEW_PKG}
    new_strings, hits = replace_exact(pool["strings"], mapping)
    assert hits == {"Business Tools": 1, OLD_PKG: 1}, hits
    new_pool = build_pool(new_strings, pool["utf8"], pool["flags"])
    rest = bytearray(data[hs + pool["size"]:])
    # ResTable_package header: type(2) headerSize(2) size(4) id(4) name[128]u16
    p_typ, p_hs, p_size, p_id = struct.unpack_from("<HHII", rest, 0)
    assert p_typ == 0x0200
    old_name = bytes(rest[12:12 + 256]).decode("utf-16-le").split("\x00")[0]
    assert old_name == OLD_PKG, old_name
    name_field = NEW_PKG.encode("utf-16-le")
    name_field += b"\x00" * (256 - len(name_field))
    rest[12:12 + 256] = name_field
    body = new_pool + bytes(rest)
    return struct.pack("<HHII", 0x0002, hs, hs + len(body), pkg_count) + body

# --------------------------------------------------------------------------
# Icon / splash artwork: lavender-indigo ledger with tally marks.
# --------------------------------------------------------------------------

INDIGO_DARK = (55, 48, 163)     # #3730a3
INDIGO = (84, 84, 212)          # #5454d4 (khata lavender/indigo accent)
LAVENDER = (165, 180, 252)      # #a5b4fc
PAGE = (255, 255, 255)
LINE = (199, 210, 254)
RED = (220, 38, 38)             # দিলাম
GREEN = (22, 163, 74)           # পেলাম


def gradient(size, top=INDIGO, bottom=INDIGO_DARK):
    img = Image.new("RGB", (size, size), top)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(size - 1, 1)
        d.line([(0, y), (size, y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def draw_ledger(img, cx, cy, w):
    """Bold white ledger OPTICALLY centred at (cx, cy).

    v1.1: big taka sign + thick red/green tally bars, readable at
    launcher size. v1.2 optical centering: the indigo spine blends
    into the indigo background, so centring the full artwork bbox
    made the visible white page sit right of centre (user
    screenshot). The artwork is shifted left by (spine_w-off)/2 so
    the dominant white page itself is centred on cx (its centre was
    cx+(spine_w-off)/2); spine and lavender back cover are the
    accounted offsets on either side.
    Vertically the visible bbox (page + cover below) stays centred.
    """
    from PIL import ImageFont
    d = ImageDraw.Draw(img)
    h = w * 1.12
    off = w * 0.045
    spine_w = w * 0.17
    x0 = cx - (w + off) / 2 - (spine_w - off) / 2
    y0 = cy - (h + off) / 2
    x1, y1 = x0 + w, y0 + h
    r = w * 0.10
    d.rounded_rectangle([x0 + off, y0 + off, x1 + off, y1 + off],
                        radius=r, fill=LAVENDER + (255,))
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=PAGE + (255,))
    d.rounded_rectangle([x0, y0, x0 + spine_w, y1], radius=min(r, spine_w / 2), fill=INDIGO + (255,))
    d.rectangle([x0 + spine_w - r, y0, x0 + spine_w, y1], fill=INDIGO + (255,))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Black.ttf",
        int(w * 0.50))
    d.text(((x0 + spine_w + x1) / 2, y0 + h * 0.29), chr(0x09F3),
           font=font, fill=(30, 27, 75, 255), anchor="mm")
    bw, gap, bh = w * 0.075, w * 0.045, h * 0.30
    total = 6 * bw + 5 * gap
    bx = (x0 + spine_w + x1) / 2 - total / 2
    by = y0 + h * 0.58
    for i in range(6):
        colour = RED if i < 3 else GREEN
        d.rounded_rectangle([bx, by, bx + bw, by + bh],
                            radius=max(0, min(bw * 0.45, (bw - 2) / 2)), fill=colour + (255,))
        bx += bw + gap
    return img


def icon_png(size, kind):
    """kind: legacy | round | foreground | background. Rendered at 4x."""
    S = size * 4
    if kind == "background":
        img = gradient(S).convert("RGBA")
    elif kind == "foreground":
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        draw_ledger(img, S / 2, S / 2, S * 0.46)  # inside adaptive safe zone, circle-mask safe
    else:
        img = gradient(S).convert("RGBA")
        draw_ledger(img, S / 2, S / 2, S * 0.64)
        if kind == "round":
            mask = Image.new("L", (S, S), 0)
            ImageDraw.Draw(mask).ellipse([0, 0, S, S], fill=255)
            img.putalpha(mask)
    img = img.resize((size, size), Image.LANCZOS)
    if kind == "background":
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def splash_png(w, h, night):
    scale = 2
    W, H = w * scale, h * scale
    bg = (23, 20, 43) if night else (244, 243, 250)  # #17142b / #f4f3fa
    img = Image.new("RGB", (W, H), bg)
    tile = int(min(W, H) * 0.36)
    tile_img = gradient(tile).convert("RGBA")
    # rounded corners on the tile
    mask = Image.new("L", (tile, tile), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tile, tile],
                                           radius=int(tile * 0.22), fill=255)
    tile_img.putalpha(mask)
    draw_ledger(tile_img, tile / 2, tile / 2, tile * 0.68)
    img.paste(tile_img, ((W - tile) // 2, (H - tile) // 2), tile_img)
    img = img.resize((w, h), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()

# --------------------------------------------------------------------------
# MainActivity recompile (isolated class, javac + d8; stubs are compile-time
# only and are NOT dexed — runtime resolves against the real classes).
# --------------------------------------------------------------------------

MAIN_ACTIVITY_JAVA = """package com.salamtraders.cashkyc;

import android.os.Bundle;
import android.webkit.WebView;

import androidx.activity.OnBackPressedCallback;

import com.getcapacitor.BridgeActivity;

/* Standalone TallyKhata entry activity. Same class name as in Business
 * Tools (the rest of the dex set is carried over unchanged); only the
 * back behaviour differs: inner khata screens walk WebView history back
 * to the khata root, and one back press at the root exits/minimizes the
 * app like a normal single-purpose app (no dashboard to return to, no
 * double-back toast). */
public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                WebView webView = getBridge() != null ? getBridge().getWebView() : null;
                if (webView != null && webView.canGoBack()) {
                    webView.goBack();
                    return;
                }
                moveTaskToBack(true);
            }
        });
    }
}
"""

STUBS = {
    "androidx/lifecycle/Lifecycle.java":
        "package androidx.lifecycle;\npublic class Lifecycle {}\n",
    "androidx/lifecycle/LifecycleOwner.java":
        "package androidx.lifecycle;\n"
        "public interface LifecycleOwner { Lifecycle getLifecycle(); }\n",
    "androidx/activity/OnBackPressedCallback.java":
        "package androidx.activity;\n"
        "public abstract class OnBackPressedCallback {\n"
        "  public OnBackPressedCallback(boolean enabled) {}\n"
        "  public abstract void handleOnBackPressed();\n}\n",
    "androidx/activity/OnBackPressedDispatcher.java":
        "package androidx.activity;\n"
        "import androidx.lifecycle.LifecycleOwner;\n"
        "public class OnBackPressedDispatcher {\n"
        "  public void addCallback(LifecycleOwner owner, OnBackPressedCallback cb) {}\n}\n",
    "androidx/activity/ComponentActivity.java":
        "package androidx.activity;\n"
        "import androidx.lifecycle.Lifecycle;\n"
        "import androidx.lifecycle.LifecycleOwner;\n"
        "public class ComponentActivity extends android.app.Activity"
        " implements LifecycleOwner {\n"
        "  public Lifecycle getLifecycle() { return null; }\n"
        "  public OnBackPressedDispatcher getOnBackPressedDispatcher() { return null; }\n}\n",
    "com/getcapacitor/Bridge.java":
        "package com.getcapacitor;\n"
        "public class Bridge { public android.webkit.WebView getWebView() { return null; } }\n",
    "com/getcapacitor/BridgeActivity.java":
        "package com.getcapacitor;\n"
        "public class BridgeActivity extends androidx.activity.ComponentActivity {\n"
        "  public Bridge getBridge() { return null; }\n}\n",
}


def build_main_activity_dex(workdir):
    src = os.path.join(workdir, "src")
    classes = os.path.join(workdir, "classes")
    os.makedirs(src, exist_ok=True)
    os.makedirs(classes, exist_ok=True)
    files = []
    for rel, text in STUBS.items():
        p = os.path.join(src, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(text)
        files.append(p)
    main = os.path.join(src, "com/salamtraders/cashkyc/MainActivity.java")
    os.makedirs(os.path.dirname(main), exist_ok=True)
    open(main, "w").write(MAIN_ACTIVITY_JAVA)
    files.append(main)
    env = dict(os.environ, JAVA_HOME=JAVA_HOME,
               PATH=os.path.join(JAVA_HOME, "bin") + ":" + os.environ["PATH"])
    subprocess.run([os.path.join(JAVA_HOME, "bin/javac"), "-cp", ANDROID_JAR,
                    "-d", classes] + files, check=True, env=env)
    dex_out = os.path.join(workdir, "dex")
    os.makedirs(dex_out, exist_ok=True)
    only = [os.path.join(classes, "com/salamtraders/cashkyc/MainActivity.class"),
            os.path.join(classes, "com/salamtraders/cashkyc/MainActivity$1.class")]
    subprocess.run([os.path.join(BT, "d8"), "--lib", ANDROID_JAR,
                    "--min-api", "24", "--output", dex_out] + only,
                   check=True, env=env)
    return open(os.path.join(dex_out, "classes.dex"), "rb").read()

# --------------------------------------------------------------------------

ENTRY_SHIM = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f4f3fa">
<title>TallyKhata</title>
<style>html,body{margin:0;height:100%;background:#f4f3fa}</style>
<script>try{sessionStorage.setItem('tallykhataStandalone','1');}catch(e){}
window.location.replace('./khata/index.html');</script>
</head>
<body></body>
</html>
"""

DROP_PREFIXES = tuple(
    "assets/public/%s/" % t for t in
    ("b2b", "cash", "dso", "history", "incentive", "kyc", "performance",
     "qr", "salam", "upay"))
DROP_FILES = {"assets/public/vendor/html2canvas.min.js",
              "assets/public/vendor/jsqr.min.js"}


def main():
    os.makedirs("/tmp/tallykhata-build", exist_ok=True)
    zin = zipfile.ZipFile(SRC_APK)
    names = zin.namelist()

    replacements = {}
    replacements["AndroidManifest.xml"] = patch_manifest(zin.read("AndroidManifest.xml"))
    replacements["resources.arsc"] = patch_arsc(zin.read("resources.arsc"))
    replacements["classes10.dex"] = build_main_activity_dex("/tmp/tallykhata-build/native")
    replacements["assets/public/index.html"] = ENTRY_SHIM.encode()
    cfg = zin.read("assets/capacitor.config.json").decode()
    cfg = cfg.replace(OLD_PKG, NEW_PKG).replace("Business Tools", "TallyKhata")
    assert NEW_PKG in cfg and "TallyKhata" in cfg
    replacements["assets/capacitor.config.json"] = cfg.encode()

    for n in names:
        base = os.path.basename(n)
        if n.startswith("res/mipmap") and base.endswith(".png"):
            with Image.open(io.BytesIO(zin.read(n))) as im:
                size = im.size[0]
            kind = ("background" if "background" in base else
                    "foreground" if "foreground" in base else
                    "round" if "round" in base else "legacy")
            replacements[n] = icon_png(size, kind)
        elif base == "splash.png" and n.startswith("res/"):
            with Image.open(io.BytesIO(zin.read(n))) as im:
                w, h = im.size
            replacements[n] = splash_png(w, h, night="night" in n)

    dropped, kept = [], 0
    with zipfile.ZipFile(OUT_UNSIGNED, "w") as zout:
        for info in zin.infolist():
            n = info.filename
            if n.startswith("META-INF/") and (
                    n == "META-INF/MANIFEST.MF"
                    or n.rsplit(".", 1)[-1].upper() in ("SF", "RSA", "DSA", "EC")):
                dropped.append(n + " (old signature)")
                continue
            if n.startswith(DROP_PREFIXES) or n in DROP_FILES:
                dropped.append(n)
                continue
            data = replacements.get(n)
            if data is None:
                data = zin.read(n)
            zi = zipfile.ZipInfo(n, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zout.writestr(zi, data)
            kept += 1
    print("kept entries:", kept)
    print("dropped entries:", len(dropped))
    for d in dropped:
        print("  drop", d)
    print("replaced entries:", len(replacements))
    for r in sorted(replacements):
        print("  replace", r, len(replacements[r]), "bytes")

    env = dict(os.environ, JAVA_HOME=JAVA_HOME,
               PATH=os.path.join(JAVA_HOME, "bin") + ":" + os.environ["PATH"])
    subprocess.run([os.path.join(BT, "zipalign"), "-f", "-p", "4",
                    OUT_UNSIGNED, OUT_ALIGNED], check=True, env=env)
    ks_pass = os.environ["KS_PASS"]
    key_pass = os.environ["KEY_PASS"]
    alias = os.environ["KEY_ALIAS"]
    subprocess.run([os.path.join(BT, "apksigner"), "sign",
                    "--ks", KEYSTORE,
                    "--ks-pass", "env:KS_PASS",
                    "--key-pass", "env:KEY_PASS",
                    "--ks-key-alias", alias,
                    "--v1-signing-enabled", "false",
                    "--v2-signing-enabled", "true",
                    "--v3-signing-enabled", "true",
                    "--out", OUT_APK, OUT_ALIGNED],
                   check=True, env=env)
    print("signed ->", OUT_APK, os.path.getsize(OUT_APK), "bytes")


if __name__ == "__main__":
    main()
