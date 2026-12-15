#!/usr/bin/env python3
"""
Guided release helper for pcap-subtrace.

Automates:
  1. Syntax & CLI sanity checks on ./pcap-subtrace
  2. Version bump & %changelog entry in ./pcap-subtrace.spec
  3. Version sync in ./docs/el8-rpm.md and ./docs/el9-rpm.md
  4. Full script/spec/version sync into ../pcap-subtrace-el8-rpm.md and ../pcap-subtrace-el9-rpm.md (if present)
  5. Git commit, annotated tag (vX.Y.Z), and push to trigger GitHub Actions RPM builds & Release
"""

import argparse
import datetime
import py_compile
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional, Tuple

REPO_DIR = Path(__file__).resolve().parent
PARENT_DIR = REPO_DIR.parent
SCRIPT_FILE = REPO_DIR / "pcap-subtrace"
SPEC_FILE = REPO_DIR / "pcap-subtrace.spec"
DOC_GUIDES = [
    REPO_DIR / "docs" / "el8-rpm.md",
    REPO_DIR / "docs" / "el9-rpm.md",
]
STANDALONE_GUIDES = [
    PARENT_DIR / "pcap-subtrace-el8-rpm.md",
    PARENT_DIR / "pcap-subtrace-el9-rpm.md",
]


def run(cmd, cwd=REPO_DIR, check=True, capture=False):
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        check=check,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        universal_newlines=True,
    )


def parse_spec_version(spec_text: str) -> Tuple[str, str]:
    ver_m = re.search(r"^Version:\s*(\S+)", spec_text, re.MULTILINE)
    rel_m = re.search(r"^Release:\s*([0-9]+)", spec_text, re.MULTILINE)
    if not ver_m:
        raise RuntimeError("Could not find 'Version:' in pcap-subtrace.spec")
    version = ver_m.group(1).strip()
    release = rel_m.group(1).strip() if rel_m else "1"
    return version, release


def suggest_next_version(version: str) -> str:
    parts = version.split(".")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        parts[2] = str(int(parts[2]) + 1)
        return ".".join(parts)
    return version


def update_spec(spec_text: str, new_version: str, message: str) -> str:
    today = datetime.date.today().strftime("%a %b %d %Y")
    updated = re.sub(
        r"^(Version:\s*)\S+",
        rf"\g<1>{new_version}",
        spec_text,
        count=1,
        flags=re.MULTILINE,
    )
    updated = re.sub(
        r"^(Release:\s*)\d+",
        r"\g<1>1",
        updated,
        count=1,
        flags=re.MULTILINE,
    )
    entry = f"* {today} Support <support@localhost> - {new_version}-1\n- {message}\n\n"
    updated = re.sub(
        r"(%changelog\s*\n)",
        rf"\1{entry}",
        updated,
        count=1,
    )
    return updated


def replace_heredoc_block(md_text: str, target_path: str, new_body: str) -> str:
    pattern = re.compile(
        rf"(cat << 'EOF' > {re.escape(target_path)}\r?\n)(.*?)(\r?\nEOF)",
        re.DOTALL,
    )
    if not pattern.search(md_text):
        return md_text
    body = new_body.rstrip("\r\n")
    return pattern.sub(lambda m: f"{m.group(1)}{body}{m.group(3)}", md_text, count=1)


def update_version_refs(text: str, old_ver: str, old_rel: str, new_ver: str) -> str:
    old_vr = f"{old_ver}-{old_rel}"
    new_vr = f"{new_ver}-1"
    return text.replace(f"pcap-subtrace-{old_vr}.", f"pcap-subtrace-{new_vr}.")


def sanity_check() -> None:
    print("[1/5] Running Python syntax & CLI check...")
    py_compile.compile(str(SCRIPT_FILE), doraise=True)
    res = run([sys.executable, str(SCRIPT_FILE), "--help"], capture=True)
    if res.returncode != 0:
        raise RuntimeError(f"CLI --help failed:\n{res.stderr}")
    print("      OK: syntax & --help passed.")


