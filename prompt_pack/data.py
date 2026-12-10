"""
Sumber data paket prompt gambar Gemini untuk video Shorts animasi stickman.

Semua prompt dirakit dari potongan di file ini (gaya gambar, latar, "DNA" tokoh,
daftar pose, ekspresi, latar, props, efek, frame animasi, storyboard, thumbnail).
Mau ganti desain tokoh atau gaya? Ubah di satu tempat ini, lalu jalankan:

    python3 prompt_pack/build.py

Prompt sengaja ditulis dalam bahasa Inggris (model gambar paling patuh dengan
bahasa Inggris); judul, catatan, dan teks layar dalam bahasa Indonesia.
"""

PACK_NAME = "Stickman Shorts - Paket Prompt Gambar Gemini"
PACK_SLUG = "stickman-gemini-prompts"
PACK_VERSION = "2.1"

# ---------------------------------------------------------------------------
# Potongan gaya yang dipakai berulang (STYLE LOCK)
# ---------------------------------------------------------------------------

STYLE = (
    "Art style: clean flat 2D vector cartoon in a classic stickman animation look. "
    "Thick, uniform black outlines with rounded line ends, flat solid colors only, "
    "no shading, no gradients, no texture, no 3D. Minimalist, bold and easy to read "
    "on a small phone screen."
)

STYLE_SCENE = (
    "Art style: clean flat 2D vector cartoon in a classic stickman animation look. "
    "Characters have thick, uniform black outlines and flat solid colors. The "
    "background is made of simple, low-detail flat shapes in soft muted colors with "
    "thin outlines, so the black-line characters stand out clearly. No realistic "
    "textures, no 3D, no photographic lighting."
)

BG_WHITE = (
    "Background: plain solid pure white (#FFFFFF), no floor line, no shadow. The "
    "whole subject is visible and centered, with generous empty margin on every side."
)

BG_GREEN = (
    "Background: plain solid flat chroma-key green (#00FF00), perfectly even, no "
    "floor line, no shadow. The whole subject is visible and centered, with generous "
    "empty margin on every side, and the subject itself contains no green."
)

AVOID_ASSET = (
    "Do not include: any text, letters, numbers, captions or watermark; realistic "
    "anatomy, muscles, fingers or detailed hands and feet; extra limbs; extra "
    "characters; cast shadows."
)

AVOID_SCENE = (
    "Do not include: any text, letters, numbers, speech-bubble text, logos or "
    "watermark; realistic human anatomy, fingers or detailed hands and feet; any "
    "characters other than the ones listed."
)

CAPTION_SPACE = (
    "Keep the top fifth of the image calm and uncluttered (simple wall or sky) so "
    "captions can be added later in the video editor."
)

REFERENCE_PREFIX = (
    "Use the uploaded image as the exact character reference. Keep the same head "
    "shape and size, the same face style, the same line thickness, the same "
    "proportions and the same accessories and colors. Only change what this prompt "
    "asks for."
)

# ---------------------------------------------------------------------------
# Tokoh (DNA karakter) - jangan diubah-ubah per prompt supaya konsisten
# ---------------------------------------------------------------------------

CHARACTERS = {
    "stiko": {
        "nama": "STIKO",
        "peran": "Tokoh utama. Cowok umur 20-an, polos, mageran, tapi baik hati.",
        "ciri": "Kepala bulat putih, mata titik, syal merah (#E53935).",
        "ekspresi_dasar": "a calm, friendly small smile",
        "dna": (
            "STIKO, the main character: a classic stickman with a perfectly round "
            "white head outlined in thick black; a simple friendly face made of two "
            "small solid black oval eyes and a short curved black smile line (no nose, "
            "no ears, no hair); torso, arms and legs are single thick black lines of the "
            "same thickness as the head outline; arms and legs end in small rounded "
            "tips instead of hands and feet; the head is about one quarter of his total "
            "height; he always wears a small bright red scarf (#E53935) wrapped around "
            "his neck with one short tail. Apart from the red scarf he is only black "
            "and white."
        ),
    },
    "mira": {
        "nama": "MIRA",
        "peran": "Sahabat Stiko (cewek). Pintar, kalem, suka menasihati.",
        "ciri": "Hijab pink (#F48FB1), gaun A-line pink, bulu mata.",
        "ekspresi_dasar": "a gentle, kind smile",
        "dna": (
            "MIRA, Stiko's friend, a young woman: the same classic stickman "
            "construction as Stiko (perfectly round white head with a thick black "
            "outline, single thick black lines for torso, arms and legs, small rounded "
            "tips instead of hands and feet); two solid black oval eyes with two short "
            "eyelash strokes each and a small gentle smile; she wears a soft pink hijab "
            "(#F48FB1) drawn as a simple flat rounded shape that frames her round face "
            "and drapes over her shoulders, and a simple flat pink A-line dress shape "
            "over the line torso, with black line legs visible below the hem."
        ),
    },
    "bimo": {
        "nama": "BIMO",
        "peran": "Sohib Stiko. Doyan makan, heboh, gampang kaget.",
        "ciri": "Perut oval, topi hijau terbalik (#43A047), senyum lebar.",
        "ekspresi_dasar": "a big wide grin",
        "dna": (
            "BIMO, Stiko's best friend: the same classic stickman construction (round "
            "white head with a thick black outline, single thick black line arms and "
            "legs with rounded tips), but slightly chubby: his torso is a small round "
            "white oval belly outlined in thick black instead of a single line; two "
            "black dot eyes, a big wide grin, and a green baseball cap (#43A047) worn "
            "backwards. Apart from the green cap he is only black and white."
        ),
    },
    "emak": {
        "nama": "EMAK",
        "peran": "Ibunya Stiko. Galak tapi sayang. Senjata legendaris: sandal jepit.",
        "ciri": "Hijab & gamis ungu (#7E57C2), alis tegas, sedikit lebih pendek.",
        "ekspresi_dasar": "a strict but caring look with a small smile",
        "dna": (
            "EMAK, Stiko's mother: the same classic stickman construction (round white "
            "head with a thick black outline, black line arms with rounded tips), "
            "slightly shorter than Stiko; she wears a purple hijab (#7E57C2) drawn as a "
            "flat rounded shape framing her face and a long flat purple robe dress "
            "(gamis) shape reaching her ankles, with small black line feet below it; "
            "two black oval eyes under short, thick, slightly slanted eyebrows that make "
            "her look strict but caring, and a small mouth line."
        ),
    },
    "pakbos": {
        "nama": "PAK BOS",
        "peran": "Bos kantor / guru. Tegas, gampang darah tinggi.",
        "ciri": "Paling tinggi, kacamata bulat, kumis tebal, dasi biru dongker (#1E3A8A).",
        "ekspresi_dasar": "a serious, stern expression",
        "dna": (
            "PAK BOS, the boss/teacher character: the same classic stickman "
            "construction (round white head with a thick black outline, single thick "
            "black line body and limbs with rounded tips), but noticeably taller than "
            "Stiko; round glasses with thin black frames, a thick black mustache, three "
            "thin combed hair lines on top of his head, and a long dark navy blue "
            "necktie (#1E3A8A) hanging from his neck. Apart from the tie he is only "
            "black and white."
        ),
    },
    "adik": {
        "nama": "ADIK",
        "peran": "Adiknya Stiko. Bocil polos, iseng, tukang ngemil.",
        "ciri": "Kecil (2/3 tinggi Stiko), kepala besar, kaos kuning (#FDD835), sehelai rambut keriting.",
        "ekspresi_dasar": "a happy, innocent open-mouth smile",
        "dna": (
            "ADIK, Stiko's little brother: a small kid stickman about two-thirds of "
            "Stiko's height, with an oversized round white head outlined in thick "
            "black, big round black eyes each with a tiny white highlight dot, a small "
            "open happy mouth, one curly hair strand on top of his head, short thick "
            "black line limbs with rounded tips, and a simple flat yellow t-shirt shape "
            "(#FDD835) over the torso."
        ),
    },
}

CHARACTER_ORDER = ["stiko", "mira", "bimo", "emak", "pakbos", "adik"]


def _join(*parts):
    return "\n\n".join(p.strip() for p in parts if p and p.strip())


def characters_block(keys):
    if not keys:
        return "Characters: none in this shot. Do not draw any people or stickmen."
    if len(keys) == 1:
        return "Character: " + CHARACTERS[keys[0]]["dna"]
    lines = ["Characters (keep each design exactly as described):"]
    lines += ["- " + CHARACTERS[k]["dna"] for k in keys]
    return "\n".join(lines)


def _item(id_, kategori, judul, nama_file, rasio, tokoh, prompt, **extra):
    item = {
        "id": id_,
        "kategori": kategori,
        "judul": judul,
        "tokoh": [CHARACTERS[k]["nama"] for k in tokoh],
        "rasio": rasio,
        "nama_file": nama_file,
        "prompt": prompt,
    }
    item.update(extra)
    return item


# ---------------------------------------------------------------------------
# 01 KARAKTER
# ---------------------------------------------------------------------------

def build_karakter():
    items = []

    def master(key):
        c = CHARACTERS[key]
        return _join(
            f"Create a square 1:1 character design image: the master reference "
            f"drawing of {c['nama']}, standing upright in a neutral, relaxed, "
            f"front-facing full-body pose with the arms slightly away from the body, "
            f"looking at the viewer with {c['ekspresi_dasar']}. This drawing will be "
            f"reused as the reference for every future image, so keep the design "
            f"clean, simple and symmetrical.",
            characters_block([key]),
            STYLE,
            BG_WHITE,
            AVOID_ASSET,
        )

    n = 1
    for key in CHARACTER_ORDER:
        c = CHARACTERS[key]
        slug = key
        items.append(_item(
            f"K{n:02d}", "karakter", f"Master referensi {c['nama']} (tampak depan)",
            f"karakter_{slug}_master.png", "1:1", [key], master(key),
            catatan=c["peran"] + " Ciri: " + c["ciri"],
        ))
        n += 1
        if key == "stiko":
            prompt = _join(
                "Create a wide 16:9 character turnaround sheet of STIKO: the same "
                "character drawn four times side by side, from left to right: front "
                "view, three-quarter view facing right, side profile facing right, and "
                "back view. All four figures are in the same neutral standing pose, at "
                "exactly the same size and proportions, standing on the same invisible "
                "baseline and evenly spaced.",
                characters_block(["stiko"]),
                STYLE,
                BG_WHITE,
                AVOID_ASSET,
            )
            items.append(_item(
                f"K{n:02d}", "karakter", "Turnaround STIKO (depan, 3/4, samping, belakang)",
                "karakter_stiko_turnaround.png", "16:9", ["stiko"], prompt,
                catatan="Mau turnaround tokoh lain? Ganti paragraf 'Character:' dan nama STIKO.",
            ))
            n += 1

    lineup = _join(
        "Create a wide 16:9 cast lineup image: all six characters of the series "
        "standing side by side in one row, front view, on the same invisible baseline "
        "so their height differences are clear, evenly spaced, each in a small "
        "friendly signature pose. From left to right: PAK BOS, EMAK, STIKO, MIRA, "
        "BIMO, ADIK.",
        characters_block(["pakbos", "emak", "stiko", "mira", "bimo", "adik"]),
        STYLE,
        BG_WHITE,
        "Do not include: any text, name labels, letters, numbers or watermark; "
        "realistic anatomy or detailed hands and feet; any characters other than "
        "these six.",
    )
    items.append(_item(
        f"K{n:02d}", "karakter", "Lineup semua tokoh (perbandingan tinggi badan)",
        "karakter_lineup_semua.png", "16:9", CHARACTER_ORDER, lineup,
        catatan="Bagus untuk intro channel / banner.",
    ))
    return items


