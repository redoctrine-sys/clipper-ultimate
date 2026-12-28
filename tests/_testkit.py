"""_testkit.py — pembantu bersama untuk selftest (v0.9.0). Bukan perkakas produksi.
Isi: pencarian font lintas-OS (tanpa jalur Linux terkunci) dan fixture sintetis kecil yang dibangkitkan saat uji
(menggantikan ketergantungan lama pada ../../f2-run di luar repo)."""
import os, shutil, subprocess

# Urutan: env CAPTION_FONT -> Linux -> Windows -> macOS. Hanya berkas TTF/OTF tebal yang umum ada.
_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/verdanab.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]

def find_font():
    """Jalur font tebal yang bisa dipakai uji, atau None. env CAPTION_FONT menang bila berkasnya ada."""
    env = os.environ.get("CAPTION_FONT")
    if env and os.path.exists(env):
        return env
    for p in _CANDIDATES:
        if os.path.exists(p):
            return p
    if shutil.which("fc-match"):
        try:
            p = subprocess.run(["fc-match", "-f", "%{file}", "sans:bold"], capture_output=True, text=True, timeout=10)
            if p.returncode == 0 and p.stdout and os.path.exists(p.stdout.strip()):
                return p.stdout.strip()
        except Exception:
            pass
    return None

def mini_brief(orientasi=None, min_s=1, max_s=120):
    """Brief minimal yang lolos brief.schema.json (campaign + duration + tiktok wajib). Pengganti brief.json produksi nyata."""
    b = {"campaign": {"name": "uji-sintetis", "kasus": "K2"}, "duration": {"min_s": min_s, "max_s": max_s}, "tiktok": {}}
    if orientasi:
        b["orientasi"] = orientasi
    return b

def make_av(path, size="1080x1920", dur=3, fps=30):
    """Video sintetis kecil (testsrc2 + sinus 440 Hz) h264+aac."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", f"testsrc2=s={size}:r={fps}:d={dur}",
                    "-f", "lavfi", "-i", f"sine=f=440:r=48000:d={dur}",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-r", str(fps),
                    "-c:a", "aac", "-b:a", "128k", "-shortest", path], check=True)
