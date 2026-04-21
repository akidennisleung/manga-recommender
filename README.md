# CS50P Final Project - Manga-Recommender

#### Video Demo:  https://youtube.com/shorts/hvHfXspjj0A?feature=share
#### Description:

# 🎌 日文漫畫推薦系統 / Japanese Manga Recommender

一個基於命令列的日文漫畫推薦工具，透過 Jikan API v4 (MyAnimeList) 取得資料並推薦漫畫。

A command-line Japanese manga recommendation tool that fetches data from the Jikan API v4 (MyAnimeList) and recommends manga based on your preferences.

---

## 功能 / Features

- **類型篩選 / Genre Filter** — 支援 8 大類型：療癒、熱血、推理、戀愛、奇幻、恐怖、運動、生活
  Supports 8 genres: Slice of Life, Action, Mystery, Romance, Fantasy, Horror, Sports, Lifestyle
- **長度篩選 / Length Filter** — 短篇 (1–20 話)、中篇 (21–100 話)、長篇 (100+)、不限
  Short (1–20 ch), Medium (21–100 ch), Long (100+ ch), or No limit
- **詳細資訊 / Detailed Info** — 顯示評分、話數、冊數、連載狀態、類型標籤、簡介
  Shows score, chapters, volumes, status, genre tags, and synopsis
- **彩色終端 / Rich Terminal UI** — 安裝 `rich` 可獲得彩色面板與表格；未安裝亦可正常運行
  Install `rich` for colorful panels and tables; works in plain text without it
- **閱讀平台 / Reading Platforms** — 列出 MangaDex、Bilibili 漫畫、BookWalker、MAL 等平台連結
  Lists links to MangaDex, Bilibili Comics, BookWalker, and MAL
- **封面預覽 / Cover Preview** — 可在瀏覽器中開啟第一名推薦的封面圖片
  Option to open the top recommendation's cover image in your browser

---

## 環境需求 / Requirements

- Python 3.8+
- 依賴套件 / Dependencies:
  - `requests` >= 2.28.0 (必要 / Required)
  - `rich` >= 13.0.0 (選用 / Optional — 提供彩色 UI)

---

## 安裝 / Installation

```bash
# 建立虛擬環境 / Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows

# 安裝依賴 / Install dependencies
pip install -r requirements.txt
```

---

## 使用方法 / Usage

```bash
python project.py
```

程式會引導你完成以下步驟：
The program guides you through the following steps:

1. **選擇漫畫類型 / Select a genre** — 輸入編號 1–8 / Enter a number 1–8
2. **選擇漫畫長度 / Select a length** — 輸入編號 1–4 / Enter a number 1–4
3. **查看推薦結果 / View recommendations** — 最多顯示 5 部推薦漫畫 / Up to 5 manga shown
4. **開啟封面 (選用) / Open cover (optional)** — 可在瀏覽器查看封面 / View cover in browser
5. **繼續或退出 / Continue or exit** — 輸入 y 繼續搜尋 / Enter y to search again

---

## 類型對照表 / Genre Reference

| 編號 / # | 類型 / Genre | MAL Genre IDs |
|:---------:|:------------|:-------------:|
| 1 | 😌 療癒系 / Slice of Life | 36 |
| 2 | 🔥 熱血系 / Action & Adventure | 1, 2 |
| 3 | 🔍 推理系 / Mystery & Psychological | 7, 40 |
| 4 | 💕 戀愛系 / Romance | 22 |
| 5 | ⚔️ 奇幻系 / Fantasy | 10 |
| 6 | 😱 恐怖系 / Horror | 14 |
| 7 | 🏅 運動系 / Sports | 30 |
| 8 | 🍳 生活系 / Lifestyle | 36, 8 |

---

## 專案結構 / Project Structure

```
manga/
├── project.py          # 主程式 / Main program
├── test_project.py     # 測試檔案 / Test file
├── requirements.txt    # 依賴列表 / Dependencies
└── README.md           # 說明文件 / This file
```

---

## 測試 / Testing

```bash
pip install pytest
pytest test_project.py -v
```

---

## API 說明 / API Reference

本程式使用 [Jikan API v4](https://docs.api.jikan.moe/)，這是一個非官方的 MyAnimeList REST API。
This program uses the [Jikan API v4](https://docs.api.jikan.moe/), an unofficial MyAnimeList REST API.

- 無需 API Key / No API key required
- 有速率限制 (每秒約 3 次請求) / Rate limited (~3 requests/sec)
- 端點 / Endpoint: `GET https://api.jikan.moe/v4/manga`

---

## Design Choices

### Why `rich`?

The `rich` library provides a significantly better terminal UX — colored panels, formatted tables, styled text, and live spinners — all with minimal code. Instead of building a custom ANSI escape-code layer, `rich` handles cross-platform terminal rendering out of the box. The program gracefully degrades to plain text when `rich` is not installed, so it remains fully functional in minimal environments.

### Why separate `fetch_manga` and `display_results`?

Splitting data fetching from display follows the **separation of concerns** principle. `fetch_manga` is a pure data function: it takes genre IDs and chapter range, calls the API, filters results, and returns a list of dictionaries. `display_results` takes that list and handles all presentation logic. This separation makes the code easier to test (you can unit-test fetching with mocked API responses without dealing with terminal output), easier to maintain (changing the UI doesn't touch API logic, and vice versa), and easier to extend (e.g., swapping in a different output format like JSON or HTML would only require a new display function).

### Why Jikan API instead of BeautifulSoup web scraping?

Using the [Jikan API](https://docs.api.jikan.moe/) (a RESTful wrapper around MyAnimeList) was chosen over scraping with BeautifulSoup for several reasons:

1. **Structured data** — The API returns clean JSON with well-defined fields (score, chapters, genres, synopsis), eliminating the fragile CSS/XPath selectors that break whenever a website redesigns.
2. **Reliability** — Web scraping is inherently brittle; a single HTML layout change on MAL could break the entire program. An API contract is far more stable.
3. **Legality & ethics** — MAL's Terms of Service discourage scraping. Jikan provides the same data through a legitimate, community-maintained API with no authentication required.
4. **Simplicity** — A single `requests.get()` call replaces what would otherwise be a multi-step process of fetching HTML, parsing the DOM, and extracting data from nested tags.

---

## 授權 / License

此專案僅供學習用途。
This project is for educational purposes only.