# ---------------------------------------------------------------------------
# 02 POSE (Stiko, badan penuh, latar putih)
# ---------------------------------------------------------------------------

FRONT = "seen from the front"
SIDE = "seen from the side, facing right"
TQ = "seen from a three-quarter view, facing slightly to the right"

POSES = [
    ("berdiri_santai", "Berdiri santai", FRONT,
     "standing upright and relaxed, arms hanging loosely at his sides, legs slightly apart, calm small smile."),
    ("melambai", "Melambai (halo!)", FRONT,
     "waving hello: one arm raised high and bent at the elbow, its rounded tip waving, the other arm relaxed, big happy smile."),
    ("menunjuk_samping", "Menunjuk ke samping (presentasi)", TQ,
     "presenting: body turned slightly to the right, one arm stretched straight out pointing toward the right edge of the image, confident smile, as if pointing at text or an object beside him."),
    ("menunjuk_atas", "Menunjuk ke atas", FRONT,
     "pointing straight up with one arm, the other rounded tip on his hip, excited open-mouth smile, as if pointing at a title above him."),
    ("menunjuk_penonton", "Menunjuk ke penonton", FRONT,
     "pointing straight at the viewer with one arm extended toward the camera (foreshortened), leaning forward slightly, playful grin."),
    ("berpikir", "Berpikir", TQ,
     "thinking: one arm bent with its rounded tip under his chin, the other arm across his body supporting that elbow, eyes looking up to the side, small pursed mouth."),
    ("facepalm", "Facepalm", FRONT,
     "facepalm: one arm bent with its rounded tip pressed against his face, head tilted down, shoulders slumped, the other arm hanging limp."),
    ("tangan_pinggang", "Tangan di pinggang (pede)", FRONT,
     "confident: both rounded tips on his hips, chest out, chin up, proud smile, feet planted apart."),
    ("tangan_bersilang", "Tangan bersilang (kesal)", FRONT,
     "annoyed: arms crossed over his chest, weight on one leg, eyes half-closed, flat unimpressed mouth."),
    ("angkat_bahu", "Angkat bahu (nggak tahu)", FRONT,
     "shrugging: upper arms down, forearms bent outward and up with the tips open to the sides, head slightly tilted, small awkward smile, as if saying 'I don't know'."),
    ("jalan", "Berjalan", SIDE,
     "walking calmly mid-stride, one leg forward and one back, the opposite arm swinging forward, upright posture."),
    ("lari", "Berlari kencang", SIDE,
     "running fast: body leaning strongly forward, one knee lifted high, the other leg pushing off behind, arms bent and pumping, determined face."),
    ("lompat_senang", "Melompat kegirangan", FRONT,
     "jumping for joy high in the air: both arms raised in a V, legs bent back at the knees, huge open-mouth smile, eyes closed in happiness."),
    ("duduk_kursi", "Duduk di kursi", TQ,
     "sitting on a simple wooden chair (drawn in the same flat style), back straight, rounded tips resting on his knees, calm face."),
    ("duduk_bersila", "Duduk bersila", FRONT,
     "sitting cross-legged on the floor, rounded tips resting on his knees, relaxed smile."),
    ("tidur", "Tidur telentang", SIDE,
     "lying flat on his back asleep, arms resting on his torso, eyes closed as curved lines, mouth slightly open."),
    ("tersandung", "Tersandung jatuh", SIDE,
     "tripping: caught in mid-air falling forward, one foot hooked behind him, arms flailing forward, eyes wide with surprise, mouth open."),
    ("terkapar", "Terkapar (kalah total)", SIDE,
     "collapsed face-down flat on the ground, arms and legs splayed out, completely defeated."),
    ("berlutut_sedih", "Berlutut sedih", TQ,
     "kneeling on both knees, head hanging low, arms limp, sad downturned mouth."),
    ("menangis", "Menangis", FRONT,
     "standing and crying, both rounded tips pressed to his eyes, shoulders hunched, big light blue tear drops flying sideways from his eyes."),
    ("tertawa", "Tertawa terbahak-bahak", TQ,
     "laughing hard: leaning backward, one arm holding his belly, the other arm slapping the air, mouth wide open, eyes squeezed shut, small tears of joy."),
    ("marah", "Marah (menghentak)", FRONT,
     "angry: stomping one foot, both arms straight down and stiff, body leaning forward, eyebrows slanted down, gritted teeth."),
    ("kaget", "Kaget", FRONT,
     "shocked: jumping backward with both arms thrown up, feet off the ground, eyes huge and round, mouth a wide open O."),
    ("takut", "Ketakutan", FRONT,
     "scared: cowering with knees bent and pressed together, both arms raised close to his face, trembling, wide eyes, wavy mouth."),
    ("juara", "Pose juara", FRONT,
     "victory pose: one arm raised straight up high, the other arm bent in a fist pump, big confident grin."),
    ("jempol", "Kasih jempol", FRONT,
     "giving a thumbs up toward the viewer with one arm, a cheerful wink and a smile (the only exception to the no-hands rule is one small simple rounded thumb shape)."),
    ("menyerah", "Menyerah (angkat tangan)", FRONT,
     "surrendering: both arms raised straight up on either side of his head, nervous smile, one light blue sweat drop."),
    ("mengetik_laptop", "Mengetik di laptop", SIDE,
     "sitting on a simple chair at a small desk, typing on an open laptop, focused face, back slightly hunched (chair, desk and laptop drawn in the same flat style)."),
    ("main_hp", "Main HP sambil berdiri", TQ,
     "standing and looking down at a smartphone held in front of him with both arms, completely absorbed, slightly hunched."),
    ("rebahan_hp", "Rebahan tengkurap main HP", SIDE,
     "lying on his belly on the floor, propped on his elbows, holding a smartphone in front of his face, legs bent up and crossed at the ankles, relaxed and lazy."),
    ("makan", "Makan", TQ,
     "sitting cross-legged on the floor, eating from a bowl with a spoon, happy chewing face."),
    ("minum_kopi", "Minum kopi", TQ,
     "standing and sipping from a white coffee mug held with one arm, eyes closed, calm satisfied face, a few wavy steam lines."),
    ("baca_buku", "Membaca buku", TQ,
     "standing and reading an open book held in front of him with both arms, curious expression."),
    ("pushup", "Push-up", SIDE,
     "doing a push-up, body straight as a plank, arms straight, determined face, a small sweat drop."),
    ("angkat_barbel", "Angkat barbel (berat!)", FRONT,
     "struggling to lift a heavy barbell overhead, arms shaking, knees bent, strained face, sweat drops."),
    ("menendang", "Tendangan tinggi", SIDE,
     "martial-arts high kick: one leg kicking high forward, arms in a guard position, fierce focused face, a curved motion arc behind the kicking leg."),
    ("meninju", "Meninju", SIDE,
     "powerful forward punch: one arm fully extended, the other pulled back, legs in a wide stance, intense face, short motion lines."),
    ("angkat_kardus", "Angkat kardus berat", SIDE,
     "carrying a big heavy cardboard box with both arms, leaning back, legs bent, struggling face, sweat drops."),
    ("mengendap", "Mengendap-endap", SIDE,
     "sneaking on tiptoes, body hunched, knees high, arms bent like a cartoon thief, eyes glancing sideways suspiciously."),
    ("mengintip", "Mengintip dari balik tembok", FRONT,
     "peeking out from behind the right side of a plain light grey vertical wall edge; only his head, one arm and one leg are visible; curious eyes."),
    ("berdoa", "Berdoa (menengadahkan tangan)", FRONT,
     "standing calmly with both forearms raised in front of his chest, the rounded tips facing up in a gentle Muslim dua prayer gesture, eyes closed, peaceful face."),
    ("naik_motor", "Naik motor skuter", SIDE,
     "riding a small simple light blue scooter motorbike (drawn in the same flat style, no license plate text), sitting upright, both arms on the handlebar, happy face, short motion lines behind."),
    ("menguap", "Ngantuk menguap", FRONT,
     "yawning and stretching, both arms raised and bent above his head, mouth wide open, eyes closed, sleepy."),
    ("menunggu", "Bosan menunggu", FRONT,
     "bored of waiting: leaning to one side, one arm hanging, tapping one foot, half-closed eyes, flat mouth."),
]


def build_pose():
    items = []
    for i, (slug, judul, view, detail) in enumerate(POSES, 1):
        prompt = _join(
            f"Create a square 1:1 image: a full-body illustration of the stickman "
            f"character STIKO, {view}.\nPose: {detail}",
            characters_block(["stiko"]),
            STYLE,
            BG_WHITE,
            AVOID_ASSET,
        )
        items.append(_item(
            f"P{i:02d}", "pose", judul, f"pose_{i:02d}_{slug}.png", "1:1", ["stiko"], prompt,
        ))
    return items


# ---------------------------------------------------------------------------
# 03 EKSPRESI (close-up kepala)
# ---------------------------------------------------------------------------

EXPRESSIONS = [
    ("netral", "Netral", "neutral",
     "two small black oval eyes and a short straight mouth line."),
    ("senyum", "Senyum", "a gentle smile",
     "normal oval eyes and a soft curved smile line."),
    ("senang_banget", "Senang banget", "very happy",
     "eyes closed as upward arcs, a wide open smiling mouth (a black half-circle with a small red tongue), rosy pink blush marks on the cheeks."),
    ("tertawa", "Ngakak", "laughing out loud",
     "head tilted back, eyes squeezed shut as '>' and '<' shapes, a huge open mouth, small tears of joy flying."),
    ("sedih", "Sedih", "sad",
     "eyebrows tilted up in the middle, eyes looking down, a small downturned mouth."),
    ("nangis_kejer", "Nangis kejer", "crying hard",
     "eyes squeezed shut, two waterfall streams of light blue tears pouring down, a wide open wobbly crying mouth."),
    ("marah", "Marah", "angry",
     "thick eyebrows slanted down toward the center, narrowed eyes, clenched teeth shown as a white rectangle with vertical lines."),
    ("murka", "Murka (marah besar)", "furious",
     "the whole head tinted flat red, thick slanted eyebrows, glaring eyes, a shouting square mouth, white steam puffs blowing from the top of the head."),
    ("kaget", "Kaget", "surprised",
     "eyes become large white circles with small black pupils, eyebrows raised high, a small round O mouth."),
    ("syok", "Syok berat", "extremely shocked",
     "eyes bulging out huge, jaw dropped extremely low into a long open mouth, short vertical shock lines above the head, the upper half of the face pale light blue."),
    ("bingung", "Bingung", "confused",
     "one eyebrow raised and the other lowered, eyes looking in slightly different directions, a squiggly wavy mouth line, head tilted."),
    ("curiga", "Curiga / sinis", "suspicious",
     "half-closed eyes glancing to the side, one eyebrow lowered, a flat straight mouth pushed to one side."),
    ("malu", "Malu", "shy",
     "eyes looking down to the side, pink blush ovals on both cheeks, a tiny wavy smile, head slightly lowered."),
    ("jatuh_cinta", "Jatuh cinta", "in love",
     "eyes replaced by two red hearts, a dreamy open smile, pink blush, small red hearts floating around the head."),
    ("ngantuk", "Ngantuk", "sleepy",
     "heavy half-closed eyelids, a droopy mouth with a small drop of drool, head tilting to one side."),
    ("takut", "Takut", "terrified",
     "wide shaky eyes with tiny pupils, a wavy trembling mouth, several light blue sweat drops, short vibration lines on both sides of the head."),
    ("jijik", "Jijik", "disgusted",
     "squinted eyes, one corner of the mouth pulled down, tongue sticking out, the face tinted slightly green."),
    ("sombong", "Sombong / bangga", "smug and proud",
     "eyes closed, chin raised high, a one-sided confident smirk, a small sparkle near the head."),
    ("lapar", "Lapar (ngiler)", "hungry and craving",
     "big sparkling eyes with white star highlights, an open mouth with drool dripping."),
    ("pusing", "Pusing", "dizzy",
     "both eyes are black spirals, a wobbly mouth, three small yellow stars circling above the head."),
    ("datar", "Datar / bete", "deadpan and unimpressed",
     "tiny dot eyes and a perfectly straight flat mouth line, completely expressionless."),
    ("licik", "Senyum licik", "an evil scheming grin",
     "eyebrows slanted sharply down, narrowed eyes, a very wide grin showing teeth, the top half of the face slightly darker."),
    ("semangat", "Semangat membara", "fired up and determined",
     "determined slanted eyebrows, bright eyes with white sparkle highlights, a confident clenched smile, small orange flame shapes behind the head."),
    ("tahan_tawa", "Menahan tawa", "trying not to laugh",
     "cheeks puffed out, lips pressed tightly together, eyes watering, the face tinted red."),
]


