"""v2.0 — Set animasi lengkap untuk semua tokoh (sprite sheet siap dipotong pipeline).

Prinsip supaya hasilnya mulus saat dianimasikan:
- Tiap tokoh punya turnaround (depan, 3/4, samping, belakang) sebagai referensi kedua.
- Siklus (jalan, lari, ...) frame terakhir menyambung lagi ke frame pertama.
- Transisi pose: frame 1 = pose berdiri netral persis seperti master, frame terakhir = pose
  tujuan. Mesin memutar maju untuk masuk ke pose, mundur untuk kembali berdiri.
- Gestur loop (ketawa, nangis, ngomel, ...) 3-4 frame yang bolak-balik halus.
- Mulut (6 bentuk) dan kedip (3) tiap tokoh untuk lip-sync.
- Maksimal 8 frame per sheet supaya tiap figur tetap cukup besar.

Kolom tiap sheet: (slug, judul, jenis, tampak, aksi, [frame...], kunci, prioritas)
  jenis    : siklus | transisi | gestur | sekali | kepala
  tampak   : depan | samping | tigaperempat
  kunci    : titik yang dikunci pipeline saat merapikan frame:
             kaki (telapak), kepala, pusat (pusat massa), kotak (lantai tiap frame), kepala_close
  prioritas: 1 = wajib (dipakai hampir semua cerita), 2 = penting, 3 = bonus
"""
import data as D

DEPAN = "front view"
SAMPING = "side view facing right"
TQ = "three-quarter view facing slightly to the right"
NETRAL = "standing still in the neutral relaxed front-facing pose exactly like the master reference"

# ---------------------------------------------------------------- blok yang dipakai semua tokoh

def _siklus_jalan(gaya=""):
    return ("jalan", "Siklus jalan 8 frame", "siklus", SAMPING, f"a smooth, even walk cycle{gaya}", [
        "contact: right leg forward with the heel touching the ground, left leg back, left arm swung forward",
        "down: body slightly lower, weight settling on the right leg, knees bent a little",
        "passing: left leg swinging past the right leg, arms close to the body",
        "up: body slightly higher, rising on the straight right leg",
        "contact: left leg forward with the heel touching the ground, right leg back, right arm swung forward",
        "down: body slightly lower, weight settling on the left leg",
        "passing: right leg swinging past the left leg, arms close to the body",
        "up: body slightly higher, rising on the straight left leg (the next frame loops back to frame 1)",
    ], "kepala", 1)


def _siklus_lari(gaya=""):
    return ("lari", "Siklus lari 8 frame", "siklus", SAMPING, f"a fast, energetic run cycle{gaya}, body leaning forward", [
        "right foot striking the ground in front, left leg stretched behind, arms swinging opposite",
        "right foot under the body, right knee bent absorbing the landing, body lowest",
        "pushing off the right foot, left knee driving forward and up",
        "flight: both feet off the ground, left leg reaching forward, right leg trailing behind",
        "left foot striking the ground in front, right leg stretched behind",
        "left foot under the body, left knee bent absorbing the landing, body lowest",
        "pushing off the left foot, right knee driving forward and up",
        "flight: both feet off the ground, right leg reaching forward (the next frame loops back to frame 1)",
    ], "kepala", 1)


def _balik_badan():
    return ("balik_badan", "Balik badan 5 frame (depan ke samping ke belakang)", "sekali", "rotating in place",
            "turning around on the spot, rotating smoothly toward his right side", [
                "front view, standing in the neutral pose",
                "three-quarter view facing slightly to the right",
                "side profile facing right",
                "three-quarter back view (the face is no longer visible)",
                "back view",
            ], "kaki", 2)


def _bicara():
    return ("bicara_gestur", "Gestur ngobrol 6 frame (loop)", "gestur", DEPAN,
            "talking to the viewer with natural, relaxed hand gestures, mouth open in every frame", [
                NETRAL + ", mouth slightly open",
                "one forearm lifting up to chest height, palm side open",
                "the same arm opening outward to the side, explaining",
                "both arms slightly open at waist height, shrugging lightly",
                "one arm pointing forward at the viewer",
                "arms lowering back toward the neutral pose (loops back to frame 1)",
            ], "kaki", 1)


