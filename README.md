<p align="center">
  <a href="https://github.com/atoz-chevara/atoz-nuclei-templates/blob/main/README.md">🇺🇸 English</a> |
  <a href="https://github.com/atoz-chevara/atoz-nuclei-templates/blob/main/README.id.md">🇮🇩 Bahasa Indonesia</a>
</p>

# atoz-nuclei-templates

[![Validate templates](https://github.com/atoz-chevara/atoz-nuclei-templates/actions/workflows/validate.yml/badge.svg)](https://github.com/atoz-chevara/atoz-nuclei-templates/actions/workflows/validate.yml)

Custom [Nuclei](https://github.com/projectdiscovery/nuclei) templates written while doing authorized security
testing and CVE research. Every template here was validated against a real vulnerable build or a purpose-built
lab — not just syntax-checked.

Created and maintained by **atoz-chevara**.

## Contents (3 templates + 1 harness)

| ID | CVE | Severity | What it detects | Validation |
|----|-----|----------|-----------------|------------|
| [`CVE-2026-42031-lowspec`](templates/cves/2026/CVE-2026-42031-lowspec.yaml) | CVE-2026-42031 | high | CKAN `datastore_search_sql` unauthenticated SQL injection (PostgreSQL `ts_rewrite`), WAF-safe path encoding, latency-tolerant | matched on CKAN 2.7.4 behind nginx |
| [`asis-ci3-sqli-auth-bypass`](templates/cves/2024/asis-ci3-sqli-auth-bypass.yaml) | CVE-2024-45622 | critical | ASIS (Aplikasi Sistem Sekolah) 3.0.0–3.2.0 — SQL injection authentication bypass at `/asispanel/login/cek` | matched on ASIS 3.2.0 lab |
| [`asis-ci3-sqli-auth-bypass-flow`](templates/cves/2024/asis-ci3-sqli-auth-bypass-flow.yaml) | CVE-2024-45622 | critical | Multi-step variant: fingerprint login page → inject → confirm dashboard redirect → load `/asispanel/home` | matched on ASIS 3.2.0 lab (vulnerable), no match on patched build |

The ASIS harness used for validation lives in [`scripts/lab_asis.py`](scripts/lab_asis.py).

## Repository structure

```
atoz-nuclei-templates/
├── templates/
│   └── cves/
│       ├── 2024/                      # CVE-2024-45622 (ASIS)
│       └── 2026/                      # CVE-2026-42031 (CKAN)
├── scripts/lab_asis.py                # throwaway ASIS lab (vulnerable + patched builds)
├── docs/VERIFICATION.md               # validation notes, per-file sha256
└── .github/workflows/validate.yml     # CI: nuclei -validate -t templates/ on every push
```

## Usage

```bash
# single template
nuclei -u https://target.example -t templates/cves/2026/CVE-2026-42031-lowspec.yaml

# everything in this repository
nuclei -u https://target.example -t templates/ -severity high,critical

# slow portals (the CKAN template already ships @timeout annotations)
nuclei -u https://target.example -t templates/ -timeout 45 -retries 1
```

Example output:

```
[CVE-2026-42031-lowspec] [http] [high] https://target.example/api/action/datastore_search_sql?sql=...
```

## Notes on the CKAN template

The upstream ProjectDiscovery template (`http/cves/2026/CVE-2026-42031.yaml`) sends the SQL payload with
literal single quotes in the request path. On CKAN portals behind an nginx/WAF rule set that rejects raw `'`
in the URI, the second request is answered with `403` and the template silently reports **no match** even
though the instance is vulnerable.

This variant percent-encodes the quotes (`%27`): the SQL is byte-identical after decoding, but the request
now reaches CKAN. Per-request timeouts are also raised for slow portals.

Related upstream work:

- issue: https://github.com/projectdiscovery/nuclei-templates/issues/18424
- pull request: https://github.com/projectdiscovery/nuclei-templates/pull/18425

## Validation & CI

Locally:

```bash
nuclei -validate -t templates/
```

CI (`.github/workflows/validate.yml`) downloads the latest nuclei release, runs the same command on every
push and pull request, and fails the build if any template is invalid. A weekly scheduled run keeps an eye on
upstream parser changes.

## RAM / runtime notes

Templates here are HTTP-only and lightweight; they can run from a small VPS or lab container. The ASIS harness
starts two PHP/MySQL containers — run it on a host with at least ~1 GB free RAM.

## Disclaimer

Published for **authorized security testing, CTF/lab work and responsible disclosure** only. Running these
templates against systems you do not own or have written permission to test may be illegal. The maintainer
accepts no liability for misuse.

## License

MIT — see [LICENSE](LICENSE).
