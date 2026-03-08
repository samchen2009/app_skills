# app_skills

Unified documentation for the Android app automation stack: **uiautomator_android** (OpenClaw), **mobile_agent**, and app-specific skills (**pdd_skills**, **xiaohongshu_skills**). Use this when you need to install, run, or understand how the layers work together. OpenClaw and other AI agents can use the stack via the CLIs and APIs described here and in each package’s SKILL.md.

---

## Architecture and relationship

```
┌─────────────────────────────────────────────────────────────────┐
│  Layer 3: app_skills (app-specific)                              │
│  pdd_skills (拼多多) │ xiaohongshu_skills (小红书) │ …           │
│  PDDAgent, dump_store_page, dump-stores, dump-notes, etc.        │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer 2: mobile_agent                                          │
│  MobileAgent, UIAutomator, ensure_search_page, search, open_app  │
│  Unified business APIs (open / search / dump / ensure_*_page)     │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer 1: uiautomator_android (OpenClaw)                         │
│  UIAutomatorAndroid, uiautomator2                                │
│  connect, click, swipe, press, app_start, dump, screenshot       │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
                         Android device (USB / WiFi)
                         atx-agent (uiautomator2)
```

| Layer | Package | Role | Entry point |
|-------|---------|------|-------------|
| 1 | **uiautomator_android** | Android driver: connect device, click, swipe, app_start, dump, screenshot. Exposed as **OpenClaw** (uiautomator2 operations). | `uiautomator_android_cli.py`, `UIAutomatorAndroid` |
| 2 | **mobile_agent** | Device-agnostic “operation instructions”: uses Layer 1 driver, provides ensure_search_page, search, open_app, dump modes. | `mobile_agent_cli.py`, `init()`, `MobileAgent` |
| 3 | **pdd_skills** | 拼多多: open, search, dump products/store, dump-store-page, **dump-stores** (multi-store → one CSV). | `pdd_skills_cli.py` |
| 3 | **xiaohongshu_skills** | 小红书: open, search, filters, dump-notes (search → list → detail → share link → JSON). | `xiaohongshu_skills_cli.py` |

- **OpenClaw**: Name for the uiautomator2 / Android UI automation skill (see `uiautomator_android/.cursor/skills/openclaw/SKILL.md`). Use it for low-level connect, click, swipe, input, selector, app control.
- **mobile_agent**: Use when you need cross-app patterns (search page, open app, dump with scroll). App skills (pdd, xiaohongshu) depend on it.
- **app_skills (this doc)**: Use when you need to run or integrate 拼多多 / 小红书 flows (e.g. dump stores, dump notes) or understand the full stack for OpenClaw/AI.

---

## Install

**Prerequisites**

- Python 3.8+
- Android device with USB debugging (or WiFi) and **atx-agent** (one-time: `python -m uiautomator2 init`)

**From repo root (skills)**

```bash
cd /path/to/skills

# 1) Base driver (uiautomator2 + uiautomator_android)
pip install -r uiautomator_android/requirements.txt
pip install -e ./uiautomator_android

# 2) Middle layer (mobile_agent)
pip install -e ./mobile_agent

# 3) App skills (pick what you need)
pip install -e ./pdd_skills
pip install -e ./xiaohongshu_skills
```

If you don’t install app skills as packages, run from repo root with `PYTHONPATH` so they can import mobile_agent and uiautomator_android:

```bash
PYTHONPATH=. python pdd_skills/pdd_skills_cli.py dump-store-page "店铺名" -o out.csv
PYTHONPATH=. python xiaohongshu_skills/xiaohongshu_skills_cli.py dump-notes "关键词" -o notes.json
```

---

## Usage summary

- **Low-level Android (OpenClaw)**  
  - `python uiautomator_android/uiautomator_android_cli.py --device <device> click --text "登录"`  
  - See `uiautomator_android/SKILL.md` and `uiautomator_android/.cursor/skills/openclaw/SKILL.md`.

- **Generic app flow (mobile_agent)**  
  - `PYTHONPATH=. python -m mobile_agent.mobile_agent_cli app-start com.xunmeng.pinduoduo`  
  - `PYTHONPATH=. python -m mobile_agent.mobile_agent_cli dump --output hierarchy.xml`  
  - See `mobile_agent/README.md` and `mobile_agent/SKILL.md`.

- **拼多多 (pdd_skills)**  
  - Open, search, dump products, dump one store to CSV, **dump multiple stores to one CSV**:  
  - `python pdd_skills/pdd_skills_cli.py dump-stores "店A" "店B" -o combined.csv`  
  - See `pdd_skills/README.md` and `pdd_skills/SKILL.md`.

- **小红书 (xiaohongshu_skills)**  
  - Open, search, dump notes to JSON:  
  - `python xiaohongshu_skills/xiaohongshu_skills_cli.py dump-notes "关键词" --limit 20 --output notes.json`  
  - See `xiaohongshu_skills/README.md` and `xiaohongshu_skills/SKILL.md`.

All app CLIs support `--device` / `-d` (Android serial or `IP:port`) and `--json` where applicable.

---

## Docs index

| Package | README | SKILL (commands / for AI) |
|---------|--------|----------------------------|
| uiautomator_android (OpenClaw) | — | `uiautomator_android/SKILL.md`, `uiautomator_android/.cursor/skills/openclaw/SKILL.md` |
| mobile_agent | `mobile_agent/README.md` | `mobile_agent/SKILL.md` |
| pdd_skills | `pdd_skills/README.md` | `pdd_skills/SKILL.md` |
| xiaohongshu_skills | `xiaohongshu_skills/README.md` | `xiaohongshu_skills/SKILL.md` |