def _melambai():
    return ("melambai", "Melambai 6 frame", "gestur", DEPAN, "a friendly wave to the viewer, smiling", [
        NETRAL,
        "one arm rising up beside the head",
        "the raised forearm tilted to the left",
        "the raised forearm upright",
        "the raised forearm tilted to the right",
        "the raised forearm upright again (frames 3-6 loop for a continuous wave)",
    ], "kaki", 1)


def _kaget():
    return ("kaget", "Kaget 5 frame (transisi)", "transisi", DEPAN, "getting startled", [
        NETRAL,
        "a tiny anticipation: shoulders dropping slightly, eyes starting to widen",
        "jumping a little off the ground in shock, arms flung up, eyes bulging, mouth wide open",
        "landing with knees bent, arms still up, shocked face",
        "standing frozen in shock, arms raised at the sides, mouth open (hold pose)",
    ], "kotak", 1)


def _tertawa():
    return ("tertawa", "Ketawa 4 frame (loop)", "gestur", DEPAN, "laughing out loud", [
        "leaning back slightly, eyes closed in happy arcs, mouth wide open laughing, arms near the belly",
        "bending forward a little, laughing, one arm holding the belly",
        "leaning back again, laughing harder, head tilted up",
        "bending forward a little, laughing (loops back to frame 1)",
    ], "kaki", 1)


def _sedih():
    return ("menangis", "Nangis 4 frame (loop)", "gestur", DEPAN, "crying sadly", [
        "shoulders slumped, head down, eyes shut tight, small tear drops falling",
        "shoulders shaking up slightly, sobbing, one arm wiping an eye",
        "shoulders down again, mouth wobbling, tears falling",
        "shoulders shaking up slightly, sobbing (loops back to frame 1)",
    ], "kaki", 2)


def _marah():
    return ("marah_hentak", "Marah hentak kaki 4 frame (loop)", "gestur", DEPAN,
            "angry and stomping the ground, fists clenched, angry eyebrows", [
                "standing angrily, fists clenched at the sides",
                "lifting one leg up high, ready to stomp",
                "stomping that foot down hard, a small impact burst at the foot",
                "lifting the other leg up, ready to stomp (loops back to frame 2 for repeated stomps)",
            ], "kotak", 2)


def _berpikir():
    return ("berpikir", "Berpikir 4 frame (transisi)", "transisi", DEPAN, "starting to think hard", [
        NETRAL,
        "one arm rising toward the chin, eyes looking up",
        "the arm tip touching the chin, head tilted, eyes looking up to the side",
        "holding the thinking pose, eyebrows raised (hold pose)",
    ], "kaki", 2)


def _menunjuk():
    return ("menunjuk", "Menunjuk ke samping 4 frame (transisi)", "transisi", DEPAN, "pointing at something to his right", [
        NETRAL,
        "turning the head to the right, the arm starting to rise",
        "the arm stretched straight out to the right side, pointing",
        "holding the pointing pose, a small confident smile (hold pose)",
    ], "kaki", 1)


def _tangan_pinggang():
    return ("tangan_pinggang", "Tangan di pinggang 3 frame (transisi)", "transisi", DEPAN, "putting both hands on the hips", [
        NETRAL,
        "both arms bending, the tips moving toward the hips",
        "both hands on the hips, elbows out, confident (hold pose)",
    ], "kaki", 2)


def _bersilang():
    return ("tangan_bersilang", "Tangan bersilang 3 frame (transisi)", "transisi", DEPAN, "crossing the arms over the chest", [
        NETRAL,
        "both arms rising and moving toward the chest",
        "arms crossed firmly over the chest (hold pose)",
    ], "kaki", 2)


