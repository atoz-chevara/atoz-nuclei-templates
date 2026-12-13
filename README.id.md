<p align="center">
  <a href="https://github.com/atoz-chevara/atoz-nuclei-templates/blob/main/README.md">🇺🇸 English</a> |
  <a href="https://github.com/atoz-chevara/atoz-nuclei-templates/blob/main/README.id.md">🇮🇩 Bahasa Indonesia</a>
</p>

# atoz-nuclei-templates

[![Validate templates](https://github.com/atoz-chevara/atoz-nuclei-templates/actions/workflows/validate.yml/badge.svg)](https://github.com/atoz-chevara/atoz-nuclei-templates/actions/workflows/validate.yml)

Template [Nuclei](https://github.com/projectdiscovery/nuclei) buatan sendiri, ditulis saat melakukan pengujian
keamanan berizin dan riset CVE. Setiap template di sini divalidasi terhadap build rentan yang nyata atau lab
yang dibuat khusus — bukan hanya lolos cek sintaks.

Dibuat dan dirawat oleh **atoz-chevara**.

## Isi (3 template + 1 harness)

| ID | CVE | Severity | Yang dideteksi | Validasi |
|----|-----|----------|----------------|----------|
| [`CVE-2026-42031-lowspec`](templates/cves/2026/CVE-2026-42031-lowspec.yaml) | CVE-2026-42031 | high | SQL injection tanpa autentikasi pada CKAN `datastore_search_sql` (PostgreSQL `ts_rewrite`), kutip ter-encode agar aman WAF, toleran latensi | match pada CKAN 2.7.4 di belakang nginx |
| [`asis-ci3-sqli-auth-bypass`](templates/cves/2024/asis-ci3-sqli-auth-bypass.yaml) | CVE-2024-45622 | critical | ASIS (Aplikasi Sistem Sekolah) 3.0.0–3.2.0 — bypass autentikasi lewat SQL injection di `/asispanel/login/cek` | match pada lab ASIS 3.2.0 |
| [`asis-ci3-sqli-auth-bypass-flow`](templates/cves/2024/asis-ci3-sqli-auth-bypass-flow.yaml) | CVE-2024-45622 | critical | Varian multi-langkah: fingerprint halaman login → injeksi → pastikan redirect dashboard → muat `/asispanel/home` | match pada lab ASIS 3.2.0 (rentan), tidak match pada build patched |

Harness ASIS yang dipakai untuk validasi ada di [`scripts/lab_asis.py`](scripts/lab_asis.py).

## Struktur repositori

```
atoz-nuclei-templates/
├── templates/
│   └── cves/
│       ├── 2024/                      # CVE-2024-45622 (ASIS)
│       └── 2026/                      # CVE-2026-42031 (CKAN)
├── scripts/lab_asis.py                # lab ASIS sekali pakai (build rentan + patched)
├── docs/VERIFICATION.md               # catatan validasi, sha256 per berkas
└── .github/workflows/validate.yml     # CI: nuclei -validate -t templates/ setiap push
```

## Cara pakai

```bash
# satu template
nuclei -u https://target.example -t templates/cves/2026/CVE-2026-42031-lowspec.yaml

# semua template di repositori ini
nuclei -u https://target.example -t templates/ -severity high,critical

# portal lambat (template CKAN sudah membawa anotasi @timeout)
nuclei -u https://target.example -t templates/ -timeout 45 -retries 1
```

Contoh output:

```
[CVE-2026-42031-lowspec] [http] [high] https://target.example/api/action/datastore_search_sql?sql=...
```

## Catatan untuk template CKAN

Template upstream ProjectDiscovery (`http/cves/2026/CVE-2026-42031.yaml`) mengirim payload SQL dengan
**kutip tunggal mentah** di path permintaan. Pada portal CKAN yang dilindungi nginx/WAF dengan aturan menolak
`'` mentah di URI, permintaan kedua dijawab `403` dan template melaporkan **tidak match** padahal instansnya
rentan (false negative).

Varian ini meng-encode kutip menjadi `%27`: SQL tetap identik setelah di-decode, tetapi permintaan bisa sampai
ke CKAN. Timeout per permintaan juga dinaikkan untuk portal yang lambat.

Pekerjaan upstream terkait:

- issue: https://github.com/projectdiscovery/nuclei-templates/issues/18424
- pull request: https://github.com/projectdiscovery/nuclei-templates/pull/18425

## Validasi & CI

Lokal:

```bash
nuclei -validate -t templates/
```

CI (`.github/workflows/validate.yml`) mengunduh rilis nuclei terbaru, menjalankan perintah yang sama pada setiap
push dan pull request, lalu menggagalkan build bila ada template tidak valid. Jadwal mingguan dipakai untuk
mendeteksi perubahan parser di upstream.

## Catatan RAM / runtime

Template di sini hanya HTTP dan ringan; bisa dijalankan dari VPS kecil atau container lab. Harness ASIS
menjalankan dua container PHP/MySQL — jalankan pada host dengan setidaknya ~1 GB RAM kosong.

## Disclaimer

Dipublikasikan hanya untuk **pengujian keamanan berizin, latihan CTF/lab, dan responsible disclosure**.
Menjalankan template ini terhadap sistem yang bukan milik antum atau tanpa izin tertulis bisa melanggar hukum.
Pembuat tidak bertanggung jawab atas penyalahgunaan.

## Lisensi

MIT — lihat [LICENSE](LICENSE).