def get_github_repo_slug() -> Optional[str]:
    res = run(["git", "remote", "get-url", "origin"], capture=True, check=False)
    if res.returncode != 0:
        return None
    url = res.stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    return m.group(1) if m else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Guided release script for pcap-subtrace")
    parser.add_argument("-v", "--version", help="New version (e.g. 1.0.2)")
    parser.add_argument("-m", "--message", help="Short changelog / release summary")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without modifying files or pushing")
    parser.add_argument("--no-push", action="store_true", help="Commit and tag locally without pushing to origin")
    parser.add_argument("-y", "--yes", action="store_true", help="Skip confirmation prompt")
    args = parser.parse_args()

    print("=== pcap-subtrace Guided Release ===\n")
    sanity_check()

    spec_text = SPEC_FILE.read_text(encoding="utf-8")
    script_text = SCRIPT_FILE.read_text(encoding="utf-8")
    old_ver, old_rel = parse_spec_version(spec_text)
    suggested = suggest_next_version(old_ver)

    print(f"\n[2/5] Current spec version: {old_ver}-{old_rel}")
    status = run(["git", "status", "-s"], capture=True).stdout.strip()
    if status:
        print("      Pending changes in pcap-subtrace/:")
        for line in status.splitlines():
            print(f"        {line}")
    else:
        print("      Working tree in pcap-subtrace/ is clean.")

    new_ver = args.version
    if not new_ver:
        entered = input(f"\nEnter new version [{suggested}]: ").strip()
        new_ver = entered or suggested

    if not re.fullmatch(r"\d+\.\d+\.\d+", new_ver):
        print(f"Warning: '{new_ver}' is not standard X.Y.Z semver.")

    tag_name = f"v{new_ver}"
    existing_tag = run(["git", "tag", "-l", tag_name], capture=True).stdout.strip()
    if existing_tag:
        print(f"Error: git tag '{tag_name}' already exists.", file=sys.stderr)
        return 1

    message = args.message
    if not message:
        message = input("Enter changelog summary (one line): ").strip()
        if not message:
            print("Error: changelog summary cannot be empty.", file=sys.stderr)
            return 1

    print("\n[3/5] Preparing updates...")
    new_spec_text = update_spec(spec_text, new_ver, message)

    if args.dry_run:
        print(f"      [dry-run] Would update {SPEC_FILE.name} -> {new_ver}-1")
        for doc in DOC_GUIDES:
            if doc.exists():
                print(f"      [dry-run] Would update version refs in {doc.relative_to(REPO_DIR)}")
        for guide in STANDALONE_GUIDES:
            if guide.exists():
                print(f"      [dry-run] Would sync script, spec, and version in {guide.name}")
        print(f"      [dry-run] Would commit, tag '{tag_name}', and push to origin.")
        return 0

    SPEC_FILE.write_text(new_spec_text, encoding="utf-8")
    print(f"      Updated {SPEC_FILE.name}")

    for doc in DOC_GUIDES:
        if doc.exists():
            content = doc.read_text(encoding="utf-8")
            doc.write_text(update_version_refs(content, old_ver, old_rel, new_ver), encoding="utf-8")
            print(f"      Updated {doc.relative_to(REPO_DIR)}")

    for guide in STANDALONE_GUIDES:
        if guide.exists():
            content = guide.read_text(encoding="utf-8")
            content = replace_heredoc_block(content, "~/rpmbuild/SOURCES/pcap-subtrace", script_text)
            content = replace_heredoc_block(content, "~/rpmbuild/SPECS/pcap-subtrace.spec", new_spec_text)
            content = update_version_refs(content, old_ver, old_rel, new_ver)
            guide.write_text(content, encoding="utf-8")
            print(f"      Synced  {guide}")

    print("\n[4/5] Git diff summary:")
    run(["git", "diff", "--stat"])

    if not args.yes:
        confirm = input(f"\nCommit, create tag '{tag_name}', and {'keep local (--no-push)' if args.no_push else 'push to origin'}? [y/N]: ").strip().lower()
        if confirm not in ("y", "yes"):
            print("Aborted before git commit/tag/push. File edits were kept.")
            return 0

    print("\n[5/5] Committing, tagging, and pushing...")
    run(["git", "add", "-A"])
    run(["git", "commit", "-m", f"Release {tag_name}: {message}"])
    run(["git", "tag", "-a", tag_name, "-m", f"Release {tag_name}: {message}"])

    if not args.no_push:
        run(["git", "push", "origin", "HEAD"])
        run(["git", "push", "origin", tag_name])

    slug = get_github_repo_slug()
    print("\n=== Done! ===")
    if not args.no_push and slug:
        print(f"GitHub Actions is now building el8 & el9 RPMs:")
        print(f"  https://github.com/{slug}/actions")
        print(f"Once finished, the Release with both RPMs will appear at:")
        print(f"  https://github.com/{slug}/releases/tag/{tag_name}")
    elif args.no_push:
        print(f"Committed and tagged '{tag_name}' locally. Run 'git push origin HEAD && git push origin {tag_name}' when ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