def _facepalm():
    return ("facepalm", "Facepalm 4 frame (transisi)", "transisi", DEPAN, "doing a facepalm in disbelief", [
        NETRAL,
        "one arm rising, head starting to tilt down, eyes half closed",
        "the arm tip covering the face, head bowed",
        "holding the facepalm, shoulders slumped, a small sigh mark (hold pose)",
    ], "kaki", 2)


def _jempol():
    return ("jempol", "Jempol 3 frame (transisi)", "transisi", DEPAN, "giving a thumbs up to the viewer", [
        NETRAL,
        "one arm rising forward, a big smile starting",
        "the arm forward giving a thumbs up (a tiny thumb shape on the rounded tip), winking (hold pose)",
    ], "kaki", 2)


def _tepuk():
    return ("tepuk_tangan", "Tepuk tangan 3 frame (loop)", "gestur", DEPAN, "clapping happily", [
        "both arms in front of the chest, apart",
        "both arm tips meeting in a clap, a tiny clap burst",
        "both arms apart again (loops back to frame 2)",
    ], "kaki", 3)


def _lompat_senang():
    return ("lompat_senang", "Lompat senang 5 frame", "sekali", DEPAN, "jumping for joy", [
        "crouching slightly, arms down, excited",
        "springing up, legs straightening, both arms swinging up",
        "at the peak in mid-air, both arms raised high, legs tucked, eyes closed happily",
        "coming down, legs reaching for the ground",
        "landing in a small squat, arms still up, big smile",
    ], "pusat", 2)


def _kepala(key):
    return [
        ("mulut", "Bentuk mulut lip-sync 6 frame", "kepala", DEPAN,
         "a lip-sync mouth chart: the same head close-up repeated six times, eyes and everything else unchanged, "
         "only the mouth shape changes", [
             "mouth closed, a flat line (for M, B, P sounds)",
             "mouth slightly open, a small relaxed opening (rest position)",
             "mouth wide open, a tall oval (for A sounds)",
             "mouth a small round circle (for O and U sounds)",
             "mouth a wide open smile (for E and I sounds)",
             "mouth a small flat opening with the upper edge pressed down (for F and V sounds)",
         ], "kepala_close", 1),
        ("kedip", "Kedip mata 3 frame", "kepala", DEPAN,
         "an eye blink: the same head close-up repeated three times, only the eyes change", [
             "eyes fully open",
             "eyes half closed",
             "eyes fully closed as short curved lines",
         ], "kepala_close", 1),
    ]


# ---------------------------------------------------------------- daftar per tokoh

