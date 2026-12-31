"""Local install with the OpenClaw CLI. No network bootstrap, bot start or settings changes."""
from pathlib import Path
import shutil
import subprocess
import sys

if __name__ == "__main__":
    root=Path(__file__).resolve().parent
    cli=shutil.which("openclaw")
    if not cli:
        sys.exit("OpenClaw CLI tidak ditemukan di PATH.")
    subprocess.run([sys.executable,"-m","unittest","-v"],cwd=root,check=True)
    subprocess.run([cli,"skills","install","."],cwd=root,check=True)
    subprocess.run([cli,"skills","info","openclaw-btc-mt5"],cwd=root,check=True)
