# Verification record

Environment used for validation:

- Kali Linux (nuclei v3.11.1, nuclei-templates v10.5.4)
- `nuclei -validate` on all files in `templates/` → *All templates validated successfully*

## Template hashes

| File | sha256 |
|---|---|
| `templates/cves/2026/CVE-2026-42031-lowspec.yaml` | `70065ef8d0bd7c730a2f9f49038b8b16dbd2315ceb65802cef6bbf96816e45a5` |
| `templates/cves/2024/asis-ci3-sqli-auth-bypass.yaml` | `fd9d39602c207c21a6933fc3a1923bbecd2b1ce92418f07cb91893b16de85818` |
| `templates/cves/2024/asis-ci3-sqli-auth-bypass-flow.yaml` | `4ed75b98739bc046df04bbd847ef549bb4bee2201fd3e6cbe5f903292fa25f2c` |
| `scripts/lab_asis.py` | `6d028f2ceca37407424af5661dac0402d1c2b97dd5f5c06a08fb46ae9b297ed3` |

## CVE-2026-42031 — CKAN DataStore SQL injection

Target class: CKAN 2.7.4 portal behind nginx (authorized engagement; hostname withheld).

| Check | Result |
|---|---|
| `status_show` fingerprint (step 1) | `200`, contains `ckan_version` |
| payload with **literal** quotes in URI | `403` on 5/5 attempts (`Server: nginx`, `text/html`) |
| payload with `%27` encoding | `200` on 5/5 attempts, body `{"success": true, "result": {"records": [{"ts_rewrite": "'<db>'"}]}}` |
| template run (this variant) | `[CVE-2026-42031-lowspec] [http] [high]` match |
| negative control (SQL search disabled) | `403`/`409`, no match |

The upstream template at the time of writing used the literal-quote form and therefore produced a false
negative on this class of host. Reported upstream: issue #18424, PR #18425.

## CVE-2024-45622 — ASIS CodeIgniter 3 authentication bypass

Lab: ASIS-equivalent PHP/MySQL build (`scripts/lab_asis.py`), vulnerable and patched variants.

| Check | Vulnerable build | Patched build |
|---|---|---|
| `asis-ci3-sqli-auth-bypass` | match | no match |
| `asis-ci3-sqli-auth-bypass-flow` | match (redirect to `/asispanel/home` observed) | no match |

Reproduction used `username=admin'#` with a random password; the vulnerable build comments out the
password comparison and returns an authenticated session.

## How to re-verify

```bash
nuclei -validate -t templates/

# CKAN (authorized target only)
nuclei -u https://target.example -t templates/cves/2026/CVE-2026-42031-lowspec.yaml -timeout 45

# ASIS lab
python3 scripts/lab_asis.py --up
nuclei -u http://127.0.0.1:8110 -t templates/cves/2024/ -timeout 20
python3 scripts/lab_asis.py --down
```