def _stiko():
    return [
        # Stiko sudah punya: jalan 8, lari 6, lompat 5, melambai 4 (+v2), bicara 4, tinju 4, jatuh 5,
        # duduk 4, mulut 6, kedip 3. Yang di bawah ini melengkapi.
        _balik_badan(),
        _kaget(),
        _menunjuk(),
        _berpikir(),
        _tangan_pinggang(),
        _bersilang(),
        _facepalm(),
        _jempol(),
        _tertawa(),
        _sedih(),
        _marah(),
        _tepuk(),
        ("bangun_dari_jatuh", "Bangun dari jatuh 5 frame", "sekali", SAMPING, "getting back up after falling down", [
            "lying flat on his back on the ground, dizzy",
            "rolling onto one side, one arm pushing on the ground",
            "on one knee, pushing up with one arm",
            "rising, legs straightening, a little wobbly",
            "standing upright again, shaking off the dizziness",
        ], "kotak", 1),
        ("berdiri_dari_duduk", "Berdiri dari kursi 4 frame", "sekali", SAMPING,
         "standing up from a simple wooden chair (the same chair in every frame)", [
             "seated comfortably on the chair",
             "leaning forward, hands on the knees",
             "pushing up, legs straightening, the body leaving the seat",
             "standing upright in front of the chair",
         ], "kaki", 2),
        ("mengendap", "Jalan mengendap 6 frame", "siklus", SAMPING,
         "sneaking slowly on tiptoe, crouched low, arms raised in front like a cartoon burglar, nervous eyes", [
             "crouched, right leg stepping far forward on tiptoe",
             "weight moving onto the right leg, body lowest",
             "left leg lifting high and passing, tiptoe",
             "crouched, left leg stepping far forward on tiptoe",
             "weight moving onto the left leg, body lowest",
             "right leg lifting high and passing, tiptoe (loops back to frame 1)",
         ], "kepala", 2),
        ("jalan_lesu", "Jalan lesu 8 frame", "siklus", SAMPING,
         "a slow, tired, sad walk cycle: head hanging low, shoulders slumped, arms dangling, small steps", [
             "contact: right foot forward, head low",
             "down: weight on the right leg, body sagging",
             "passing: left foot dragging past the right",
             "up: body barely rising",
             "contact: left foot forward, head low",
             "down: weight on the left leg, body sagging",
             "passing: right foot dragging past the left",
             "up: body barely rising (loops back to frame 1)",
         ], "kepala", 3),
        ("main_hp_scroll", "Main HP scroll 3 frame (loop)", "gestur", TQ,
         "standing and scrolling a smartphone held in one hand, eyes on the screen", [
             "the thumb tip at the bottom of the phone screen",
             "the thumb tip sliding up the screen",
             "the thumb tip at the top of the screen (loops back to frame 1)",
         ], "kaki", 2),
        ("mengetik", "Ngetik laptop 3 frame (loop)", "gestur", SAMPING,
         "sitting on a chair at a small desk typing fast on an open laptop (same chair, desk and laptop in every frame)", [
             "both arm tips on the keyboard, the left one pressing",
             "both arm tips on the keyboard, the right one pressing",
             "both arm tips slightly raised, focused face (loops back to frame 1)",
         ], "kaki", 3),
        ("makan", "Makan 4 frame (loop)", "gestur", SAMPING,
         "sitting at a small table eating from a plate with a spoon (same table and plate in every frame)", [
             "the spoon in the plate",
             "the spoon rising with food",
             "the spoon in the mouth, cheeks puffed, eyes closed happily",
             "chewing with puffed cheeks, the spoon lowering (loops back to frame 1)",
         ], "kaki", 3),
    ]


def _umum(key, gaya_jalan="", gaya_lari=""):
    """Set dasar untuk tokoh pendukung."""
    return _kepala(key) + [
        _siklus_jalan(gaya_jalan),
        _siklus_lari(gaya_lari),
        _bicara(),
        _melambai(),
        _balik_badan(),
        _kaget(),
        _tertawa(),
    ]


def _emak():
    return _umum("emak", ", the long purple robe swaying with each step and only the small feet showing below the hem",
                 ", holding the hem of the long robe with one hand") + [
        _facepalm(),
        _tangan_pinggang(),
        _marah(),
        ("ngomel", "Ngomel sambil nunjuk 4 frame (loop)", "gestur", DEPAN,
         "scolding angrily while pointing, mouth wide open, angry eyebrows", [
             "pointing forward with one arm, mouth wide open shouting",
             "the pointing arm jabbing forward, head pushed forward",
             "the arm pulled back slightly, mouth open, other hand on the hip",
             "jabbing forward again (loops back to frame 1)",
         ], "kaki", 1),
        ("lempar_sandal", "Lempar sandal 5 frame", "sekali", SAMPING,
         "throwing a blue flip-flop sandal like a pro pitcher, a focused determined face", [
             "standing, holding one blue flip-flop sandal in one hand",
             "winding up: the sandal arm pulled far back, body twisting, one leg lifted",
             "stepping forward, the arm whipping over the shoulder",
             "release: the arm fully extended forward, the sandal just leaving the hand with motion lines",
             "follow-through: body leaning forward, arm down across the body, satisfied face",
         ], "kaki", 1),
        ("ambil_sandal", "Ambil sandal 4 frame (transisi)", "transisi", DEPAN,
         "slowly reaching down and lifting a blue flip-flop sandal with a dark, scary look", [
             NETRAL,
             "bending down, one arm reaching toward the floor",
             "standing back up holding a blue flip-flop sandal, eyes narrowed",
             "the sandal raised beside her head, a menacing smile (hold pose)",
         ], "kaki", 1),
        ("mengaduk", "Ngaduk masakan 3 frame (loop)", "gestur", TQ,
         "stirring a cooking pot on a small stove with a ladle (same stove and pot in every frame), calm face, steam rising", [
             "the ladle at the left side of the pot",
             "the ladle at the back of the pot",
             "the ladle at the right side of the pot (loops back to frame 1)",
         ], "kaki", 2),
        ("pukul_panci", "Pukul panci 3 frame (loop)", "gestur", DEPAN,
         "banging a cooking pot with a metal ladle to wake people up, mouth open shouting", [
             "the pot held up in one hand, the ladle raised high in the other",
             "the ladle hitting the pot, a small clang burst",
             "the ladle bouncing back up (loops back to frame 2)",
         ], "kaki", 2),
    ]