def build_ekspresi():
    items = []
    for i, (slug, judul, name_en, detail) in enumerate(EXPRESSIONS, 1):
        prompt = _join(
            f"Create a square 1:1 image: a head-and-shoulders close-up of the stickman "
            f"character STIKO facing the viewer, showing this expression: {name_en}.\n"
            f"Face details: {detail}\n"
            f"Keep the face in the same simple style: only basic shapes and lines for "
            f"the eyes, mouth and eyebrows (eyebrows only when the emotion needs them), "
            f"plus the simple cartoon symbols mentioned. The head stays perfectly round "
            f"and the same size.",
            characters_block(["stiko"]),
            STYLE,
            BG_WHITE,
            AVOID_ASSET,
        )
        items.append(_item(
            f"E{i:02d}", "ekspresi", judul, f"ekspresi_{i:02d}_{slug}.png", "1:1", ["stiko"], prompt,
        ))
    return items


# ---------------------------------------------------------------------------
# 04 BACKGROUND (vertikal 9:16, tanpa tokoh)
# ---------------------------------------------------------------------------

# (slug, judul, deskripsi, abstrak?)
BACKGROUNDS = [
    ("kamar_pagi", "Kamar tidur (pagi)",
     "a cozy young man's bedroom in the morning: a single bed with a blanket on the left, a small desk with a lamp on the right, a window with warm sunlight, a plain poster with no text on the wall", False),
    ("kamar_malam", "Kamar tidur (malam)",
     "a bedroom at night: dark blue tones, moonlight through the window, a small warm desk lamp glow, a bed with a messy blanket", False),
    ("ruang_tamu", "Ruang tamu",
     "a simple Southeast Asian family living room: a sofa, a low coffee table, a TV on a cabinet, a wall clock without numbers, a framed picture, a window with curtains", False),
    ("dapur", "Dapur rumah",
     "a simple home kitchen: a gas stove with a pot, a rice cooker on the counter, a fridge, hanging pans, a small window", False),
    ("ruang_makan_malam", "Ruang makan (malam / sahur)",
     "a family dining room at night: a wooden table with plates of rice, side dishes and a water jug, chairs, a warm hanging lamp, a window showing a dark sky with a crescent moon", False),
    ("teras_kampung", "Teras rumah kampung",
     "the front porch of a simple wooden village house in Indonesia or Malaysia: wooden walls, a door, a bench, potted plants, a few pairs of sandals by the door, warm afternoon light", False),
    ("kelas", "Ruang kelas",
     "a classroom: a big green chalkboard that is completely blank, a teacher's desk, rows of student desks and chairs, windows with daylight", False),
    ("kantor", "Kantor (kubikel)",
     "an open-plan office: a desk with a computer monitor, stacks of papers, an office chair, a potted plant, cubicle walls, cool fluorescent light", False),
    ("ruang_bos", "Ruang bos",
     "a boss's office: a large wooden desk with a leather chair, a bookshelf, a big window showing a city skyline", False),
    ("jalan_kota", "Jalan kota (siang)",
     "a city sidewalk in daytime: shops and low buildings with blank signs, a street, a lamp post, small trees, a blue sky with a few clouds", False),
    ("jalan_malam", "Jalan kota (malam)",
     "a quiet city street at night: a dark navy sky, warm yellow streetlights making pools of light on the sidewalk, buildings with a few lit windows", False),
    ("macet", "Macet di jalan raya",
     "a traffic jam on a busy road: rows of simple cars and many small scooters bumper to bumper, a hazy afternoon sky, buildings in the back (vehicles only, no visible drivers)", False),
    ("warung", "Warung makan pinggir jalan",
     "a small Indonesian roadside food stall (warung): a wooden counter, a glass food display cabinet, hanging snack packets with no text, plastic stools, a tarp roof", False),
    ("minimarket", "Minimarket",
     "inside a small convenience store: shelves with colorful generic products without labels, a cashier counter, a drinks fridge", False),
    ("taman", "Taman kota",
     "a city park: green grass, a path, a wooden bench, round trees, a sunny sky", False),
    ("desa_sawah", "Desa & sawah",
     "a peaceful countryside village: green terraced rice fields, coconut palm trees, a small hut, mountains in the distance, a bright morning sky", False),
    ("pantai", "Pantai",
     "a tropical beach: light sand, a turquoise sea, a palm tree leaning over, a few clouds, sunny", False),
    ("puncak_gunung", "Puncak gunung saat matahari terbit",
     "a mountain summit at sunrise: a rocky summit as the ground in the foreground, a sea of clouds below, a huge golden-orange sun rising on the horizon, inspiring and epic", False),
    ("masjid_senja", "Masjid saat senja (Ramadan)",
     "a mosque at sunset during Ramadan: a mosque with a dome and a minaret in the background, an orange and purple sky, hanging lanterns, a crescent moon, a quiet street in front", False),
    ("rumah_sakit", "Kamar rumah sakit",
     "a hospital room: a hospital bed with white sheets, an IV stand, a bedside table, light green walls, a window", False),
    ("gym", "Gym",
     "a simple gym: a dumbbell rack, a bench press, a treadmill, a mirror wall, a rubber floor", False),
    ("kamar_gamer", "Kamar gamer (malam)",
     "a gamer's room at night: a desk with a glowing PC and monitor, a gaming chair, purple and blue RGB light, posters with no text", False),
    ("halte", "Halte bus",
     "a bus stop on a city street: a bus shelter with a bench, a pole sign with no text, road and sidewalk, a cloudy sky", False),
    ("lorong_horor", "Lorong rumah (horor ringan)",
     "a dark, slightly creepy house hallway at night: dark blue and purple tones, a long corridor, a door slightly open at the end with light spilling out, spooky but still cartoonish and not gory", False),
    ("jendela_hujan", "Jendela saat hujan (sedih)",
     "a window seen from inside a dim room on a rainy evening: raindrops streaking down the glass, grey-blue city silhouettes outside, a small plant on the sill; the window sill is the ground line in the bottom third", False),
    ("panggung_spotlight", "Panggung gelap + spotlight",
     "a dramatic empty stage: an almost black background with a single white spotlight circle on the floor in the center", False),
    ("polos_edukasi", "Studio polos (konten edukasi)",
     "a simple clean explainer studio: a soft pastel yellow wall and a light beige floor, completely plain", False),
    ("garis_kecepatan", "Garis kecepatan (momen kaget)",
     "an anime-style reaction background: bold radial black speed lines bursting outward from the center on a bright yellow background, used for shocking or exciting moments", True),
    ("khayalan", "Latar khayalan / mimpi",
     "a dreamy imagination background: soft pastel pink, lilac and sky-blue clouds with small sparkles and stars, light and fluffy", True),
    ("ekspektasi_realita", "Split ekspektasi vs realita",
     "a split-screen background divided horizontally into two equal halves by a clean thick black line: the TOP half shows a bright, clean, beautiful bedroom full of sunshine (expectation), the BOTTOM half shows the same bedroom messy and dim with clothes and trash on the floor (reality); each half has its own floor area", True),
]

BG_STAGE = (
    "This is an empty set: no characters, no people, no animals. Straight-on, "
    "eye-level view like a theater stage; the ground or floor fills roughly the bottom "
    "third of the image and stays clear and open so characters can be placed standing "
    "on it."
)
BG_ABSTRACT = "This is an empty background: no characters, no people, no animals."
BG_STYLE = (
    "Art style: simple flat 2D vector background, soft muted colors with thin dark "
    "outlines, low detail and no clutter, so black-line stickman characters placed on "
    "top stand out clearly. No realistic textures, no 3D."
)
BG_AVOID = (
    "Do not include: any readable text, letters, numbers, signs with words, logos or "
    "watermark."
)


def build_background():
    items = []
    for i, (slug, judul, desc, abstract) in enumerate(BACKGROUNDS, 1):
        prompt = _join(
            f"Create a vertical 9:16 background illustration for a stickman animation "
            f"video: {desc}.",
            BG_ABSTRACT if abstract else BG_STAGE,
            BG_STYLE,
            BG_AVOID,
        )
        items.append(_item(
            f"B{i:02d}", "background", judul, f"bg_{i:02d}_{slug}.png", "9:16", [], prompt,
        ))
    return items


# ---------------------------------------------------------------------------
# 05 PROPS (latar putih) & EFEK (latar hijau)
# ---------------------------------------------------------------------------

PROPS = [
    ("hp", "Smartphone", "a modern smartphone seen from the front, a dark screen with a soft blue glow, slightly tilted"),
    ("laptop", "Laptop", "an open laptop seen from a three-quarter angle, a light grey body, a blank glowing screen"),
    ("kopi", "Gelas kopi", "a white coffee mug with three wavy steam lines rising"),
    ("mi_instan", "Mangkok mi instan", "a bowl of instant noodles with a fork, curly yellow noodles and a little steam"),
    ("nasi", "Piring nasi & lauk", "a plate of white rice with a fried egg and a few simple side dishes, appetizing"),
    ("gorengan", "Gorengan", "a plate of Indonesian fried snacks (gorengan): fried tofu, fried banana fritters and tempeh"),
    ("uang", "Tumpukan uang", "a thick fan of generic green paper money bills with no text, no numbers and no real currency design"),
    ("dompet_kosong", "Dompet kosong", "an open, empty brown wallet with a small grey moth flying out of it (the classic empty-wallet joke)"),
    ("sandal", "Sandal jepit (senjata Emak)", "a single blue rubber flip-flop sandal seen from above at a slight angle"),
    ("jam_weker", "Jam weker berbunyi", "a red twin-bell analog alarm clock ringing, with shaking lines around it and no numbers on its face"),
    ("tas", "Tas ransel", "a simple blue backpack"),
    ("buku", "Buku", "a closed thick book with a plain red cover and no title"),
    ("bohlam", "Bohlam ide", "a glowing yellow light bulb with short shine rays around it (the classic 'idea' symbol)"),
    ("piala", "Piala", "a shiny gold trophy cup on a small base with simple sparkles and no engraving"),
    ("bola", "Bola sepak", "a black and white soccer ball"),
    ("kardus", "Kardus", "a closed cardboard box with brown tape on top"),
    ("skuter", "Motor skuter", "a small simple light blue scooter motorbike in side view, with no license plate text"),
    ("kursi", "Kursi", "a simple wooden chair in a three-quarter view"),
    ("meja", "Meja", "a simple wooden table"),
    ("sapu", "Sapu", "a broom with a wooden handle"),
    ("senter", "Senter", "a yellow flashlight shining a cone-shaped beam of light"),
    ("kalender", "Kalender dinding", "a wall calendar page with a grid of blank squares, many of them crossed out with red X marks, with no numbers or words"),
    ("panci_sendok", "Panci & sendok sayur", "a cooking pot and a metal ladle, as used to bang loudly and wake people up"),
    ("hp_notif", "HP penuh notifikasi", "a smartphone with many red notification dots and small floating heart and chat-bubble icons popping out, with no text"),
    ("belanjaan", "Kantong belanja", "three colorful shopping bags with no logos"),
]

