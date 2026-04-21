#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎌 日文漫畫推薦程式
資料來源：Jikan API v4 (MyAnimeList)
依賴：requests, rich (pip install requests rich)
"""

import requests
import webbrowser
import sys
import time

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.columns import Columns
    from rich import box
    RICH = True
    console = Console()
except ImportError:
    RICH = False
    console = None

# ──────────────────────────────────────────────
# 設定：類型 → MAL Genre IDs
# ──────────────────────────────────────────────
GENRE_MAP = {
    "1": {
        "name": "😌 療癒系  (生活日常 / Slice of Life)",
        "ids": [36],
        "tag": "slice_of_life",
    },
    "2": {
        "name": "🔥 熱血系  (動作冒險 / Action・Adventure)",
        "ids": [1, 2],
        "tag": "action",
    },
    "3": {
        "name": "🔍 推理系  (懸疑犯罪 / Mystery・Psychological)",
        "ids": [7, 40],
        "tag": "mystery",
    },
    "4": {
        "name": "💕 戀愛系  (浪漫愛情 / Romance)",
        "ids": [22],
        "tag": "romance",
    },
    "5": {
        "name": "⚔️  奇幻系  (異世界魔法 / Fantasy)",
        "ids": [10],
        "tag": "fantasy",
    },
    "6": {
        "name": "😱 恐怖系  (驚悚靈異 / Horror)",
        "ids": [14],
        "tag": "horror",
    },
    "7": {
        "name": "🏅 運動系  (熱血競技 / Sports)",
        "ids": [30],
        "tag": "sports",
    },
    "8": {
        "name": "🍳 生活系  (料理 / 職場 / 旅行)",
        "ids": [36, 8],
        "tag": "lifestyle",
    },
}

# ──────────────────────────────────────────────
# 設定：長度
# ──────────────────────────────────────────────
LENGTH_MAP = {
    "1": {"name": "📗 短篇  (1–20 話)",    "min": 1,   "max": 20},
    "2": {"name": "📘 中篇  (21–100 話)",   "min": 21,  "max": 100},
    "3": {"name": "📕 長篇  (100 話以上)",  "min": 101, "max": 9999},
    "4": {"name": "📚 不限  (包括連載中)",  "min": 0,   "max": 9999},
}

# ──────────────────────────────────────────────
# 閱讀平台資訊
# ──────────────────────────────────────────────
PLATFORMS = [
    ("MangaDex",     "免費 / 多語言",   "https://mangadex.org"),
    ("Bilibili 漫畫", "免費+付費",       "https://manga.bilibili.com"),
    ("BookWalker",   "正版購買 (日/英)", "https://bookwalker.jp"),
    ("MyAnimeList",  "資料庫 / 評分",   "https://myanimelist.net/manga"),
]

JIKAN_URL = "https://api.jikan.moe/v4/manga"

# ──────────────────────────────────────────────
# UI helpers
# ──────────────────────────────────────────────

def header():
    if RICH:
        console.print()
        console.print(Panel.fit(
            "[bold red]🎌  日文漫畫推薦系統[/bold red]\n"
            "[dim]資料來源：MyAnimeList · Jikan API v4[/dim]",
            border_style="bright_red",
            padding=(0, 4),
        ))
    else:
        print("\n" + "═" * 52)
        print("  🎌  日文漫畫推薦系統")
        print("  資料來源：MyAnimeList · Jikan API v4")
        print("═" * 52)


def show_menu(options: dict, title: str):
    if RICH:
        console.print(f"\n[bold cyan]{title}[/bold cyan]")
        t = Table(show_header=False, box=box.SIMPLE_HEAD, border_style="dim", padding=(0, 1))
        t.add_column("", style="bold yellow", width=4, no_wrap=True)
        t.add_column("", style="white")
        for k, v in options.items():
            t.add_row(f"[{k}]", v["name"])
        console.print(t)
    else:
        print(f"\n{title}")
        for k, v in options.items():
            print(f"  [{k}] {v['name']}")


def ask(prompt: str, valid: set) -> str:
    while True:
        val = input(f"\n  ▶  {prompt}: ").strip()
        if val in valid:
            return val
        opts = " / ".join(sorted(valid))
        print(f"  ⚠  請輸入有效選項：{opts}")


# ──────────────────────────────────────────────
# API
# ──────────────────────────────────────────────

def fetch_manga(genre_ids: list, min_ch: int, max_ch: int) -> list:
    params = {
        "genres":    ",".join(str(g) for g in genre_ids),
        "order_by":  "score",
        "sort":      "desc",
        "limit":     25,
        "type":      "manga",
        "min_score": 7.0,
    }

    def _do_request():
        r = requests.get(JIKAN_URL, params=params, timeout=12)
        r.raise_for_status()
        return r.json().get("data", [])

    try:
        if RICH:
            with console.status("[bold green]正在從 MyAnimeList 搜尋推薦...[/bold green]"):
                raw = _do_request()
        else:
            print("\n  正在搜尋推薦，請稍候...")
            raw = _do_request()
    except requests.exceptions.RequestException as e:
        print(f"\n  ❌  API 請求失敗：{e}")
        return []

    # 按話數過濾
    filtered = []
    for m in raw:
        ch = m.get("chapters")
        if ch is None:                        # 連載中
            if max_ch >= 101:                 # 長篇 or 不限才納入
                filtered.append(m)
        elif min_ch <= ch <= max_ch:
            filtered.append(m)

    return filtered[:5]


# ──────────────────────────────────────────────
# 顯示結果
# ──────────────────────────────────────────────

def display_results(manga_list: list, genre_name: str, length_name: str):
    if not manga_list:
        msg = "❌  未找到符合條件嘅漫畫，請嘗試放寬條件（例如選「不限」長度）。"
        print(f"\n  {msg}") if not RICH else console.print(f"\n[bold red]  {msg}[/bold red]")
        return

    if RICH:
        console.print(
            f"\n[bold green]✅  找到 {len(manga_list)} 套推薦！[/bold green]  "
            f"[dim]類型：{genre_name.strip()}   長度：{length_name.strip()}[/dim]\n"
        )
    else:
        print(f"\n  ✅ 找到 {len(manga_list)} 套推薦（{genre_name} · {length_name}）\n")

    cover_url = ""

    for idx, m in enumerate(manga_list, 1):
        title      = m.get("title", "—")
        title_en   = m.get("title_english") or ""
        title_jp   = m.get("title_japanese") or ""
        score      = m.get("score") or "N/A"
        chapters   = m.get("chapters") or "連載中"
        volumes    = m.get("volumes") or "—"
        status_raw = m.get("status") or ""
        status     = "連載中" if "Publishing" in status_raw else "完結"
        synopsis   = m.get("synopsis") or "暫無簡介。"
        synopsis_s = (synopsis[:220] + "…") if len(synopsis) > 220 else synopsis
        genres_raw = [g["name"] for g in m.get("genres", [])][:5]
        genres_s   = " · ".join(genres_raw) if genres_raw else "N/A"
        img        = (m.get("images") or {}).get("jpg", {}).get("large_image_url") or \
                     (m.get("images") or {}).get("jpg", {}).get("image_url", "")
        mal_link   = m.get("url", "")

        if idx == 1 and img:
            cover_url = img

        if RICH:
            body = Text()
            body.append(f"{title}\n", style="bold white")
            if title_en and title_en != title:
                body.append(f"{title_en}\n", style="dim white")
            if title_jp and title_jp != title:
                body.append(f"{title_jp}\n", style="dim")
            body.append(f"\n⭐ 評分：{score}   ", style="yellow")
            body.append(f"📚 話數：{chapters}話   ", style="yellow")
            body.append(f"📖 冊數：{volumes}冊   ", style="yellow")
            body.append(f"{'🟢' if status == '連載中' else '🔴'} {status}\n", style="yellow")
            body.append(f"🏷  {genres_s}\n\n", style="cyan")
            body.append("📝 簡介\n", style="bold")
            body.append(f"{synopsis_s}\n", style="dim white")
            if img:
                body.append(f"\n🖼  封面：", style="bold")
                body.append(f"{img}\n", style="blue underline")
            if mal_link:
                body.append(f"🔗 MAL：", style="bold")
                body.append(f"{mal_link}\n", style="blue underline")

            console.print(Panel(
                body,
                title=f"[bold yellow] No.{idx} [/bold yellow]",
                border_style="yellow",
                padding=(0, 2),
            ))
        else:
            sep = "─" * 52
            print(sep)
            print(f"No.{idx}  {title}")
            if title_en:
                print(f"      {title_en}")
            print(f"⭐ {score}   📚 {chapters}話   {status}   {genres_s}")
            print(f"\n{synopsis_s}\n")
            if img:
                print(f"🖼  封面：{img}")
            if mal_link:
                print(f"🔗 MAL：{mal_link}")
            print()

    # 閱讀平台
    if RICH:
        t = Table(
            title="📚 閱讀平台",
            box=box.SIMPLE_HEAD,
            border_style="blue",
            header_style="bold blue",
            padding=(0, 1),
        )
        t.add_column("平台",   style="bold white", width=14)
        t.add_column("性質",   style="cyan",       width=14)
        t.add_column("連結",   style="blue underline")
        for name, note, url in PLATFORMS:
            t.add_row(name, note, url)
        console.print()
        console.print(t)
    else:
        print("\n📚 閱讀平台：")
        for name, note, url in PLATFORMS:
            print(f"  {name:14s}  {note:16s}  {url}")

    # 開啟封面
    if cover_url:
        ans = input("\n  是否在瀏覽器查看第 1 位推薦封面？(y/n)  ").strip().lower()
        if ans == "y":
            webbrowser.open(cover_url)
            print("  ✅ 已在瀏覽器開啟封面！")


# ──────────────────────────────────────────────
# 主程式
# ──────────────────────────────────────────────

def main():
    header()

    while True:
        # Step 1 — 類型
        show_menu(GENRE_MAP, "🎭  第一步：選擇漫畫類型")
        g_choice = ask("輸入類型編號", set(GENRE_MAP.keys()))
        g_info   = GENRE_MAP[g_choice]

        # Step 2 — 長度
        show_menu(LENGTH_MAP, "📏  第二步：選擇漫畫長度")
        l_choice = ask("輸入長度編號", set(LENGTH_MAP.keys()))
        l_info   = LENGTH_MAP[l_choice]

        # 搜尋 & 顯示
        results = fetch_manga(g_info["ids"], l_info["min"], l_info["max"])
        display_results(results, g_info["name"], l_info["name"])

        # 繼續？
        again = input("\n  🔄  繼續搜尋其他漫畫？(y/n)  ").strip().lower()
        if again != "y":
            bye = "\n  👋  多謝使用，祝閱讀愉快！漫畫萬歲～\n"
            print(bye) if not RICH else console.print(f"[bold red]{bye}[/bold red]")
            sys.exit(0)


if __name__ == "__main__":
    main()
