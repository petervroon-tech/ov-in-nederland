#!/usr/bin/env python3
"""
OV in Nederland — Build & Release Compiler
==========================================
Valideert alle vereiste bestanden (inclusief niet-leeg check) en werkt version.json bij.
"""
import os
import re
import sys
import json
import shutil
import argparse
import subprocess
from datetime import datetime, timezone

APP_NAME = "OV in Nederland"
DEFAULT_VERSION = "1.0.0"


def get_git_hash() -> str:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except Exception:
        return "online"


def sync_app_files(version: str, build_num: int):
    base = os.path.dirname(__file__)
    index_path = os.path.join(base, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            html_src = f.read()
        html_new = re.sub(
            r'(<span id="versionBadge" class="version-pill-text">)[^<]*(</span>)',
            rf"\g<1>v{version} (#{build_num})\2",
            html_src,
        )
        html_new = re.sub(
            r'(<span id="helpVersionBadge" class="pill-tag cyan">)[^<]*(</span>)',
            rf"\g<1>v{version} Build {build_num}\2",
            html_new,
        )
        if html_new != html_src:
            with open(index_path, "w", encoding="utf-8") as f:
                f.write(html_new)


def update_version(ci_mode=False, sha="", build_num=""):
    version_path = os.path.join(os.path.dirname(__file__), "version.json")
    data = {}
    if os.path.exists(version_path):
        try:
            with open(version_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass

    data["app_name"] = APP_NAME
    cur_ver = str(data.get("version", DEFAULT_VERSION))
    cur = int(data.get("build", 1))
    if build_num:
        try:
            data["build"] = int(build_num)
        except ValueError:
            data["build"] = cur + 1
    elif ci_mode:
        data["build"] = cur + 1
    else:
        data["build"] = cur

    parts = cur_ver.split(".")
    major_minor = ".".join(parts[:2]) if len(parts) >= 2 else "1.0"
    if ci_mode or build_num:
        data["version"] = f"{major_minor}.{data['build']}"
    else:
        data["version"] = cur_ver

    data["git_hash"] = sha[:7] if sha else get_git_hash()
    data["timestamp"] = datetime.now(timezone.utc).isoformat()
    data["features"] = [
        "2-stage GitHub Actions CI/CD pipeline naar GitHub Pages.",
        "Donkere glassmorphism UI met afgeronde pil-badges en neon accenten.",
        "Mobile-first touch respons, safe-area insets en vloeiende scroll.",
        "Ingebouwde Help/Info-modal met actuele versie en ✓ Altijd Actueel badge."
    ]

    with open(version_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    sync_app_files(data["version"], data["build"])
    return data


def verify_assets():
    required = ["index.html", "app.js", "style.css", "version.json", "AGENTS.md", "data/towns.json"]
    base = os.path.dirname(__file__)
    missing = False
    for req in required:
        p = os.path.join(base, req)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            print(f"❌ Bestand ontbreekt of is leeg: {req}")
            missing = True
        else:
            print(f"  ✓ {req:<14} ({os.path.getsize(p)/1024:.1f} KB)")
    if missing:
        sys.exit(1)

    if shutil.which("node"):
        res = subprocess.run(
            ["node", "--check", os.path.join(base, "app.js")],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode != 0:
            print(f"❌ JS syntaxfout in app.js: {res.stderr.strip()}")
            sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ci", action="store_true")
    parser.add_argument("--sha", default="")
    parser.add_argument("--build", dest="build_num", default="")
    args = parser.parse_args()

    v = update_version(ci_mode=args.ci, sha=args.sha, build_num=args.build_num)
    print(f"✅ version.json bijgewerkt: v{v['version']} Build {v['build']} ({v['git_hash']})")
    verify_assets()
