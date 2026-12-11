"""Pustaka suara suasana: musik latar, suara latar (ambience) per tempat, dan efek pemancing suasana
(stinger), dibuat lewat ElevenLabs Sound Effects (bebas royalti di paket berbayar).

  python3 asset_pipeline/buat_suara.py              # buat yang belum ada, rapikan, tulis index
  python3 asset_pipeline/buat_suara.py --biaya      # perkiraan kredit untuk yang belum ada
  python3 asset_pipeline/buat_suara.py --ulang lucu malam   # buat ulang beberapa suara
  python3 asset_pipeline/buat_suara.py --rapikan    # hanya rapikan + index (tanpa kuota)

Mentah dari ElevenLabs disimpan di assets_src/07_suara/, hasil rapi (keras suara disamakan, efek
dipotong diam depannya) di assets/suara/ + index assets/suara/suara.json yang dibaca mesin.
Biaya: ±10 kredit per detik suara.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "engine"))
import narasi as N  # noqa: E402

SRC = REPO / "assets_src" / "07_suara"
OUT = REPO / "assets" / "suara"
SR = 44100

_MUSIK = "Instrumental only, no vocals, no singing. Steady from start to end, no intro and no ending, seamless loop."
_LATAR = "No music, no clear speech. Steady and continuous, seamless loop."

# (nama, judul, durasi detik, prompt)
MUSIK = [
    ("lucu", "Lucu / jahil",
     30, "Playful comedic cartoon background music: bouncy pizzicato strings, ukulele and light glockenspiel, "
         "110 bpm, cheerful and mischievous."),
    ("penasaran", "Penasaran (edukasi)",
     30, "Curious and intriguing background music for an educational explainer video: light plucked synth "
         "arpeggio, soft marimba, gentle kick and finger snaps, 100 bpm, makes you want to know more."),
    ("tegang", "Tegang",
     30, "Tense suspense background music: low pulsing synth bass, ticking hi-hat, string tremolo, 120 bpm, "
         "rising anxiety but not horror."),
    ("sedih", "Sedih",
     30, "Sad emotional background music: slow soft piano melody over a warm string pad, 70 bpm, melancholic "
         "and gentle."),
    ("semangat", "Semangat / motivasi",
     30, "Upbeat motivational background music: energetic pop drums, hand claps, bright electric guitar and "
         "synth, 128 bpm, positive and driving."),
    ("santai", "Santai (lo-fi)",
     30, "Chill lo-fi hip hop background music: mellow electric piano chords, soft dusty drums, light vinyl "
         "crackle, 80 bpm, relaxed."),
    ("horor", "Horor ringan",
     30, "Light spooky background music for a funny horror scene: eerie music box melody over a low dark "
         "drone, creepy but a little playful, slow."),
    ("epik", "Epik / menang",
     30, "Epic triumphant background music: big orchestral drums, heroic brass and soaring strings, 110 bpm, "
         "victorious and inspiring."),
    ("panik", "Panik / kejar-kejaran",
     30, "Frantic comedic chase music: fast staccato strings, xylophone runs, busy percussion, 160 bpm, "
         "panic and hurry like being late."),
]

LATAR = [
    ("malam", "Malam (jangkrik)",
     15, "Night ambience outside a house: loud, clear crickets chirping steadily, an occasional gecko call far "
         "away, otherwise calm."),
    ("pagi", "Pagi (burung)",
     15, "Morning ambience: cheerful birds chirping and singing clearly, a rooster crowing once in the "
         "distance, light breeze."),
    ("kota", "Jalan kota",
     15, "Busy city street ambience during the day: steady traffic of cars and motorbikes passing by, distant "
         "horns, city hum."),
    ("macet", "Macet",
     15, "Traffic jam ambience: idling car and motorbike engines, many impatient car horns honking, stop and "
         "go traffic."),
    ("hujan", "Hujan",
     15, "Steady rain falling on a window and a roof, soft distant thunder rumble, cozy and a little sad."),
    ("dapur", "Dapur",
     15, "Home kitchen ambience: oil sizzling in a frying pan, a spoon stirring a pot, gentle bubbling."),
    ("kantor", "Kantor",
     15, "Office ambience: air conditioning hum, people typing on keyboards, mouse clicks, a phone ringing "
         "once far away, soft murmur."),
    ("kelas", "Ruang kelas",
     15, "Classroom ambience: students chattering softly in the background, chairs scraping, pencils "
         "writing, playful murmurs."),
    ("keramaian", "Keramaian (warung / toko / mal)",
     15, "Indoor crowd ambience in a busy shop or food stall: many people murmuring, plates and cutlery "
         "clinking, footsteps."),
    ("alam", "Alam (sawah / gunung)",
     15, "Countryside nature ambience: gentle wind across open fields, rustling leaves, distant birds, a "
         "small flowing stream."),
    ("pantai", "Pantai",
     15, "Beach ambience: gentle ocean waves rolling onto the shore, seagulls in the distance, soft wind."),
    ("rumah_sakit", "Rumah sakit",
     15, "Hospital room ambience: a clearly audible electronic heart monitor beeping steadily once every "
         "second, soft air conditioning hum underneath."),
    ("gym", "Gym",
     15, "Gym ambience: metal weights clanking, a treadmill running, people exhaling hard during exercise."),
    ("angker", "Rumah sepi malam (seram)",
     15, "Creepy quiet house at night: low wind howling outside, old wooden floor creaking, a slow clock "
         "ticking, a dog howling far away."),
    ("sore", "Sore di kampung",
     15, "Calm late afternoon village ambience: birds settling in the trees, light breeze, a motorbike "
         "passing far away, children playing in the distance."),
]

EFEK = [
    ("tegang_naik", "Naik tegang (riser)", 4, "Cinematic tension riser: a whoosh and strings that steadily "
                                              "rise in pitch and volume over three seconds, then cut off "
                                              "abruptly at the peak."),
    ("dun_dun", "Dun dun duuun", 3, "Dramatic comedy reveal stinger: three heavy orchestral hits 'dun dun "
                                    "duuun' with timpani."),
    ("krik_krik", "Krik krik (garing)", 3, "Awkward silence joke: a few lonely crickets chirping in an empty, "
                                           "quiet room."),
    ("gagal", "Terompet gagal", 3, "Sad trombone 'wah wah wah wahhh', comedic failure sound."),
    ("tada", "Ta-da", 2.5, "Short triumphant success fanfare 'ta-da' with bright brass and a cymbal crash."),
    ("aha", "Aha / dapet ide", 2, "Magical realization sound: a bright sparkling chime glissando, an 'aha' "
                                  "idea moment."),
    ("kaching", "Ka-ching", 1.5, "Cash register 'ka-ching' with coins jingling."),
    ("detak_jantung", "Detak jantung", 4, "Nervous heartbeat thumping loudly, getting a little faster."),
    ("jam_tik", "Jam berdetak", 4, "A clock ticking fast and loud, urgent countdown."),
    ("glitch", "Glitch", 1.5, "Short digital glitch and static burst, like a phone screen glitching."),
    ("notif", "Notifikasi HP", 1, "A smartphone notification chime, one short bright pleasant ping."),
    ("ketawa", "Penonton ketawa", 3, "A small studio audience laughing together briefly, sitcom laugh track."),
    ("ooh", "Penonton 'ooh'", 2.5, "A small crowd going 'ooooh' in amazement together."),
    ("rekam_stop", "Piringan berhenti", 1.5, "A vinyl record scratch that suddenly stops the music."),
    ("boom", "Boom sinematik", 3, "A deep cinematic boom impact with a long rumbling tail."),
    ("swipe", "Usap layar HP", 1, "A crisp, clearly audible quick swoosh of a finger flicking across a phone "
                                  "touchscreen."),
    ("drum_roll", "Drum roll", 3, "A snare drum roll building suspense, ending with a cymbal hit."),
    ("perut_lapar", "Perut keroncongan", 2, "A loud funny hungry stomach growling and gurgling."),
    ("ngorok", "Ngorok", 3, "A person snoring loudly in deep sleep, two slow comedic snores."),
    ("ketuk_pintu", "Ketuk pintu", 1.5, "Three firm knocks on a wooden door."),
]

# background -> suara latar bawaan (latar_suara: otomatis)
LATAR_BG = {
    "kamar_pagi": "pagi", "kamar_malam": "malam", "dapur": "dapur", "ruang_makan_malam": "malam",
    "teras_kampung": "sore", "kelas": "kelas", "kantor": "kantor", "ruang_bos": "kantor", "jalan_kota": "kota",
    "jalan_malam": "kota", "macet": "macet", "warung": "keramaian", "minimarket": "keramaian", "taman": "pagi",
    "desa_sawah": "alam", "pantai": "pantai", "puncak_gunung": "alam", "masjid_senja": "sore",
    "rumah_sakit": "rumah_sakit", "gym": "gym", "kamar_gamer": "malam", "halte": "kota", "lorong_horor": "angker",
    "jendela_hujan": "hujan",
    # latar v1.2 (begitu gambarnya ada)
    "jalur_gunung": "alam", "mall": "keramaian", "restoran": "keramaian", "lorong_rumah": "malam",
}

JENIS = {"musik": (MUSIK, 0.35, True), "latar": (LATAR, 0.5, True), "efek": (EFEK, 0.6, False)}
# keras suara hasil rapi (RMS bagian bersuara); mesin mengalikan lagi dengan volume per jenis
RMS = {"musik": 0.12, "latar": 0.10, "efek": 0.14}


def semua():
    for jenis, (daftar, pengaruh, loop) in JENIS.items():
        for nama, judul, dur, prompt in daftar:
            yield jenis, nama, judul, dur, prompt, pengaruh, loop


def teks_prompt(jenis, prompt):
    return prompt + " " + (_MUSIK if jenis == "musik" else _LATAR if jenis == "latar" else "")


def buat(jenis, nama, dur, prompt, pengaruh, loop):
    data = dict(text=teks_prompt(jenis, prompt).strip(), model_id="eleven_text_to_sound_v2",
                duration_seconds=dur, prompt_influence=pengaruh)
    if loop:
        data["loop"] = True
    isi, h = N._minta("POST", f"{N.API}/sound-generation?output_format=mp3_44100_128", data, biner=True)
    f = SRC / jenis / f"{nama}.mp3"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(isi)
    return int(h.get("Character-Cost", h.get("character-cost", 0)) or 0)


def baca(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def rapikan(x, jenis):
    n = int(SR * 0.02)
    m = len(x) // n
    rms = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(axis=1))
    if jenis == "efek":  # buang diam di depan & belakang supaya pas waktunya
        depan = np.where(rms > 0.01 * rms.max())[0]  # -40 dB: bagian naik pelan (riser) tetap ada
        belakang = np.where(rms > 0.003 * rms.max())[0]  # -50 dB: ekor gema tetap ada
        a, b = max(0, depan[0] * n - int(SR * 0.01)), min(len(x), (belakang[-1] + 1) * n + int(SR * 0.05))
        x = x[a:b].copy()
        f = min(len(x) // 4, int(SR * 0.04))
        x[-f:] *= np.linspace(1, 0, f)
        m = len(x) // n
        rms = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(axis=1))
    aktif = rms[rms > 0.1 * np.percentile(rms, 95)]
    g = RMS[jenis] / max(np.sqrt((aktif ** 2).mean()), 1e-6)
    g = min(g, 0.89 / max(np.abs(x).max(), 1e-6))
    return x * g, 20 * np.log10(max(g, 1e-9))


def tulis(x, f):
    f.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(f)], input=x.astype(np.float32).tobytes(), check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ulang", nargs="*", default=[], help="nama suara yang dibuat ulang")
    ap.add_argument("--rapikan", action="store_true", help="tanpa membuat suara baru")
    ap.add_argument("--biaya", action="store_true")
    a = ap.parse_args()
    lama = {}
    idx_f = OUT / "suara.json"
    if idx_f.exists():
        for jenis in JENIS:
            lama.update(json.loads(idx_f.read_text()).get(jenis, {}))
    salah = set(a.ulang) - {s[1] for s in semua()}
    if salah:
        sys.exit(f"Tidak ada suara bernama: {', '.join(sorted(salah))}")
    perlu = [s for s in semua() if s[1] in a.ulang or not (SRC / s[0] / f"{s[1]}.mp3").exists()]
    if a.biaya or a.rapikan:
        print(f"Belum ada / dibuat ulang: {len(perlu)} suara, ±{sum(s[3] for s in perlu) * 10:.0f} kredit")
        if a.biaya:
            return
    else:
        total = 0
        for jenis, nama, judul, dur, prompt, pengaruh, loop in perlu:
            k = buat(jenis, nama, dur, prompt, pengaruh, loop)
            total += k
            lama.setdefault(nama, {})["kredit"] = lama.get(nama, {}).get("kredit", 0) + k
            print(f"  {jenis:5s} {nama:14s} {dur:4.1f} s  {k} kredit")
        print(f"Kredit terpakai: {total}")
    idx = dict(catatan="Dibuat oleh asset_pipeline/buat_suara.py (ElevenLabs Sound Effects). Jangan diedit "
                       "manual.", musik={}, latar={}, efek={}, latar_background=LATAR_BG)
    for jenis, nama, judul, dur, prompt, pengaruh, loop in semua():
        f = SRC / jenis / f"{nama}.mp3"
        if not f.exists():
            continue
        x, gain = rapikan(baca(f), jenis)
        rel = f"suara/{jenis}/{nama}.mp3"
        tulis(x, REPO / "assets" / rel)
        idx[jenis][nama] = dict(judul=judul, file=rel, durasi=round(len(x) / SR, 2), ulang=loop,
                                prompt=teks_prompt(jenis, prompt).strip(), gain_db=round(gain, 1),
                                kredit=lama.get(nama, {}).get("kredit", 0))
    OUT.mkdir(parents=True, exist_ok=True)
    idx_f.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
    print(f"Index: {idx_f.relative_to(REPO)} ({sum(len(idx[j]) for j in JENIS)} suara)")


if __name__ == "__main__":
    main()
