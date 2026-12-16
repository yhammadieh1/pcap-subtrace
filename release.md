# Release Guide (`pcap-subtrace`)

You do **not** need to run separate `git add`, `git commit`, `git tag`, or `git push` commands manually.  
`release.py` handles all of that automatically in **one command**.

---

## Standard Release (Interactive — Recommended)

1. Edit `pcap-subtrace` with your changes.
2. Run from the workspace root (`pcap_auto_slicer`) or inside `pcap-subtrace/`:

```powershell
python .\pcap-subtrace\release.py
```

3. Follow the prompts:
   - Press **Enter** to accept the suggested version (e.g. `1.0.3`) or type a custom one.
   - Enter a one-line changelog summary.
   - Confirm with `y` when shown `git diff --stat`.

`release.py` automatically:
- Runs `py_compile` and `--help` checks
- Updates `pcap-subtrace.spec`, `docs/el8-rpm.md`, `docs/el9-rpm.md`, and the parent `pcap-subtrace-el8-rpm.md` / `pcap-subtrace-el9-rpm.md`
- Runs `git add -A`, `git commit`, `git tag -a vX.Y.Z`, and `git push` (both `main` and the tag)
- Triggers GitHub Actions to build the EL8 & EL9 `.noarch.rpm` packages and publish the GitHub Release

---

## One-Liner (Non-Interactive)

```powershell
python .\pcap-subtrace\release.py -v 1.0.3 -m "Short description of the change" -y
```

---

## Useful Flags

| Flag | Purpose |
| :--- | :--- |
| `--dry-run` | Preview what files would be updated without changing anything |
| `--no-push` | Update files, commit, and tag locally without pushing to GitHub |
| `-y`, `--yes` | Skip the confirmation prompt |

---

## Checking the Build & Downloading RPMs

- **Build progress:** https://github.com/yhammadieh1/pcap-subtrace/actions
- **Releases & RPM downloads:** https://github.com/yhammadieh1/pcap-subtrace/releases

*(If you ever want to build the RPMs locally on an EL8/EL9 machine instead, follow [el8-rpm.md](el8-rpm.md) or [el9-rpm.md](el9-rpm.md).)*