def _bimo():
    return _umum("bimo", ", a slightly bouncy step because of his round belly", ", round belly bouncing") + [
        _jempol(),
        _menunjuk(),
        ("makan_lahap", "Makan lahap 4 frame (loop)", "gestur", DEPAN,
         "eating hungrily, holding a fried snack in one hand", [
             "the snack raised toward the mouth, mouth wide open",
             "biting the snack, eyes closed happily",
             "chewing with both cheeks stuffed and puffed out",
             "swallowing, a happy grin, the snack lowering (loops back to frame 1)",
         ], "kaki", 1),
        ("mind_blown", "Mind blown 5 frame", "sekali", DEPAN, "having his mind blown by a shocking fact", [
            NETRAL,
            "eyes widening, mouth dropping open",
            "both arms rising to the sides of the head, eyes bulging",
            "a cartoon smoke puff exploding from the top of his head, jaw dropped",
            "standing frozen, smoke drifting up, spiral eyes (hold pose)",
        ], "kaki", 1),
        ("joget", "Joget 6 frame (loop)", "gestur", DEPAN, "dancing happily to music", [
            "leaning left, left arm up, right arm down, right knee bent",
            "centered, both arms up, bouncing",
            "leaning right, right arm up, left arm down, left knee bent",
            "centered, both arms down, bouncing",
            "leaning left, both arms pointing up to the left",
            "leaning right, both arms pointing up to the right (loops back to frame 1)",
        ], "kaki", 2),
    ]


def _pakbos():
    return _umum("pakbos", ", a firm, upright, bossy stride", ", tie flapping behind him") + [
        _bersilang(),
        _berpikir(),
        ("menunjuk_marah", "Nunjuk marah 4 frame (transisi)", "transisi", DEPAN,
         "getting angry and pointing at someone in front of him", [
             NETRAL,
             "eyebrows lowering into an angry frown, the arm starting to rise",
             "the arm stretched forward pointing, mouth open shouting, glasses glinting",
             "holding the angry pointing pose, an anger vein on his forehead (hold pose)",
         ], "kaki", 1),
        ("senyum_ke_marah", "Senyum palsu jadi marah 4 frame", "sekali", DEPAN,
         "a fake polite smile slowly turning into fury", [
             "standing with a wide fake polite smile, eyes closed",
             "the smile stiffening, one eye opening",
             "the smile gone, eyes open with a dark stare",
             "full fury: angry eyebrows, mouth open shouting, fists clenched (hold pose)",
         ], "kaki", 2),
        ("lihat_jam", "Lihat jam tangan 3 frame (transisi)", "transisi", DEPAN,
         "impatiently checking his wristwatch", [
             NETRAL,
             "raising one arm in front of the chest, the other arm tip pulling back the sleeve",
             "looking down at a small round wristwatch on the raised arm, eyebrows lowered (hold pose)",
         ], "kaki", 2),
        _marah(),
    ]