EFFECTS = [
    ("balon_kata", "Balon kata (kosong)", "an empty white speech bubble with a thick black outline and a short tail pointing down-left"),
    ("balon_pikiran", "Balon pikiran (kosong)", "an empty white thought bubble shaped like a cloud, with three small trailing circles toward the bottom-left"),
    ("balon_teriak", "Balon teriak (kosong)", "an empty white shout bubble with a spiky, jagged outline"),
    ("tanda_seru", "Tanda seru", "one big bold red exclamation mark"),
    ("tanda_tanya", "Tanda tanya", "one big bold yellow question mark"),
    ("tiga_tanya", "Tiga tanda tanya", "three yellow question marks of different sizes floating together (confusion)"),
    ("keringat", "Tetes keringat", "a single large light blue sweat drop with a white highlight, anime style"),
    ("urat_marah", "Simbol urat marah", "a red anime anger-vein symbol made of four curved lines forming a cross shape"),
    ("uap_marah", "Uap marah", "two white steam puffs bursting outward (anger steam)"),
    ("garis_gerak", "Garis gerak", "a set of horizontal black motion lines (speed streaks) of different lengths"),
    ("awan_debu", "Awan debu lari", "a puffy grey-beige dust cloud kicked up from running"),
    ("ledakan_pow", "Ledakan benturan (POW)", "a cartoon impact burst: a jagged yellow and orange star-shaped explosion with a red outline and nothing written inside"),
    ("bintang_pusing", "Bintang pusing", "a ring of small yellow stars and tiny birds circling, seen from a slight angle (dizzy effect)"),
    ("hati", "Hati melayang", "three red cartoon hearts of different sizes floating"),
    ("kilau", "Kilau / sparkle", "a cluster of white and yellow four-point sparkles"),
    ("zzz", "Zzz (tidur)", "three letter Z shapes of increasing size floating diagonally upward (sleep symbol), white with a black outline"),
    ("gelembung_tidur", "Gelembung ingus tidur", "a single shiny light blue sleep bubble (anime-style snot bubble), round with a white highlight"),
    ("air_mata", "Air mata", "two light blue teardrops"),
    ("petir", "Petir", "a bold yellow lightning bolt with a black outline"),
    ("konfeti", "Konfeti", "a burst of colorful confetti pieces and curly streamers"),
    ("aura_gelap", "Aura gelap", "a ring of dark purple flame-like aura, hollow in the middle (menacing aura)"),
    ("api_semangat", "Api semangat", "orange-red cartoon flames"),
    ("garis_suara", "Garis suara", "three short curved sound-wave arcs (sound effect lines)"),
    ("kepala_meledak", "Asap mind-blown", "a mushroom-shaped cartoon smoke puff explosion (mind-blown effect)"),
    ("benar_salah", "Centang & silang", "a big green check mark and a big red X mark side by side"),
    ("panah", "Panah penunjuk", "a thick bold red curved arrow pointing down-right"),
]


def build_props_efek():
    items = []
    for i, (slug, judul, desc) in enumerate(PROPS, 1):
        prompt = _join(
            f"Create a square 1:1 image of a single isolated prop for a stickman "
            f"animation: {desc}.",
            "Draw it in the same style as the stickman characters: thick uniform black "
            "outlines, flat solid colors, simple shapes, no shading, no gradients, no 3D.",
            BG_WHITE,
            "Do not include: any text, letters, numbers, brand logos, people or watermark.",
        )
        items.append(_item(
            f"PR{i:02d}", "props", judul, f"props_{i:02d}_{slug}.png", "1:1", [], prompt,
        ))
    for i, (slug, judul, desc) in enumerate(EFFECTS, 1):
        prompt = _join(
            f"Create a square 1:1 image of a single isolated cartoon effect element "
            f"for a stickman animation: {desc}.",
            "Draw it bold and simple with thick uniform black outlines and flat solid "
            "colors, no shading, no gradients, no 3D.",
            BG_GREEN,
            "Do not include: any text, letters or numbers other than the shapes "
            "described, no people, no watermark.",
        )
        items.append(_item(
            f"FX{i:02d}", "efek", judul, f"efek_{i:02d}_{slug}.png", "1:1", [], prompt,
            catatan="Latar hijau: buang pakai Chroma key / Kunci kroma di CapCut.",
        ))
    return items


# ---------------------------------------------------------------------------
# 06 FRAME ANIMASI (sprite sheet 16:9)
# ---------------------------------------------------------------------------

# (slug, judul, mode, aksi, [frame...])  mode: "body" = badan penuh, "head" = kepala
ANIMATIONS = [
    ("jalan", "Siklus jalan 8 frame", "body", "a smooth walk cycle, side view facing right", [
        "right leg forward touching the ground, left leg back, left arm forward",
        "body slightly lower, weight on the right leg",
        "left leg passing beside the right leg, arms close to the body",
        "body slightly higher, rising on the right leg",
        "left leg forward touching the ground, right leg back, right arm forward",
        "body slightly lower, weight on the left leg",
        "right leg passing beside the left leg, arms close to the body",
        "body slightly higher, rising on the left leg",
    ]),
    ("lari", "Siklus lari 6 frame", "body", "a fast run cycle, side view facing right, body leaning forward", [
        "right leg reaching forward, left leg pushing off behind",
        "right foot landing under the body, knees bent",
        "body pushing up and forward, left knee driving forward",
        "both feet off the ground, left leg reaching forward",
        "left foot landing under the body, knees bent",
        "body pushing up, right knee driving forward",
    ]),
    ("lompat", "Lompat 5 frame", "body", "a jump, side view facing right", [
        "crouching down low, arms swung back, preparing",
        "launching upward, legs straightening, arms swinging up",
        "at the peak in mid-air, legs tucked, arms up, happy",
        "falling down, legs reaching toward the ground",
        "landing in a squat, knees bent, arms out for balance",
    ]),
    ("melambai", "Melambai 4 frame", "body", "a friendly wave, front view", [
        "standing, arm down by his side, smiling",
        "arm raised up, the forearm tilted to the left",
        "arm raised up, the forearm tilted to the right",
        "arm raised up, the forearm tilted to the left again",
    ]),
    ("bicara_gestur", "Gestur saat bicara 4 frame", "body", "talking and explaining to the viewer with gestures, front view, mouth open in each frame", [
        "one arm raised with the forearm open to the side, explaining",
        "both arms spread wide open, enthusiastic",
        "pointing forward at the viewer with one arm",
        "both arms down, calm, small smile",
    ]),
    ("tinju", "Tinju 4 frame", "body", "a punch, side view facing right", [
        "fighting guard stance, both arms up",
        "winding up, punching arm pulled back, body twisting",
        "punching arm fully extended forward, with short motion lines",
        "recovering back toward the guard stance",
    ]),
    ("jatuh", "Terpeleset jatuh 5 frame", "body", "slipping and falling on his back, side view facing right", [
        "walking normally, then one foot slipping forward",
        "both feet flying up, arms flailing, shocked face",
        "body horizontal in mid-air",
        "hitting the ground on his back, a small impact burst",
        "lying flat on the ground, dizzy",
    ]),
    ("duduk", "Duduk ke kursi 4 frame", "body", "sitting down on a simple wooden chair, side view facing right (the same chair in every frame)", [
        "standing in front of the chair",
        "knees bending, leaning slightly forward",
        "lowering toward the seat",
        "seated comfortably on the chair",
    ]),
    ("mulut", "Bentuk mulut lip-sync 6 frame", "head", "a lip-sync mouth chart: the same head close-up repeated six times, eyes unchanged, only the mouth shape changes", [
        "mouth closed, a flat line (for M, B, P sounds)",
        "mouth slightly open, a small relaxed opening (rest position)",
        "mouth wide open, a tall oval (for A sounds)",
        "mouth a small round circle (for O and U sounds)",
        "mouth a wide open smile (for E and I sounds)",
        "mouth a small flat opening with the upper edge pressed down (for F and V sounds)",
    ]),
    ("kedip", "Kedip mata 3 frame", "head", "an eye blink: the same head close-up repeated three times", [
        "eyes fully open",
        "eyes half closed",
        "eyes fully closed as short curved lines",
    ]),
]


def build_animasi():
    items = []
    for i, (slug, judul, mode, aksi, frames) in enumerate(ANIMATIONS, 1):
        n = len(frames)
        if mode == "body":
            layout = (
                f"Create a wide 16:9 animation sprite sheet of the stickman character "
                f"STIKO: {n} full-body frames of the same character arranged in one "
                f"single horizontal row from left to right, evenly spaced, all at "
                f"exactly the same scale, all standing on the same invisible baseline, "
                f"each frame clearly separated by empty space. The sequence shows {aksi}:"
            )
        else:
            layout = (
                f"Create a wide 16:9 animation sheet of the stickman character STIKO: "
                f"{n} head-and-shoulders close-ups of the same character arranged in one "
                f"single horizontal row from left to right, evenly spaced, all at exactly "
                f"the same scale and position. The sheet shows {aksi}:"
            )
        frame_lines = "\n".join(f"Frame {k}: {f}." for k, f in enumerate(frames, 1))
        prompt = _join(
            layout + "\n" + frame_lines,
            characters_block(["stiko"]),
            STYLE,
            "Background: plain solid pure white (#FFFFFF), no floor line, no shadows, "
            "no borders or boxes around the frames.",
            "Do not include: frame numbers, arrows, labels, text or watermark; "
            "realistic anatomy or detailed hands and feet; extra characters.",
        )
        items.append(_item(
            f"A{i:02d}", "animasi", judul, f"anim_{i:02d}_{slug}.png", "16:9", ["stiko"], prompt,
            catatan="Potong tiap frame di editor, lalu tampilkan bergantian (±0,08-0,12 detik per frame).",
        ))
    return items


# ---------------------------------------------------------------------------
# 07 STORYBOARD (cerita siap pakai, 1 adegan = 1 gambar 9:16)
# ---------------------------------------------------------------------------

def scene(teks, durasi, tokoh, setting, kamera, aksi, efek):
    return dict(teks=teks, durasi=durasi, tokoh=tokoh, setting=setting,
                kamera=kamera, aksi=aksi, efek=efek)


