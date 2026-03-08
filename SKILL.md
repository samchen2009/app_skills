---
name: app-skills
description: Umbrella skill for the app automation stack (uiautomator_android/OpenClaw, mobile_agent, pdd_skills, xiaohongshu_skills). Use when installing, choosing which layer to use, or running 拼多多/小红书 flows. OpenClaw and AI should read this plus each package's SKILL.md for commands.
---

# app_skills – Stack overview for OpenClaw and AI

This skill describes **how the packages relate** and **when to use which CLI/API**. For exact commands and options, see each package’s SKILL.md (linked below).

---

## Layer and package choice

| Need | Use package | CLI / entry |
|------|-------------|-------------|
| Raw Android: connect, click, swipe, press, app_start, dump, screenshot | **uiautomator_android** (OpenClaw) | `uiautomator_android_cli.py` |
| Generic app: ensure_search_page, search, open_app, dump (current/all/several) | **mobile_agent** | `mobile_agent_cli.py` or `python -m mobile_agent.mobile_agent_cli` |
| 拼多多: open, search, dump products/store, **multi-store to one CSV** | **pdd_skills** | `pdd_skills_cli.py` |
| 小红书: open, search, dump notes (list + detail + share link → JSON) | **xiaohongshu_skills** | `xiaohongshu_skills_cli.py` |

- **OpenClaw** = uiautomator2 / uiautomator_android: low-level Android UI automation.
- **mobile_agent** = unified business operations (search, open, dump) on top of OpenClaw.
- **pdd_skills** / **xiaohongshu_skills** = app-specific flows; they depend on mobile_agent (and thus uiautomator_android).

---

## Install (from repo root)

```bash
cd /path/to/skills
pip install -r uiautomator_android/requirements.txt
pip install -e ./uiautomator_android -e ./mobile_agent
pip install -e ./pdd_skills -e ./xiaohongshu_skills
```

Device: one-time `python -m uiautomator2 init` for atx-agent. All CLIs accept `--device` / `-d` (serial or `IP:port`).

---

## Quick command reference

**OpenClaw (uiautomator_android)**  
- `python uiautomator_android/uiautomator_android_cli.py -d <device> click --text "登录"`  
- `... app-start com.xunmeng.pinduoduo`  
- Full API: `uiautomator_android/SKILL.md` and `uiautomator_android/.cursor/skills/openclaw/SKILL.md`.

**mobile_agent**  
- `PYTHONPATH=. python -m mobile_agent.mobile_agent_cli app-start <package>`  
- `... dump --output hierarchy.xml`  
- `mobile_agent/SKILL.md`.

**pdd_skills**  
- `python pdd_skills/pdd_skills_cli.py open`  
- `python pdd_skills/pdd_skills_cli.py dump-store-page "店铺" --output-csv out.csv`  
- **Multi-store**: `python pdd_skills/pdd_skills_cli.py dump-stores "店A" "店B" -o combined.csv`  
- `pdd_skills/SKILL.md`.

**xiaohongshu_skills**  
- `python xiaohongshu_skills/xiaohongshu_skills_cli.py open`  
- `python xiaohongshu_skills/xiaohongshu_skills_cli.py dump-notes "关键词" --limit 20 -o notes.json`  
- `xiaohongshu_skills/SKILL.md`.

When not installed as packages, run from repo root with `PYTHONPATH=.` so app skills can import mobile_agent and uiautomator_android.

---

## For OpenClaw / AI

1. **Install**: Follow “Install” above; ensure device has atx-agent.
2. **Choose layer**: Low-level Android → OpenClaw (uiautomator_android). App-agnostic search/open/dump → mobile_agent. 拼多多/小红书 flows → pdd_skills / xiaohongshu_skills.
3. **Details**: README.md in this directory has the full architecture; each package’s README.md and SKILL.md have commands and options.
