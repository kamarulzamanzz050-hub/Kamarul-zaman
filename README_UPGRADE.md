# Mesin v2 (upgrade 25 Des 2026)

`mesin-v2-upgrade.bundle.age` berisi semua commit setelah checkpoint `mesin-v1.0-pra-upgrade-2026-12-25` (terenkripsi, kunci yang sama).

Cara memulihkan:

1. Pulihkan checkpoint seperti di README.md.
2. `age -d -i KUNCI_CHECKPOINT.txt -o up.bundle mesin-v2-upgrade.bundle.age`
3. Di folder mesin: `git fetch /path/up.bundle upgrade:upgrade && git checkout upgrade`

Commit terakhir di dalamnya: `521dfeeb0a818d9f8c454b4ac33b8078917e4973`
Kembali ke versi lama: `git checkout mesin-v1.0-pra-upgrade-2026-12-25`