STORIES = [
    {
        "id": "S1", "slug": "alarm_pagi",
        "judul": "Alarm Pagi: Ekspektasi vs Realita",
        "genre": "Komedi relatable",
        "sinopsis": "Stiko janji bangun subuh dan jadi produktif. Realitanya... jam 9.",
        "scenes": [
            scene("Malam ini aku janji: besok bangun jam 5, olahraga, jadi orang produktif!", 4, ["stiko"],
                  "a cozy bedroom at night, dark blue tones, moonlight through the window",
                  "medium shot",
                  "STIKO sits up in bed holding a smartphone, setting an alarm with a determined face and one raised fist; the phone screen lights his face with a soft blue glow.",
                  "a few small white motivation sparkles around him"),
            scene("05.00", 2, [],
                  "the same dark bedroom in the early morning",
                  "extreme close-up on the bedside table",
                  "a red twin-bell analog alarm clock with no numbers on its face, its hands pointing to five o'clock, ringing violently on the bedside table.",
                  "strong shaking lines and sound-wave arcs around the clock"),
            scene("5 menit lagi...", 3, ["stiko"],
                  "the same dark bedroom",
                  "close-up on the bed and the bedside table",
                  "STIKO is buried under a thick blanket with only one arm sticking out, slamming the alarm clock's snooze button without opening his eyes; his sleepy, drooling face peeks out from the blanket.",
                  "a small impact burst where his arm hits the clock"),
            scene("...dan tiba-tiba sudah jam 9.", 3, ["stiko"],
                  "the same bedroom flooded with bright late-morning sunlight",
                  "medium shot",
                  "STIKO bolts upright in bed in total panic, eyes bulging, jaw dropped, staring at the alarm clock whose hands now point to nine o'clock.",
                  "vertical shock lines above his head, sweat drops flying"),
            scene("TELAAAT!!!", 3, ["stiko"],
                  "a residential street in front of a simple house, bright daytime",
                  "wide side-view shot",
                  "STIKO sprints out of the house at full speed with a slice of toast in his mouth and a backpack flying behind him, his body leaning far forward.",
                  "long horizontal motion lines and a puffy dust cloud behind his feet"),
            scene("Besok deh. Pasti bisa.", 3, ["stiko"],
                  "the same bedroom at night again, dark blue tones",
                  "medium shot",
                  "STIKO lies relaxed on his bed scrolling his phone with a smug, lazy smile as if nothing happened; the alarm clock sits on the table beside him.",
                  "none, calm ending"),
        ],
    },
    {
        "id": "S2", "slug": "sandal_emak",
        "judul": "Kekuatan Sandal Emak",
        "genre": "Komedi keluarga",
        "sinopsis": "Disuruh beli garam, Stiko bilang 'bentar'. Emak punya cara sendiri.",
        "scenes": [
            scene("Hari libur. Rebahan adalah prioritas.", 3, ["stiko"],
                  "a simple Southeast Asian family living room in the afternoon with a sofa, a TV and a wall clock without numbers",
                  "wide shot",
                  "STIKO lies lazily on the sofa with his legs up on the armrest, scrolling his smartphone with a blissful face.",
                  "a few tiny floating hearts above the phone"),
            scene("STIKOOO! Beliin garam di warung!", 3, ["emak"],
                  "the doorway between the kitchen and the living room",
                  "medium shot",
                  "EMAK stands in the kitchen doorway holding a cooking ladle in one arm, calling out loudly with her other arm raised beside her mouth.",
                  "sound-wave arcs coming from her mouth"),
            scene("Iya Mak, bentaaar...", 3, ["stiko"],
                  "the same living room",
                  "medium close-up",
                  "STIKO, still lying on the sofa staring at his phone, lazily waves one arm in the air without looking up; half-closed bored eyes.",
                  "none"),
            scene("(10 menit kemudian)", 3, ["emak"],
                  "the kitchen doorway, now darker and dramatic",
                  "dramatic low-angle close-up",
                  "EMAK's eyes glow red as she slowly raises a blue flip-flop sandal like a legendary weapon; her expression is calm but terrifying.",
                  "a dark purple aura flickering around her and a small glint of light on the sandal"),
            scene("", 2, [],
                  "the living room",
                  "dynamic tilted shot",
                  "a blue flip-flop sandal flies spinning through the air across the living room like a missile toward the sofa.",
                  "a curved motion trail behind the sandal and speed lines"),
            scene("PLAK!", 2, ["stiko"],
                  "the living room sofa",
                  "close-up",
                  "the flip-flop sandal smacks STIKO right on the head; his eyes turn into spirals and the phone pops out of his grip.",
                  "a yellow impact burst at the hit point, small stars and birds circling above his head"),
            scene("SIAP, MAK!", 3, ["stiko"],
                  "a village street in front of the house leading to a small roadside food stall (warung)",
                  "wide side-view shot",
                  "STIKO sprints toward the warung holding a green paper money bill, a red bump on his head, with a terrified but obedient face.",
                  "motion lines and a dust cloud"),
            scene("Akurasi Emak: 100%.", 3, ["emak"],
                  "the front porch of the house",
                  "medium shot",
                  "EMAK stands at the door with her arms crossed and a proud, satisfied smile, the flip-flop sandal back on her foot.",
                  "a small sparkle near her head"),
        ],
    },
    {
        "id": "S3", "slug": "jatuh_bangkit",
        "judul": "Jatuh 7 Kali, Bangkit 8 Kali",
        "genre": "Motivasi",
        "sinopsis": "Perjalanan Stiko mendaki gunung: jatuh, kehujanan, bangkit, sampai puncak.",
        "scenes": [
            scene("Semua orang mau sampai puncak...", 3, ["stiko"],
                  "the foot of a tall, steep mountain path at dawn, the summit far away",
                  "wide shot from behind",
                  "STIKO stands small at the bottom of the path looking up at the distant summit, his red scarf moving in the wind.",
                  "none"),
            scene("...tapi nggak semua siap jatuh.", 3, ["stiko"],
                  "a rocky, steep mountain slope",
                  "medium side shot",
                  "STIKO slips while climbing and tumbles backward down the slope, arms flailing.",
                  "small falling rocks, a dust cloud, motion lines"),
            scene("Gagal. Lagi. Dan lagi.", 3, ["stiko"],
                  "the bottom of the slope in heavy rain, dark grey-blue colors",
                  "medium shot",
                  "STIKO lies on the wet ground on his back, exhausted and sad, rain falling on him.",
                  "diagonal rain streaks and small splashes"),
            scene("Tapi dia memilih untuk bangun.", 3, ["stiko"],
                  "the same rainy spot",
                  "close-up",
                  "STIKO pushes himself up from the ground with one arm, his face now determined with slanted eyebrows, rain dripping off his head.",
                  "rain streaks and a faint light starting to break through the clouds"),
            scene("Selangkah demi selangkah.", 3, ["stiko"],
                  "the steep mountain path with the clouds parting and beams of sunlight",
                  "wide side shot",
                  "STIKO climbs again step by step, sweat drops flying, scarf blowing, with a focused face.",
                  "sweat drops and sun rays"),
            scene("Jatuh 7 kali, bangkit 8 kali.", 4, ["stiko"],
                  "the mountain summit at sunrise, a sea of clouds below and a huge golden sun",
                  "wide epic shot",
                  "STIKO stands on the summit with both arms raised in victory, his red scarf flowing in the wind, silhouetted against the giant rising sun.",
                  "golden light rays and a few sparkles"),
        ],
    },
    {
        "id": "S4", "slug": "gajian",
        "judul": "Gajian: Tanggal 1 vs Tanggal 25",
        "genre": "Komedi relatable (keuangan)",
        "sinopsis": "Dari sultan di awal bulan sampai mode bertahan hidup di akhir bulan.",
        "scenes": [
            scene("Tanggal 1: GAJIAN!", 3, ["stiko"],
                  "a city sidewalk in front of an office building on a sunny day",
                  "wide shot",
                  "STIKO struts out of the office wearing cool black sunglasses, fanning a thick stack of green paper money bills, super confident.",
                  "golden sparkles and a few floating money bills"),
            scene("Tanggal 2: self reward dulu lah.", 3, ["stiko"],
                  "a bright shopping mall corridor with shops that have blank signs",
                  "medium shot",
                  "STIKO walks happily carrying many colorful shopping bags on both arms and an iced coffee cup.",
                  "small hearts and sparkles"),
            scene("Tanggal 5: traktir semua!", 3, ["stiko", "bimo"],
                  "a cozy restaurant with a table full of food",
                  "medium shot",
                  "STIKO and BIMO sit at a table piled high with plates of food; STIKO proudly points at the food while BIMO eats happily with his cheeks stuffed.",
                  "sparkles"),
            scene("Tanggal 15: lho, kok tinggal segini?", 3, ["stiko"],
                  "STIKO's bedroom in the evening",
                  "close-up",
                  "STIKO holds his open wallet and looks inside with a worried face; only one small coin is left.",
                  "a big sweat drop and a small question mark"),
            scene("Tanggal 25: mode bertahan hidup.", 3, ["stiko"],
                  "a dim, small bedroom at night lit by a single bulb",
                  "medium shot",
                  "STIKO sits on the floor eating plain instant noodles straight from a small pot with a sad face; an empty wallet lies open beside him with a small moth flying out.",
                  "a dark gloomy cloud above his head"),
            scene("Tinggal 5 hari lagi... bertahanlah.", 4, ["stiko"],
                  "the same dim bedroom",
                  "medium shot",
                  "STIKO stands in front of a wall calendar whose blank squares are mostly crossed out with red X marks, crying waterfall tears while holding a marker.",
                  "light blue tears"),
        ],
    },
    {
        "id": "S5", "slug": "main_hp_subuh",
        "judul": "Main HP Sampai Subuh",
        "genre": "Komedi relatable",
        "sinopsis": "'Scroll bentar' yang berakhir ketiduran di kantor depan Pak Bos.",
        "scenes": [
            scene("Jam 10 malam: scroll bentar aja ah.", 3, ["stiko"],
                  "a bedroom at night",
                  "medium shot",
                  "STIKO lies in bed under a blanket holding his phone, relaxed and smiling; the room is lit only by the phone glow.",
                  "a soft blue glow"),
            scene("Jam 1 pagi: satu video lagi...", 3, ["stiko"],
                  "the same dark bedroom",
                  "close-up on his face",
                  "STIKO's face is lit by the phone screen, eyes wide open and fixed on the screen, with a hypnotized grin.",
                  "spiral hypnosis swirls in his eyes"),
            scene("Jam 4 pagi: ...", 3, ["stiko"],
                  "the messy dark bedroom with empty snack wrappers without text around the bed",
                  "medium shot",
                  "STIKO is still scrolling with red bloodshot eyes, dark circles under his eyes and a twitching smile.",
                  "small zigzag stress marks around his head"),
            scene("Ayam berkokok. Oh tidak.", 3, ["stiko"],
                  "the bedroom window showing a bright dawn sky and a rooster crowing on the fence outside",
                  "medium shot",
                  "STIKO turns to the window in shock as the morning light hits his face, the phone slipping from his grip.",
                  "sound arcs from the rooster and shock lines around STIKO"),
            scene("Di kantor...", 3, ["stiko", "pakbos"],
                  "an open-plan office",
                  "medium shot",
                  "STIKO is fast asleep with his face on the desk next to his computer, drooling; PAK BOS stands right behind him with arms crossed and an angry face.",
                  "a light blue sleep bubble from STIKO's nose; an anger-vein symbol and steam puffs above PAK BOS"),
            scene("Pelajaran: HP juga butuh tidur. Kamu juga.", 3, ["stiko", "pakbos"],
                  "the same office",
                  "medium close-up",
                  "STIKO jolts awake in panic, sitting bolt upright with huge eyes, while PAK BOS leans in close with a fake polite smile.",
                  "big sweat drops and shock lines"),
        ],
    },
    {
        "id": "S6", "slug": "edukasi_template",
        "judul": "Template Edukasi: Stiko Menjelaskan",
        "genre": "Edukasi / fakta (template, isi sendiri topiknya)",
        "sinopsis": "Format konten fakta: hook - penjelasan - reaksi - ajakan follow. Ganti bagian [ ... ].",
        "scenes": [
            scene("Kamu tahu nggak, [FAKTA MENARIK]?", 3, ["stiko"],
                  "an anime-style reaction background with radial black speed lines on bright yellow",
                  "close-up",
                  "STIKO points straight at the viewer with one arm, leaning toward the camera with a surprised, curious face.",
                  "radial speed lines"),
            scene("Jadi gini...", 4, ["stiko"],
                  "a clean explainer studio with a soft pastel yellow wall and a light beige floor",
                  "medium wide shot",
                  "STIKO stands next to a large, completely blank white presentation board on a stand, pointing at it with one arm while explaining with a friendly smile.",
                  "none"),
            scene("[PENJELASAN 1]", 4, ["stiko"],
                  "the same explainer studio",
                  "medium shot",
                  "STIKO stands beside [TOPIC OBJECT - replace with your object, e.g. a giant glass of water], gesturing toward it with an open arm, explaining enthusiastically.",
                  "small sparkles around the object"),
            scene("[PENJELASAN 2]", 4, ["stiko"],
                  "the same explainer studio",
                  "medium shot",
                  "STIKO has a bright idea: a glowing yellow light bulb appears above his head, his eyes shining, one arm raised.",
                  "glow rays around the light bulb"),
            scene("Hah?! Serius?!", 3, ["bimo", "stiko"],
                  "the same explainer studio",
                  "medium shot",
                  "BIMO is mind-blown: a cartoon smoke puff explodes from the top of his head, eyes bulging, jaw dropped, while STIKO stands beside him nodding with a proud smile.",
                  "a smoke puff explosion and small stars"),
            scene("Follow buat fakta lainnya!", 3, ["stiko", "bimo"],
                  "the same explainer studio",
                  "medium shot",
                  "STIKO and BIMO wave at the viewer together, STIKO giving a thumbs up, both smiling.",
                  "colorful confetti"),
        ],
    },
    {
        "id": "S7", "slug": "sahur_kesiangan",
        "judul": "Sahur Kesiangan",
        "genre": "Komedi Ramadan",
        "sinopsis": "Emak sudah masak dan membangunkan, tapi Stiko baru sadar pas imsak.",
        "scenes": [
            scene("Jam 3 pagi, bulan Ramadan.", 3, ["emak"],
                  "a home kitchen at night lit by a warm lamp, a window showing a dark sky with a crescent moon",
                  "medium shot",
                  "EMAK cooks at the stove, stirring a pot with steam rising, with a calm, focused face.",
                  "steam lines"),
            scene("SAHUR! SAHUR!", 3, ["emak"],
                  "a dim house hallway outside a closed bedroom door",
                  "medium shot",
                  "EMAK bangs a cooking pot with a metal ladle in front of the bedroom door.",
                  "big sound-wave arcs and small impact bursts around the pot"),
            scene("Zzz...", 3, ["stiko", "adik"],
                  "a dark bedroom at night",
                  "medium shot",
                  "STIKO and ADIK sleep deeply in the same bed hugging pillows, ADIK's foot resting on STIKO's face, both drooling.",
                  "light blue sleep bubbles from their noses"),
            scene("Mode zombie: ON", 3, ["stiko"],
                  "a family dining room at night with a table of rice, side dishes and a water jug",
                  "medium shot",
                  "STIKO walks to the dining table like a sleepwalking zombie, eyes closed, arms stretched forward, slouching.",
                  "small floating sleep bubbles"),
            scene("...", 3, ["stiko", "emak"],
                  "the same dining room",
                  "medium shot",
                  "STIKO has fallen asleep sitting at the table with his face planted in his plate of rice, while EMAK stands beside him doing a facepalm.",
                  "a sleep bubble"),
            scene("IMSAK!!!", 3, ["stiko", "emak", "adik"],
                  "the same dining room; through the window the sky is turning dawn blue and a mosque silhouette is visible",
                  "medium shot",
                  "STIKO frantically gulps a huge glass of water with bulging eyes while EMAK and ADIK laugh at him.",
                  "sweat drops, motion lines around the glass, sound arcs coming from the distant mosque"),
        ],
    },
    {
        "id": "S8", "slug": "suara_di_dapur",
        "judul": "Suara di Dapur",
        "genre": "Horor-komedi",
        "sinopsis": "Tengah malam ada bayangan monster di dapur. Ternyata cuma Adik ngemil.",
        "scenes": [
            scene("Jam 2 pagi. Ada suara dari dapur...", 3, ["stiko"],
                  "a dark bedroom at night in dark blue tones",
                  "medium shot",
                  "STIKO sits up in bed clutching his blanket, eyes wide with fear, looking toward the open bedroom door.",
                  "small sound-wave arcs coming through the door, light blue sweat drops"),
            scene("Siapa di sana...?", 3, ["stiko"],
                  "a dark house hallway at night in dark blue and purple, light spilling from a door at the end",
                  "wide shot",
                  "STIKO sneaks down the hallway on tiptoe, trembling, holding a flashlight in one arm and a broom like a weapon in the other.",
                  "a flashlight beam cone and trembling lines"),
            scene("!!!", 3, [],
                  "the kitchen wall at night",
                  "medium shot",
                  "a huge, scary, cartoonish monster-like shadow with spiky shapes and long arms is cast on the kitchen wall by a light from below; we cannot see who is making it.",
                  "dramatic lighting in dark purple tones"),
            scene("AAAAAA!!!", 2, ["stiko"],
                  "the kitchen doorway",
                  "close-up",
                  "STIKO screams in pure terror, jumping backward, eyes bulging, the flashlight and broom flying out of his grip.",
                  "shock lines and flying sweat drops"),
            scene("Ternyata...", 3, ["adik"],
                  "the kitchen at night, lit only by the light of an open fridge",
                  "medium shot",
                  "the reveal: ADIK stands on a small stool in front of the open fridge holding a big snack bag and munching, crumbs on his face, looking back with an innocent face; the fridge light behind him explains the giant shadow.",
                  "a soft white glow from the fridge"),
            scene("Ya udah, bagi dua.", 3, ["stiko", "adik"],
                  "the same kitchen in front of the open fridge",
                  "medium shot",
                  "STIKO and ADIK sit side by side on the kitchen floor in front of the open fridge, sharing snacks and smiling happily.",
                  "small hearts and a cozy glow"),
        ],
    },
]


