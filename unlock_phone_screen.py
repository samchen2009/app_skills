#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unlock Android phone screen with a 6-digit PIN.

Usage:
  python app_skills/unlock_phone_screen.py --password 123456
  python app_skills/unlock_phone_screen.py --password 123456 --device 192.168.1.8:5555
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


SYSTEMUI_PACKAGE = "com.android.systemui"

# Allow running directly from app_skills/ without setting PYTHONPATH.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _log(msg: str) -> None:
    print(f"[unlock_phone] {msg}", flush=True)


def _parse_bounds(bounds: str) -> Optional[Tuple[int, int, int, int]]:
    if not bounds:
        return None
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds.strip())
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)))


def _center(bounds: Tuple[int, int, int, int]) -> Tuple[int, int]:
    return ((bounds[0] + bounds[2]) // 2, (bounds[1] + bounds[3]) // 2)


def _get_u(device: Optional[str]) -> Any:
    from mobile_agent import init as mobile_init
    from mobile_agent.uiautomator import UIAutomator

    mobile_init(device=device)
    return UIAutomator.get_instance()


def _wake_screen(u: Any) -> None:
    """
    Step 1: light up the phone.
    Prefer uiautomator2 native screen_on if available, fallback to KEYCODE_WAKEUP.
    """
    dev = getattr(u, "_dev", None)
    d = getattr(dev, "_d", None) if dev else None
    try:
        if d is not None and hasattr(d, "screen_on"):
            d.screen_on()
            _log("screen_on via uiautomator2")
            return
    except Exception:
        pass
    u.shell("input keyevent KEYCODE_WAKEUP")
    _log("screen_on via keyevent WAKEUP")


def _dump_xml(u: Any) -> str:
    u.dump()
    out = u.last_result
    if not out.get("ok"):
        return ""
    return (out.get("result") or {}).get("xml") or ""


def _is_unlock_page(xml_str: str) -> bool:
    """
    Step 3 detection. Based on app_skills/mocks/hms4_unlock.xml:
    - keyguard_fixed_length_pin_view
    - fixedPinEntry
    - keypad keys key0..key9
    """
    if not xml_str:
        return False
    try:
        root = ET.fromstring(xml_str)
    except ET.ParseError:
        return False
    saw_pin_container = False
    saw_digit_key = False
    for n in root.iter():
        if n.get("package") != SYSTEMUI_PACKAGE:
            continue
        rid = (n.get("resource-id") or "").strip()
        desc = (n.get("content-desc") or "").strip()
        if rid.endswith("keyguard_fixed_length_pin_view") or rid.endswith("fixedPinEntry"):
            saw_pin_container = True
        if rid.endswith(tuple([f"key{i}" for i in range(10)])) and (n.get("clickable") or "").strip() == "true":
            saw_digit_key = True
        if desc == "密码解锁":
            saw_pin_container = True
    return saw_pin_container and saw_digit_key


def _digit_centers(xml_str: str) -> Dict[str, Tuple[int, int]]:
    centers: Dict[str, Tuple[int, int]] = {}
    if not xml_str:
        return centers
    try:
        root = ET.fromstring(xml_str)
    except ET.ParseError:
        return centers
    for n in root.iter():
        if n.get("package") != SYSTEMUI_PACKAGE:
            continue
        if (n.get("clickable") or "").strip() != "true":
            continue
        desc = (n.get("content-desc") or "").strip()
        if len(desc) != 1 or desc not in "0123456789":
            continue
        b = _parse_bounds(n.get("bounds") or "")
        if not b:
            continue
        centers[desc] = _center(b)
    return centers


def _wait_until_unlock_page(u: Any, screen_w: int, screen_h: int) -> str:
    """
    Step 2/3: wait then swipe up to enter unlock page.
    """
    for i in range(5):
        xml_str = _dump_xml(u)
        if _is_unlock_page(xml_str):
            _log(f"unlock page detected (attempt {i + 1})")
            return xml_str
        if i == 0:
            _log("waiting before first swipe")
            time.sleep(1.8)
        u.swipe(screen_w // 2, int(screen_h * 0.85), screen_w // 2, int(screen_h * 0.35), duration=0.18)
        _log(f"swipe up to unlock page (attempt {i + 1})")
        time.sleep(0.8)
    return ""


def _is_unlocked(u: Any) -> bool:
    xml_str = _dump_xml(u)
    if _is_unlock_page(xml_str):
        return False
    # mobile_agent wrapper may return either a dict or a chain object with last_result.
    cur_raw = u.app_current()
    cur = cur_raw if isinstance(cur_raw, dict) else getattr(cur_raw, "last_result", {})
    if isinstance(cur, dict) and cur.get("ok"):
        pkg = ((cur.get("result") or {}).get("package") or "").strip()
        if pkg and pkg != SYSTEMUI_PACKAGE:
            return True
    # Fallback: not in PIN page is acceptable unlocked signal for this workflow.
    return not _is_unlock_page(xml_str)


def unlock_phone(password: str, device: Optional[str] = None) -> int:
    if not re.fullmatch(r"\d{6}", password or ""):
        raise ValueError("password must be exactly 6 digits")

    u = _get_u(device)
    win = u.window_size()
    if not win.get("ok"):
        raise RuntimeError(f"window_size failed: {win}")
    width = (win.get("result") or {}).get("width") or 1080
    height = (win.get("result") or {}).get("height") or 2340

    # 1) 点亮手机
    _wake_screen(u)
    time.sleep(0.8)

    # 2) 等待并上滑，3) 识别解锁页
    xml_str = _wait_until_unlock_page(u, width, height)
    if not xml_str:
        _log("failed: unlock page not detected")
        return 1

    # 4) 依次点击 6 位数字
    centers = _digit_centers(xml_str)
    if len(centers) < 10:
        # retry once in case keypad just animated in
        time.sleep(0.6)
        centers = _digit_centers(_dump_xml(u))
    missing = [d for d in password if d not in centers]
    if missing:
        _log(f"failed: missing keypad digits {sorted(set(missing))}")
        return 1
    for i, d in enumerate(password):
        cx, cy = centers[d]
        _log(f"tap digit #{i + 1}: {d} at ({cx},{cy})")
        u.click(x=cx, y=cy)
        time.sleep(0.18)

    # 5) 确认解锁成功
    for _ in range(8):
        if _is_unlocked(u):
            _log("unlock success")
            return 0
        time.sleep(0.4)
    _log("failed: still on lock screen after PIN input")
    return 2


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Unlock Android phone with 6-digit PIN.")
    p.add_argument("--password", required=True, help="6-digit unlock password")
    p.add_argument("--device", default=None, help="Device serial or ip:port")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    try:
        return unlock_phone(password=args.password, device=args.device)
    except Exception as e:
        _log(f"error: {type(e).__name__}: {e}")
        return 3


if __name__ == "__main__":
    raise SystemExit(main())

