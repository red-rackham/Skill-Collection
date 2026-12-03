#!/usr/bin/env python3
"""Build the self-contained codebase-tour HTML report.

Usage: build_report.py <overview.src.html> <overview.html>

- Inlines the vendored Mermaid bundle (assets/mermaid.min.js) at <!-- MERMAID_JS -->
  so the report works offline.
- Fails on: missing required sections, leftover {{PLACEHOLDERS}}, raw '<' inside
  Mermaid blocks (other than <br/>, <small>, <b>, <i>), empty Mermaid blocks.
- Warns on: lens sections not linked from the nav, findings without severity badge.
"""
import re
import sys
from pathlib import Path

REQUIRED_IDS = ["summary", "context", "containers", "repo-map", "flows", "run", "findings", "questions"]
ALLOWED_TAGS_IN_MERMAID = re.compile(r"</?(br|small|b|i|em|strong)\s*/?>", re.I)
PLACEHOLDER = "<!-- MERMAID_JS -->"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    html = src_path.read_text(encoding="utf-8")
    errors, warnings = [], []

    for sid in REQUIRED_IDS:
        if not re.search(rf'<section[^>]*\bid="{re.escape(sid)}"', html):
            errors.append(f'missing required section id="{sid}"')

    for m in sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", html))):
        errors.append(f"unfilled placeholder {m}")

    blocks = re.findall(r'<pre class="mermaid">(.*?)</pre>', html, re.S)
    if not blocks:
        errors.append("no Mermaid diagrams found")
    for i, block in enumerate(blocks, 1):
        first = next((l.strip() for l in block.splitlines() if l.strip()), "")
        if not first:
            errors.append(f"Mermaid block #{i} is empty")
            continue
        stripped = ALLOWED_TAGS_IN_MERMAID.sub("", block)
        for line_no, line in enumerate(stripped.splitlines(), 1):
            if re.search(r"<(?![-=.])", line) and not re.search(r"<<", line):
                errors.append(
                    f"Mermaid block #{i} ({first[:30]}) line {line_no}: raw '<' - escape as &lt; : {line.strip()[:80]}"
                )

    for sid in re.findall(r'<section[^>]*\bid="(lens-[a-z]+)"', html):
        if f'href="#{sid}"' not in html:
            warnings.append(f"section {sid} is not linked from the nav")

    findings = re.search(r'<section[^>]*id="findings".*?</section>', html, re.S)
    if findings:
        rows = re.findall(r"<tr>(?!\s*<th>)(.*?)</tr>", findings.group(0), re.S)
        for r in rows:
            if 'class="sev sev-' not in r:
                warnings.append(f"finding row without severity badge: {re.sub(r'<[^>]+>', ' ', r).strip()[:60]}")

    if PLACEHOLDER not in html:
        errors.append(f"missing {PLACEHOLDER} placeholder (keep it from the template)")

    for w in warnings:
        print(f"WARN  {w}")
    if errors:
        for e in errors:
            print(f"ERROR {e}")
        print(f"\n{len(errors)} error(s); report not written.")
        return 1

    mermaid_js = (Path(__file__).resolve().parent.parent / "assets" / "mermaid.min.js").read_text(encoding="utf-8")
    # Prevent a literal "</script>" inside the bundle from closing the tag early.
    mermaid_js = mermaid_js.replace("</script", "<\\/script")
    html = html.replace(PLACEHOLDER, f"<script>{mermaid_js}</script>", 1)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"OK    wrote {out_path} ({out_path.stat().st_size // 1024} KiB, {len(blocks)} diagram(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