def build_storyboard():
    items = []
    for story in STORIES:
        for k, sc in enumerate(story["scenes"], 1):
            prompt = _join(
                "Create a vertical 9:16 image: one scene from a short stickman "
                "animation video.\n"
                f"Scene: {sc['aksi']}\n"
                f"Setting: {sc['setting']}.\n"
                f"Camera: {sc['kamera']}.\n"
                f"Effects: {sc['efek']}.",
                characters_block(sc["tokoh"]),
                STYLE_SCENE,
                CAPTION_SPACE,
                AVOID_SCENE,
            )
            items.append(_item(
                f"{story['id']}-{k:02d}", "storyboard",
                f"{story['judul']} - adegan {k}",
                f"{story['id'].lower()}_{story['slug']}_{k:02d}.png", "9:16", sc["tokoh"], prompt,
                cerita_id=story["id"], cerita_judul=story["judul"], adegan_ke=k,
                teks_layar=sc["teks"], durasi_detik=sc["durasi"],
            ))
    return items


# ---------------------------------------------------------------------------
# 08 THUMBNAIL / COVER (9:16)
# ---------------------------------------------------------------------------

THUMBNAILS = [
    ("syok", "Wajah syok (universal)", ["stiko"],
     "an extreme close-up of STIKO's face in total shock, eyes bulging, jaw dropped, in front of bold radial yellow and black speed lines on a red background"),
    ("versus", "Versus: senang vs sedih", ["stiko"],
     "a diagonal split: on the upper-left blue side STIKO is happy, fanning money and wearing sunglasses; on the lower-right red side the same STIKO cries holding an empty wallet with a moth flying out; a bold yellow lightning-bolt divider between the two sides"),
    ("emak_sandal", "Emak & sandal legendaris", ["emak", "stiko"],
     "EMAK in the foreground with glowing red eyes and a dark purple aura, holding up a blue flip-flop sandal like a weapon; in the background a small terrified STIKO with sweat drops flying"),
    ("motivasi", "Motivasi (puncak gunung)", ["stiko"],
     "STIKO standing on a mountain summit in a victory pose with his red scarf flowing, silhouetted against a giant golden sunrise with strong light rays"),
    ("misteri", "Misteri / horor", ["stiko"],
     "a dark blue night scene: STIKO trembling with a flashlight, looking at a huge spiky monster shadow on the wall, with two glowing yellow question marks"),
    ("edukasi", "Edukasi / fakta", ["stiko"],
     "STIKO pointing excitedly at a giant glowing yellow light bulb next to him on a bright yellow background with soft radial rays, with an amazed face"),
]


def build_thumbnail():
    items = []
    for i, (slug, judul, tokoh, konsep) in enumerate(THUMBNAILS, 1):
        prompt = _join(
            f"Create a vertical 9:16 eye-catching cover image (thumbnail) for a "
            f"stickman animation short video: {konsep}.",
            "Bold, high-contrast, saturated flat colors and big simple shapes that read "
            "well even at a tiny size. Leave the top third of the image as a clean, "
            "simple flat-colored area with nothing important in it, reserved for a big "
            "title that will be added later in the editor.",
            characters_block(tokoh),
            STYLE,
            "Do not include: any text, letters, numbers, logos or watermark; realistic "
            "anatomy or detailed hands and feet; any characters other than the ones listed.",
        )
        items.append(_item(
            f"T{i:02d}", "thumbnail", judul, f"thumb_{i:02d}_{slug}.png", "9:16", tokoh, prompt,
        ))
    return items


# ---------------------------------------------------------------------------
# 09 PROMPT PERBAIKAN (dipakai di chat yang sama, setelah gambar jadi)
# ---------------------------------------------------------------------------