def _adik():
    return _umum("adik", ", short quick toddler steps", ", little arms flailing, short quick toddler steps") + [
        _sedih(),
        _lompat_senang(),
        ("ngemil", "Ngemil 3 frame (loop)", "gestur", DEPAN,
         "munching snacks from a big snack bag held in one arm, crumbs on his face", [
             "one hand inside the snack bag",
             "the hand putting a snack into his open mouth",
             "chewing happily with puffed cheeks, crumbs flying (loops back to frame 1)",
         ], "kaki", 1),
        ("tantrum", "Ngamuk guling-guling 4 frame (loop)", "gestur", SAMPING,
         "throwing a tantrum lying on the floor, kicking the legs and crying loudly", [
             "lying on his back, both legs up kicking, mouth wide open crying",
             "legs down, arms flailing up, big tears flying",
             "legs up kicking again, fists pounding the floor",
             "arms flailing, tears flying (loops back to frame 1)",
         ], "kotak", 3),
    ]


def _mira():
    return _umum("mira", ", the pink dress swaying gently with each step", ", holding the hijab with one hand") + [
        _berpikir(),
        _tepuk(),
        _jempol(),
        ("menasihati", "Menasihati 4 frame (loop)", "gestur", DEPAN,
         "giving calm, wise advice with one raised finger, gentle smile, eyes closed knowingly", [
             "one arm raised with the index tip up, explaining",
             "the raised arm tilting slightly to the side, head tilted",
             "the other arm open at waist height, palm up",
             "the raised arm upright again (loops back to frame 1)",
         ], "kaki", 1),
        ("baca_buku", "Baca buku 3 frame (loop)", "gestur", DEPAN,
         "standing and reading an open book held with both hands, calm focused face", [
             "the book open, eyes on the left page",
             "eyes on the right page",
             "one hand turning a page (loops back to frame 1)",
         ], "kaki", 2),
    ]


SET = {"stiko": _stiko, "mira": _mira, "bimo": _bimo, "emak": _emak, "pakbos": _pakbos, "adik": _adik}
URUT = ["stiko", "emak", "bimo", "pakbos", "adik", "mira"]
PRIO_LABEL = {1: "WAJIB", 2: "PENTING", 3: "BONUS"}
STIKO_MULAI = 11   # Stiko sudah punya anim_01 .. anim_10


def daftar_sheet():
    """Semua sheet: dict(tokoh, nomor, slug, judul, jenis, tampak, aksi, frames, kunci, prioritas, file, folder)."""
    out = []
    for key in URUT:
        for n, (slug, judul, jenis, tampak, aksi, frames, kunci, prio) in enumerate(SET[key](), 0):
            if key == "stiko":
                nomor = STIKO_MULAI + n
                nama = f"anim_{nomor:02d}_{slug}"
            else:
                nomor = n + 1
                nama = f"anim_{key}_{nomor:02d}_{slug}"
            assert len(frames) <= 8, nama
            out.append(dict(tokoh=key, nomor=nomor, slug=slug, judul=judul, jenis=jenis, tampak=tampak,
                            aksi=aksi, frames=frames, kunci=kunci, prioritas=prio, nama=nama,
                            file=nama + ".png"))
    return out


LOCK = (
    "IMPORTANT consistency rules: draw {nama} exactly like the uploaded master and turnaround "
    "images: the same head "
    "size, face style, colors and accessories; the body, arm and leg lines are exactly as thick "
    "as the head outline (no thicker); the figure has exactly the same size in every frame; the "
    "feet of every standing frame are on the same invisible baseline; only the parts that the "
    "frame description mentions change between frames, everything else stays in the same place."
)


