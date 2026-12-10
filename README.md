<div align="center">

<img width="1200" height="475" alt="GHBanner" src="https://github.com/user-attachments/assets/0aa67016-6eaf-458a-adb2-6e31a0763ed6" />

  <h1>Built with AI Studio</h2>

  <p>The fastest path from prompt to production with Gemini.</p>

  <a href="https://aistudio.google.com/apps">Start building</a>

</div>

---

# Mesin Video Shorts Animasi Stickman

## Tahap 1 — Paket prompt gambar Gemini ✅

**Download:** [`output/stickman-gemini-prompts.zip`](output/stickman-gemini-prompts.zip)

223 prompt gambar siap copy-paste (+15 prompt perbaikan) untuk Gemini:
6 tokoh original (Stiko, Mira, Bimo, Emak, Pak Bos, Adik), 44 pose, 24 ekspresi,
30 latar 9:16, 25 props, 26 efek, 10 sprite sheet animasi, 8 cerita storyboard
(50 adegan), dan 6 thumbnail. Mulai dari `00_MULAI_DISINI.txt` di dalam ZIP.

Semua prompt dirakit dari satu sumber data, `prompt_pack/data.py`. Kalau ingin
mengubah tokoh, gaya, atau cerita, edit file itu lalu bangun ulang paketnya:

```bash
python3 prompt_pack/build.py
```

Hasilnya ada di `output/stickman-gemini-prompts/` (file `.txt`, `prompts.json`,
`prompts.csv`) dan `output/stickman-gemini-prompts.zip`.
