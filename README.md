# atoz-nuclei-templates

Custom [Nuclei](https://github.com/projectdiscovery/nuclei) templates written while doing authorized
security testing and CVE research. Each template here was validated against a real vulnerable build or a
purpose-built lab, not just syntax-checked.

Maintained by [atoz-chevara](https://github.com/atoz-chevara).

## Templates

| ID | CVE | Severity | What it detects | Validation |
|---|---|---|---|---|
| [`CVE-2026-42031-lowspec`](templates/cves/2026/CVE-2026-42031-lowspec.yaml) | CVE-2026-42031 | high | CKAN `datastore_search_sql` unauthenticated SQL injection (PostgreSQL `ts_rewrite`), WAF-safe path encoding, latency-tolerant | matched on CKAN 2.7.4 behind nginx |
| [`asis-ci3-sqli-auth-bypass`](templates/cves/2024/asis-ci3-sqli-auth-bypass.yaml) | CVE-2024-45622 | critical | ASIS (Aplikasi Sistem Sekolah) 3.0.0–3.2.0 — SQL injection authentication bypass at `/asispanel/login/cek` | matched on ASIS 3.2.0 lab |
| [`asis-ci3-sqli-auth-bypass-flow`](templates/cves/2024/asis-ci3-sqli-auth-bypass-flow.yaml) | CVE-2024-45622 | critical | Multi-step variant: fingerprint login page → inject → confirm redirect to dashboard → load `/asispanel/home` | matched on ASIS 3.2.0 lab |

## Usage

```bash
# single template
nuclei -u https://target.example -t templates/cves/2026/CVE-2026-42031-lowspec.yaml

# everything in this repo
nuclei -u https://target.example -t templates/ -severity high,critical

# slower targets (the CKAN template already ships @timeout annotations)
nuclei -u https://target.example -t templates/ -timeout 45 -retries 1
```

Output example:

```
[CVE-2026-42031-lowspec] [http] [high] https://target.example/api/action/datastore_search_sql?sql=...
```

## Notes on the CKAN template

The upstream ProjectDiscovery template (`http/cves/2026/CVE-2026-42031.yaml`) sends the SQL payload with
literal single quotes in the request path. On CKAN portals that sit behind an nginx/WAF rule set rejecting
raw `'` in the URI, the second request is answered with `403` and the template silently reports **no match**
even though the instance is vulnerable.

This variant percent-encodes the quotes (`%27`), which keeps the SQL byte-identical after decoding while
letting the request reach CKAN. It also raises per-request timeouts for slow portals.

Related upstream work:

- issue: https://github.com/projectdiscovery/nuclei-templates/issues/18424
- pull request: https://github.com/projectdiscovery/nuclei-templates/pull/18425

## Harness

`scripts/lab_asis.py` builds a throwaway ASIS-equivalent PHP/MySQL lab used to validate the two ASIS
templates end-to-end (vulnerable and patched builds).

## Validation

Every template in this repository passes:

```bash
nuclei -validate -t templates/
```

and has a recorded positive match against a vulnerable build. Details, hashes and evidence notes live in
[`docs/VERIFICATION.md`](docs/VERIFICATION.md).

## Disclaimer

These templates are published for **authorized security testing, CTF/lab work and responsible disclosure**
only. Running them against systems you do not own or have written permission to test may be illegal.
The maintainer accepts no liability for misuse.

## License

MIT — see [LICENSE](LICENSE).