FIXES = [
    ("Ganti pose saja",
     "Keep the character, style and background exactly the same. Only change the pose to: [WRITE THE NEW POSE]."),
    ("Ganti ekspresi saja",
     "Keep everything exactly the same. Only change the facial expression to: [WRITE THE EXPRESSION], using the same simple face style (simple eyes and a line mouth)."),
    ("Karakter melenceng dari referensi",
     "The character no longer matches the reference. Redraw him to match the uploaded reference image exactly: same round head size, same face style, same line thickness, same proportions and the same accessories and colors. Keep the pose and the scene."),
    ("Hapus teks / huruf aneh",
     "Remove all text, letters and numbers from the image. Keep everything else identical."),
    ("Ganti latar jadi putih polos",
     "Replace the background with plain solid pure white (#FFFFFF), with no shadow and no floor. Do not change the character at all."),
    ("Ganti latar jadi hijau (chroma key)",
     "Replace the background with plain solid flat chroma-key green (#00FF00), perfectly even, with no shadow. Do not change the subject at all."),
    ("Garis kurang tebal / kurang 'stickman'",
     "Make all black outlines thicker and perfectly uniform, with rounded line ends, like a classic stickman animation. Keep the colors flat with no shading."),
    ("Ada jari / tangan / kaki terlalu detail",
     "Remove the fingers and detailed hands and feet. Every arm and leg must end in a simple small rounded tip. Keep everything else the same."),
    ("Jadi terlalu realistis / 3D",
     "Redraw this in a flat 2D vector cartoon style: flat solid colors, thick black outlines, no shading, no gradients, no 3D, no realistic textures."),
    ("Ubah ke vertikal 9:16 (perluas gambar)",
     "Extend this image to a vertical 9:16 format by continuing the background upward and downward in the same style. Do not change or move the characters."),
    ("Latar terlalu ramai",
     "Simplify the background: fewer objects, less detail, softer muted colors, so the characters stand out more. Keep the characters exactly the same."),
    ("Kamera lebih dekat",
     "Same scene, same characters and style, but move the camera closer: a medium close-up from the chest up of [CHARACTER NAME]."),
    ("Adegan berikutnya (kontinuitas)",
     "Continue the same story in the same style, with the same characters and the same location. Next moment: [DESCRIBE WHAT HAPPENS NEXT]. Vertical 9:16."),
    ("Ada tokoh tambahan yang tidak diminta",
     "Remove the extra characters that were not requested. Only [CHARACTER NAMES] should be in the image. Keep everything else the same."),
    ("Hanya karakternya saja",
     "Show only the character on a plain solid pure white background. Remove all background objects, furniture and effects."),
]
FIX_FLIP_NOTE = (
    "Mau tokoh menghadap ke kiri? Jangan suruh Gemini - cukup Flip/Balik horizontal di "
    "editor (CapCut), hasilnya 100% konsisten."
)


# ---------------------------------------------------------------------------
# 10 TAMBAHAN v1.1 (hasil cek aset: pose tokoh pendukung + pose cerita + A04 v2)
# ---------------------------------------------------------------------------

# (tokoh, slug, judul, sudut, detail pose)
EXTRA_POSES = [
    # EMAK
    ("emak", "memanggil_sendok", "Emak memanggil sambil pegang sendok sayur", FRONT,
     "calling out loudly: one hand cupped beside her open mouth, the other hand holding a big soup ladle, eyebrows raised."),
    ("emak", "angkat_sandal", "Emak angkat sandal (aura galak)", TQ,
     "raising a flip-flop sandal high above her head in one hand, the other hand on her hip, furious narrowed eyes, a dark purple angry aura glowing around her whole body."),
    ("emak", "tangan_bersilang_puas", "Emak tangan bersilang, puas", FRONT,
     "arms crossed over her chest, chin raised, eyes half closed with a satisfied smug smile."),
    ("emak", "facepalm", "Emak facepalm", FRONT,
     "one hand covering her face, head tilted down, sighing, the other arm hanging loosely."),
    ("emak", "tertawa", "Emak tertawa", FRONT,
     "laughing heartily, one hand covering her mouth, eyes closed as happy arcs, body leaning back slightly."),
    ("emak", "pukul_panci", "Emak memukul panci (bangunin)", FRONT,
     "banging a small cooking pot held in one hand with a metal spoon in the other hand, mouth wide open shouting, determined eyes."),
    ("emak", "mengaduk_masak", "Emak memasak (mengaduk)", SIDE,
     "cooking: holding a cooking pot at waist height with one hand and stirring it with a long wooden spoon in the other, calm content face, a little steam rising from the pot."),
    # BIMO
    ("bimo", "makan_pipi_penuh", "Bimo makan, pipi penuh", FRONT,
     "eating greedily: both cheeks stuffed full and round, a fried snack held in each hand, happy squinting eyes."),
    ("bimo", "mind_blown", "Bimo takjub (mind-blown)", FRONT,
     "amazed: both hands on the sides of his head, eyes wide open, mouth a big open O, small burst lines around his head."),
    ("bimo", "melambai", "Bimo melambai", FRONT,
     "waving hello with one arm raised high, big open grin."),
    ("bimo", "jempol", "Bimo dua jempol", FRONT,
     "giving two thumbs up with both arms forward, wide grin, one eye winking."),
    ("bimo", "kaget", "Bimo kaget", FRONT,
     "jumping back in shock: both arms raised, eyes huge, mouth a big O, his cap popping slightly up off his head."),
    # PAK BOS
    ("pakbos", "bersilang_marah", "Pak Bos tangan bersilang, marah", FRONT,
     "arms crossed, deep frown, eyebrows angled down, mustache bristling, tapping one foot."),
    ("pakbos", "senyum_palsu", "Pak Bos senyum palsu", TQ,
     "leaning forward slightly with a fake wide smile, hands clasped together in front of his chest, eyes not smiling."),
    ("pakbos", "menunjuk_marah", "Pak Bos menunjuk sambil marah", TQ,
     "pointing forward angrily with one arm fully extended, face tinted red, mouth open shouting, a small anger vein mark on his forehead."),
    ("pakbos", "berdiri_tegas", "Pak Bos berdiri tegas", FRONT,
     "standing straight and stiff with both hands behind his back, serious face, chin up."),
    # ADIK
    ("adik", "tidur", "Adik tidur", SIDE,
     "sleeping lying on his side on the floor, hugging a small pillow, mouth open, a little drool, peaceful closed eyes."),
    ("adik", "berdiri_bangku_ngemil", "Adik berdiri di bangku ambil camilan", TQ,
     "standing on tiptoes on a small wooden stool, one arm reaching up high, the other hand already holding a bag of chips, mischievous grin."),
    ("adik", "duduk_ngemil", "Adik duduk ngemil", FRONT,
     "sitting cross-legged on the floor eating chips from a bag on his lap, cheeks full, a few crumbs around him, happy eyes."),
    ("adik", "tertawa", "Adik tertawa", FRONT,
     "laughing loudly, both hands holding his belly, eyes squeezed shut, mouth wide open."),
    # MIRA
    ("mira", "melambai", "Mira melambai", FRONT,
     "waving hello with one arm raised, gentle warm smile."),
    ("mira", "menasihati", "Mira menasihati", TQ,
     "giving advice: one arm raised with its rounded tip pointing up as if making a point, the other hand on her hip, calm wise expression with eyebrows slightly raised."),
    ("mira", "pegang_buku", "Mira memegang buku", FRONT,
     "holding an open book in front of her chest with both hands, looking at the viewer with a soft smile."),
    # STIKO (pose yang dibutuhkan cerita S1-S8)
    ("stiko", "tidur_selimut", "Stiko tidur berselimut, tangan keluar", SIDE,
     "sleeping on his back under a simple blue blanket, only his head and one arm sticking out of the blanket, mouth open snoring, eyes closed."),
    ("stiko", "bangun_panik", "Stiko bangun panik", FRONT,
     "sitting bolt upright on the floor in panic, the blue blanket sliding off his legs, eyes huge, mouth open screaming, hands on his cheeks."),
    ("stiko", "lari_roti_tas", "Stiko lari bawa roti + tas", SIDE,
     "running fast to the right, a slice of toast held in his mouth, a backpack hanging from one shoulder, panicked eyes, arms pumping."),
    ("stiko", "jalan_zombie", "Stiko jalan zombie (ngantuk)", TQ,
     "walking like a zombie: both arms stretched forward, half-closed tired eyes, slumped shoulders, dragging his feet."),
    ("stiko", "tidur_meja", "Stiko tidur di meja", SIDE,
     "asleep sitting on a simple chair, his head resting on his folded arms on a small desk in front of him, a little drool."),
    ("stiko", "memanjat", "Stiko memanjat tangga", TQ,
     "climbing a short wooden ladder, one hand gripping a higher rung, one knee raised, determined face."),
    ("stiko", "bangkit", "Stiko bangkit dari tanah", TQ,
     "getting back up from the ground: one knee on the floor, one hand pushing on the other knee, looking up with a determined face."),
    ("stiko", "minum_panik", "Stiko minum air panik (kepedesan)", FRONT,
     "gulping water from a big glass in panic, face tinted red, eyes watering, small sweat drops, as if he just ate something very spicy."),
    ("stiko", "kacamata_kipas_uang", "Stiko pakai kacamata hitam, kipas uang", TQ,
     "wearing black sunglasses, fanning himself with a fan of plain green paper money (no numbers, no text) in one hand, smug grin, leaning back."),
    ("stiko", "bawa_belanjaan", "Stiko bawa belanjaan", FRONT,
     "walking while carrying several colorful shopping bags in both hands, arms pulled down by the weight, tired but proud face."),
    ("stiko", "mengendap_senter_sapu", "Stiko mengendap bawa senter + sapu", TQ,
     "sneaking on tiptoes, holding a flashlight in one hand and a broom raised like a weapon in the other, scared but brave face."),
]

SAME_SIZE = (
    "Keep exactly the same head size, body proportions, line thickness and colors as "
    "the uploaded master image of this character."
)

A04_V2_LOCK = (
    "IMPORTANT style match: draw him exactly like the uploaded STIKO master: the body, "
    "arm and leg lines are exactly as thick as the head outline (no thicker), the head "
    "outline is not heavier than in the master, and the red scarf is wrapped around the "
    "neck with ONE short end hanging down (not a bib, not a cape). Only the waving arm "
    "changes between frames; "
    "the head, body, legs and scarf stay in exactly the same place in every frame."
)


def extra_pose_entries():
    """EXTRA_POSES + nama file: Stiko lanjut nomor pose (45, 46, ...), tokoh lain pose_<tokoh>_NN_<slug>."""
    out, count, stiko_no = [], {}, len(POSES)
    for key, slug, judul, view, detail in EXTRA_POSES:
        if key == "stiko":
            stiko_no += 1
            nama_file = f"pose_{stiko_no:02d}_{slug}.png"
        else:
            count[key] = count.get(key, 0) + 1
            nama_file = f"pose_{key}_{count[key]:02d}_{slug}.png"
        out.append((key, slug, judul, view, detail, nama_file))
    return out


def build_tambahan():
    items = []
    for n, (key, slug, judul, view, detail, nama_file) in enumerate(extra_pose_entries(), 1):
        c = CHARACTERS[key]
        prompt = _join(
            f"Create a square 1:1 image: a full-body illustration of the stickman "
            f"character {c['nama']}, {view}.\nPose: {detail}",
            characters_block([key]),
            SAME_SIZE,
            STYLE,
            BG_WHITE,
            AVOID_ASSET,
        )
        items.append(_item(
            f"X{n:02d}", "pose_tambahan", judul, nama_file, "1:1", [key], prompt,
            catatan=f"Upload master {c['nama']} dulu. Hasilnya taruh di assets_src/02_pose/.",
        ))
    # A04 v2: melambai, gaya garis disamakan dengan master
    i, (slug, judul, mode, aksi, frames) = next(
        (i, a) for i, a in enumerate(ANIMATIONS, 1) if a[0] == "melambai")
    frame_lines = "\n".join(f"Frame {k}: {f}." for k, f in enumerate(frames, 1))
    prompt = _join(
        f"Create a wide 16:9 animation sprite sheet of the stickman character STIKO: "
        f"{len(frames)} full-body frames of the same character arranged in one single "
        f"horizontal row from left to right, evenly spaced, all at exactly the same "
        f"scale, all standing on the same invisible baseline, each frame clearly "
        f"separated by empty space. The sequence shows {aksi}:\n" + frame_lines,
        A04_V2_LOCK,
        characters_block(["stiko"]),
        STYLE,
        "Background: plain solid pure white (#FFFFFF), no floor line, no shadows, "
        "no borders or boxes around the frames.",
        "Do not include: frame numbers, arrows, labels, text or watermark; "
        "realistic anatomy or detailed hands and feet; extra characters.",
    )
    items.append(_item(
        f"A{i:02d}B", "animasi", judul + " (v2, gaya garis disamakan)", f"anim_{i:02d}_{slug}.png",
        "16:9", ["stiko"], prompt,
        catatan="Pengganti A04 yang garisnya tebal. Upload master STIKO dulu.",
    ))
    return items


