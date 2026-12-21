"""Limited profile hygiene checks. Never print suspected secret values."""
import re
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[2]
tracked=subprocess.check_output(["git","ls-files","-z"],cwd=root).decode().split("\0")
patterns=[
    re.compile(r"gh[pousr]_[A-Za-z0-9]{25,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"AKIA[A-Z0-9]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
for name in filter(None,tracked):
    p=root/name
    if p.name==".env" or p.suffix.lower() in {".pem",".key",".p12",".pfx"}:
        raise SystemExit(f"Unexpected credential file: {name}")
    if p.is_symlink() or not p.is_file() or p.stat().st_size>2_000_000:
        continue
    if p.suffix.lower() not in {".py",".md",".txt",".yml",".yaml",".json",".js",".html",".env",".ini",".toml",".sh",".bat",".cmd",".svg"}:
        continue
    value=p.read_text(encoding="utf-8",errors="replace")
    if any(pattern.search(value) for pattern in patterns):
        raise SystemExit(f"Possible secret detected in {name}; inspect privately.")
readme=(root/"README.md").read_text(encoding="utf-8")
for name in re.findall(r'src="(assets/shaheen/[^"]+)"',readme):
    if not (root/name).is_file():
        raise SystemExit(f"Missing referenced asset: {name}")
for name in ("cyber-banner.gif","signal.gif"):
    if not (root/"assets/shaheen"/name).read_bytes().startswith(b"GIF89a"):
        raise SystemExit(f"Invalid GIF: {name}")
ET.parse(root/"assets/shaheen/activity.svg")
print("Profile hygiene checks passed (limited checks; not a full security audit).")
