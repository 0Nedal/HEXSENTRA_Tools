# HEXSENTRA

Cyber Security & Penetration Testing Toolkit for CTF Competitions and Authorized Labs.

> **Disclaimer:** Use this toolkit only on systems, networks, targets, or hashes you are authorized to test.

---

## Sample Output

Replace the path below with your actual screenshot (for example, `assets/output.png` or `docs/cli-output.png`):

```markdown
![HEXSENTRA CLI Output](assets/output.png)
```

Example terminal output format:

```text
$ py main.py port 127.0.0.1 --start 1 --end 100
[*] Target: 127.0.0.1 | Range: 1-100
[+] Open ports: none detected in range
[*] Scan complete.

$ py main.py file-hash README.md --algorithm sha256 --json results\readme_hash.json
[+] SHA-256: <digest>
[+] Saved report to results\readme_hash.json
```

---

## Problems It Solves

- **Fragmented CTF workflows:** Avoids switching between separate scripts for basic port checks, web directory discovery, hash triage, file hashing, and password generation.
- **Repetitive manual setup:** Provides both an interactive menu and CLI flags (plus JSON export helpers) so routine checks can be scripted or logged.
- **Unbounded offline cracking:** Keeps mask-based hash attempts constrained by candidate caps, max length, and timeouts instead of running open-ended loops.
- **Tooling friction on Windows terminals:** Pairs core Python modules with an offline English assistant (`ai_Assistant.py`) and optional wrappers for external binaries (`john`, hashcat, `file`, `objdump`, `readelf`) when installed.

---

## Key Goals

- **Centralize core triage:** Offer one entry point (`main.py`) covering reconnaissance, web checks, hash utilities, binary inspection, network/system info, and password generation.
- **Support automation and evidence tracking:** Enable non-interactive CLI runs, JSON result exports (`results/`), and repeatable unit tests (`tests/test_toolkit.py`).
- **Stay safe and scoped:** Keep analysis local/offline where possible, require explicit targets/inputs, and document optional external dependencies clearly.