# ---------------------------------------------------------------------------
# 11 TAMBAHAN v1.2 — hasil cek cerita S1-S8 terhadap aset (yang belum ada prompt-nya)
# ---------------------------------------------------------------------------

# (jenis, slug, judul, deskripsi, untuk cerita)
EXTRA_V12 = [
    ("background", "jalur_gunung", "Jalur pendakian gunung (curam)",
     "a mountain hiking trail at dawn: in the foreground a wide, flat rocky ledge, behind it a "
     "steep rocky slope with a winding path rising toward a distant summit, grey rocks and small "
     "tufts of grass, soft orange and blue sky", "S3"),
    ("background", "mall", "Lorong mal",
     "a bright, clean shopping mall corridor: a row of shop fronts with blank signboards without "
     "text, glass windows, a shiny light floor, potted plants and soft ceiling lights", "S4"),
    ("background", "restoran", "Restoran keluarga",
     "a cozy family restaurant interior: wooden tables and chairs, warm hanging lamps, a serving "
     "counter in the back, a framed picture without text on the wall", "S4"),
    ("background", "lorong_rumah", "Lorong rumah depan pintu kamar (malam, tidak seram)",
     "a simple house hallway at night lit by one warm ceiling lamp: a closed wooden bedroom door "
     "on the right, a plain wall, a small shoe rack; calm and homely, not scary", "S7"),
    ("props", "papan_presentasi", "Papan presentasi kosong",
     "a large, completely blank white presentation board (whiteboard) with a thin grey frame, "
     "standing on a simple three-legged easel, nothing written on it", "S6"),
    ("efek", "bayangan_monster", "Bayangan monster (siluet)",
     "a huge, spooky but cartoonish monster-like shadow silhouette in solid very dark purple: "
     "a round head with messy spiky hair shapes, two long thin arms raised high with clawed "
     "fingers, flat silhouette with no inner details and no outline", "S8"),
]
V12_NUM = {"background": 31, "props": 26, "efek": 27}


def _tambahan(daftar, num, awalan, catatan):
    """Prompt latar/props/efek tambahan. daftar: (jenis, slug, judul, deskripsi, info)."""
    items, nomor = [], dict(num)
    for n, (jenis, slug, judul, desc, info) in enumerate(daftar, 1):
        i = nomor[jenis]
        nomor[jenis] += 1
        if jenis == "background":
            prompt = _join(
                f"Create a vertical 9:16 background illustration for a stickman animation video: {desc}.",
                BG_STAGE, BG_STYLE, BG_AVOID)
            file, rasio, folder = f"bg_{i:02d}_{slug}.png", "9:16", "assets/backgrounds/"
        elif jenis == "props":
            prompt = _join(
                f"Create a square 1:1 image of a single isolated prop for a stickman animation: {desc}.",
                "Draw it in the same style as the stickman characters: thick uniform black "
                "outlines, flat solid colors, simple shapes, no shading, no gradients, no 3D.",
                BG_WHITE,
                "Do not include: any text, letters, numbers, brand logos, people or watermark.")
            file, rasio, folder = f"props_{i:02d}_{slug}.png", "1:1", "assets_src/05_props/"
        else:
            prompt = _join(
                f"Create a square 1:1 image of a single isolated cartoon effect element for a "
                f"stickman animation: {desc}.",
                "Keep it bold and simple, flat solid color, no gradients, no 3D.",
                BG_GREEN,
                "Do not include: any text, letters or numbers, no people, no watermark.")
            file, rasio, folder = f"efek_{i:02d}_{slug}.png", "1:1", "assets_src/05_efek/"
        items.append(_item(f"{awalan}{n:02d}", jenis, judul, file, rasio, [], prompt,
                           catatan=catatan(info, folder)))
    return items


def build_tambahan_v12():
    return _tambahan(EXTRA_V12, V12_NUM, "Y", lambda cerita, folder: f"Untuk cerita {cerita}. Simpan di {folder}")


# ---------------------------------------------------------------------------
# 13 IKON EDUKASI v1.3 — props & efek untuk konten edukasi / psikologi / keuangan
# (penjelasan butuh benda yang bisa "ditunjuk" narator, bukan cuma tokoh ngomong)
# ---------------------------------------------------------------------------

# (jenis, slug, judul, deskripsi, prioritas)
EXTRA_V13 = [
    # --- otak & kebiasaan ---
    ("props", "otak", "Otak", "a cute pink cartoon brain with soft curvy folds, seen from the side", "WAJIB"),
    ("props", "otak_dopamin", "Otak kena dopamin",
     "a pink cartoon brain glowing happily, with small yellow sparkles and tiny lightning sparks popping "
     "out of its top", "WAJIB"),
    ("props", "mesin_slot", "Mesin slot",
     "a classic red slot machine with a lever on the right side and three windows showing cherries, a "
     "bell and a star, with no numbers or words anywhere", "PENTING"),
    ("props", "magnet", "Magnet",
     "a red horseshoe magnet with silver tips and three short curved attraction lines at the tips", "PENTING"),
    ("props", "kail_hp", "Kail pancing umpan HP",
     "a curved silver fishing hook on a thin line, with a small smartphone hanging on the hook as bait", "PENTING"),
    ("props", "kaca_pembesar", "Kaca pembesar",
     "a magnifying glass with a black handle and a light blue shiny lens", "WAJIB"),
    # --- produktivitas & waktu ---
    ("props", "baterai_penuh", "Baterai penuh",
     "a horizontal battery icon fully filled with bright green bars, with no numbers", "WAJIB"),
    ("props", "baterai_habis", "Baterai habis",
     "a horizontal battery icon almost empty, with only one thin red bar at the left end, with no numbers",
     "WAJIB"),
    ("props", "jam_pasir", "Jam pasir",
     "an hourglass with a wooden frame and yellow sand flowing from the top half to the bottom half", "WAJIB"),
    ("props", "target", "Papan target",
     "a round red-and-white archery target board with an arrow stuck in the center", "PENTING"),
    ("props", "gembok", "Gembok", "a closed golden padlock", "BONUS"),
    ("props", "lonceng_notif", "Lonceng notifikasi",
     "a yellow notification bell ringing, with short shaking lines and a plain red dot badge on its top "
     "right, with no number in the dot", "PENTING"),
    # --- keuangan ---
    ("props", "grafik_naik", "Grafik naik",
     "a small white chart board showing a thick green zigzag line going up to the right with a green "
     "arrow head, with no numbers, no labels and no grid text", "WAJIB"),
    ("props", "grafik_turun", "Grafik turun",
     "a small white chart board showing a thick red zigzag line going down to the right with a red "
     "arrow head, with no numbers, no labels and no grid text", "WAJIB"),
    ("props", "celengan", "Celengan babi",
     "a pink ceramic piggy bank seen from the side, with a coin slot on its back", "WAJIB"),
    ("props", "koin", "Tumpukan koin",
     "a short stack of plain shiny gold coins with one coin leaning against it, with no symbols or numbers "
     "on the coins", "WAJIB"),
    ("props", "kartu_kredit", "Kartu kredit",
     "a generic blue bank card seen at a slight angle, with a small gold chip and nothing printed on it "
     "(no numbers, no names, no logos)", "WAJIB"),
    ("props", "kalkulator", "Kalkulator",
     "a simple grey calculator with a blank light green display and plain blank buttons (no numbers or "
     "symbols on the buttons)", "PENTING"),
    ("props", "struk_panjang", "Struk belanja panjang",
     "a very long white shopping receipt curling and unrolling down onto the floor, covered in thin grey "
     "lines instead of text", "PENTING"),
    ("props", "troli_belanja", "Troli belanja penuh",
     "a shopping cart overflowing with colorful boxes and bags with no logos", "PENTING"),
    ("props", "tagihan", "Tumpukan tagihan",
     "a messy stack of paper bills and envelopes, the top paper covered in thin grey lines instead of "
     "text with a big red circle stamp mark that has nothing written inside", "PENTING"),
    ("props", "hadiah", "Kotak hadiah", "a gift box wrapped in blue paper with a red ribbon and a bow", "BONUS"),
    ("props", "rumah", "Rumah kecil",
     "a small simple cartoon house with a red roof, a door, two windows and a chimney", "BONUS"),
    # --- efek layar ---
    ("efek", "panah_naik", "Panah tren naik",
     "a big bold green zigzag arrow shooting upward to the top right, with a dark green outline", "WAJIB"),
    ("efek", "panah_turun", "Panah tren turun",
     "a big bold red zigzag arrow crashing downward to the bottom right, with a dark red outline", "WAJIB"),
    ("efek", "uang_terbang", "Uang terbang",
     "three plain green paper money bills with small white feathered wings flying away, with no text or "
     "numbers on the bills", "WAJIB"),
    ("efek", "tanda_larangan", "Tanda larangan",
     "a thick red prohibition sign: a red ring with one red diagonal bar, completely empty inside", "WAJIB"),
    ("efek", "lingkaran_sorot", "Lingkaran sorot (coretan)",
     "a hand-drawn red marker circle, a loose oval stroke that overlaps itself at the end, empty inside, "
     "like a teacher circling something", "PENTING"),
    ("efek", "garis_fokus", "Garis fokus manga",
     "black manga-style speed lines radiating inward from all four edges toward the center, leaving a big "
     "empty round area in the middle, filling the whole square", "PENTING"),
    ("efek", "hujan_koin", "Hujan koin",
     "many plain shiny gold coins falling from above at different angles, with small sparkles, no symbols "
     "on the coins", "BONUS"),
]
V13_NUM = {"background": 35, "props": 27, "efek": 28}


def build_ikon_v13():
    items = _tambahan(EXTRA_V13, V13_NUM, "Z", lambda prio, folder: f"Ikon edukasi. Simpan di {folder}")
    angka = {"WAJIB": 1, "PENTING": 2, "BONUS": 3}
    for it, row in zip(items, EXTRA_V13):
        it["judul"] = f"[{row[4]}] {it['judul']}"
        it["prioritas"] = angka[row[4]]
    return items


def tambahan_semua():
    """Semua latar/props/efek tambahan (v1.2 + v1.3): (jenis, slug, judul, nomor). Dipakai manifest."""
    out = []
    for daftar, num in ((EXTRA_V12, V12_NUM), (EXTRA_V13, V13_NUM)):
        nomor = dict(num)
        for jenis, slug, judul, _desc, _info in daftar:
            i = nomor[jenis]
            nomor[jenis] += 1
            out.append((jenis, slug, judul, i))
    return out


def build_all():
    return {
        "01_karakter": build_karakter(),
        "02_pose": build_pose(),
        "03_ekspresi": build_ekspresi(),
        "04_background": build_background(),
        "05_props_efek": build_props_efek(),
        "06_frame_animasi": build_animasi(),
        "07_storyboard": build_storyboard(),
        "08_thumbnail": build_thumbnail(),
        "10_tambahan": build_tambahan(),
        "11_tambahan_v12": build_tambahan_v12(),
        **__import__("data_animasi").build_animasi_lengkap(),
        "13_ikon_edukasi": build_ikon_v13(),
    }
