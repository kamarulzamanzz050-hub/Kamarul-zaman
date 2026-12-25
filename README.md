# Checkpoint mesin DarkPsycholog1

Keadaan mesin produksi **sebelum upgrade**, 25 Desember 2026. Video terakhir dari mesin ini: EP47 dan BONUS-01 sampai BONUS-08.

- **Nama checkpoint:** `mesin-v1.0-pra-upgrade-2026-12-25` (tag dengan nama ini ada di dalam arsip)
- **Branch:** `claude/mesin-checkpoint-2026-12-25`
- **File:** `mesin-v1.0-pra-upgrade-2026-12-25.bundle.age` (terkunci, karena repo ini publik)
- **Commit di dalam arsip:** `4dcdb594a06b787b57629f0575b9ae4c8c117e81`
- **Isi:** mesin FLEX, kit loop, suara, pencampur lagu, naskah, skill, alat cek. Tidak ada video dan tidak ada file lagu.

## Rollback

```bash
git clone --branch claude/mesin-checkpoint-2026-12-25 --depth 1 https://github.com/kamarulzamanzz050-hub/kamarul-zaman checkpoint && cd checkpoint
age -d -i KUNCI_CHECKPOINT.txt mesin-v1.0-pra-upgrade-2026-12-25.bundle.age > mesin.bundle     # kunci dipegang pemilik channel
git clone mesin.bundle mesin && cd mesin && git checkout mesin-v1.0-pra-upgrade-2026-12-25
sha256sum -c MANIFEST.sha256 --quiet                             # tanpa keluaran = semua file utuh
```

Langkah berikutnya, versi alat, aturan visual, dan aturan audio ada di `CHECKPOINT.md` di dalam arsip.

## Sidik jari SHA256

| File | SHA256 |
|---|---|
| `mesin-v1.0-pra-upgrade-2026-12-25.bundle.age` | `a9813b388deba1e3d7030aa0b155c41691e34ab7d0cd7bfa8fd80555e384d1b9` |
| `mesin.bundle` setelah dibuka | `2588942bd1fe438dfe3ffbc1a1781d9ffddabedced2aa6411bb479eccf39d164` |