def build_turnaround(key, idx):
    c = D.CHARACTERS[key]
    prompt = D._join(
        f"Create a wide 16:9 character turnaround sheet of {c['nama']}: the same character drawn "
        f"four times side by side, from left to right: front view, three-quarter view facing right, "
        f"side profile facing right, and back view. All four figures are in the same neutral standing "
        f"pose, at exactly the same size and proportions, standing on the same invisible baseline and "
        f"evenly spaced.",
        D.REFERENCE_PREFIX,
        D.characters_block([key]),
        D.SAME_SIZE,
        D.STYLE,
        D.BG_WHITE,
        D.AVOID_ASSET,
    )
    return D._item(
        f"TR{idx:02d}", "turnaround", f"[WAJIB PERTAMA] Turnaround {c['nama']} (depan, 3/4, samping, belakang)",
        f"karakter_{key}_turnaround.png", "16:9", [key], prompt,
        catatan=(f"Buat ini dulu sebelum animasi {c['nama']}. Upload master {c['nama']}. "
                 f"Setelah jadi, upload master + turnaround ini sebagai referensi untuk semua animasi "
                 f"{c['nama']} di bawah. Simpan di assets_src/01_karakter/."),
        prioritas=1,
    )


def build_sheet(s, idx):
    c = D.CHARACTERS[s["tokoh"]]
    n = len(s["frames"])
    frame_lines = "\n".join(f"Frame {k}: {f}." for k, f in enumerate(s["frames"], 1))
    if s["jenis"] == "kepala":
        layout = (
            f"Create a wide 16:9 animation sheet of the stickman character {c['nama']}: {n} "
            f"head-and-shoulders close-ups of the same character, front view, arranged in one single "
            f"horizontal row from left to right, evenly spaced, all at exactly the same scale and "
            f"position. The sheet shows {s['aksi']}:"
        )
    else:
        layout = (
            f"Create a wide 16:9 animation sprite sheet of the stickman character {c['nama']}: {n} "
            f"full-body frames of the same character, {s['tampak']}, arranged in one single horizontal "
            f"row from left to right, evenly spaced, all at exactly the same scale, each frame clearly "
            f"separated by empty space. The sequence shows {s['aksi']}:"
        )
    prompt = D._join(
        layout + "\n" + frame_lines,
        D.REFERENCE_PREFIX,
        LOCK.format(nama=c["nama"]),
        D.characters_block([s["tokoh"]]),
        D.STYLE,
        "Background: plain solid pure white (#FFFFFF), no floor line, no shadows, no borders or "
        "boxes around the frames.",
        "Do not include: frame numbers, arrows, labels, text or watermark; realistic anatomy or "
        "detailed hands and feet; extra characters.",
    )
    jenis_id = {"siklus": "siklus, diulang terus", "transisi": "transisi dari berdiri; mesin bisa memutar mundur",
                "gestur": "gestur, diulang", "sekali": "sekali jalan", "kepala": "overlay wajah untuk lip-sync/kedip"}
    return D._item(
        f"AN{idx:02d}", "animasi_lengkap", f"[{PRIO_LABEL[s['prioritas']]}] {c['nama']}: {s['judul']}",
        s["file"], "16:9", [s["tokoh"]], prompt,
        catatan=(f"{jenis_id[s['jenis']]}. Upload master {c['nama']} + turnaround-nya. "
                 f"Simpan di assets_src/06_sheets/."),
        prioritas=s["prioritas"], tokoh_id=s["tokoh"], frame=n, jenis_animasi=s["jenis"], kunci=s["kunci"],
    )


def build_animasi_lengkap():
    """Satu file per tokoh: {'12_animasi_stiko': [...], ...}. Turnaround dulu, lalu sheet urut
    prioritas (wajib, penting, bonus). Nomor ID berurutan lintas tokoh supaya unik."""
    out, nt, ns = {}, 0, 0
    semua = daftar_sheet()
    for key in URUT:
        items = []
        if key != "stiko":
            nt += 1
            items.append(build_turnaround(key, nt))
        for sh in sorted((x for x in semua if x["tokoh"] == key), key=lambda x: (x["prioritas"], x["nomor"])):
            ns += 1
            items.append(build_sheet(sh, ns))
        out[f"12_animasi_{key}"] = items
    return out
