"""
test_project.py — 日文漫畫推薦系統 測試
使用方法: pytest test_project.py -v
"""

import pytest
from unittest.mock import patch, MagicMock
from project import (
    GENRE_MAP,
    LENGTH_MAP,
    PLATFORMS,
    JIKAN_URL,
    fetch_manga,
    ask,
    header,
    show_menu,
    display_results,
)


# ──────────────────────────────────────────────
# 資料結構驗證 / Data Structure Validation
# ──────────────────────────────────────────────

class TestGenreMap:
    def test_genre_map_has_8_entries(self):
        assert len(GENRE_MAP) == 8

    def test_genre_map_keys_are_1_to_8(self):
        assert set(GENRE_MAP.keys()) == {str(i) for i in range(1, 9)}

    def test_each_genre_has_required_fields(self):
        for key, val in GENRE_MAP.items():
            assert "name" in val, f"Genre {key} missing 'name'"
            assert "ids" in val, f"Genre {key} missing 'ids'"
            assert "tag" in val, f"Genre {key} missing 'tag'"

    def test_genre_ids_are_positive_integers(self):
        for key, val in GENRE_MAP.items():
            assert isinstance(val["ids"], list)
            assert len(val["ids"]) > 0
            for gid in val["ids"]:
                assert isinstance(gid, int) and gid > 0


class TestLengthMap:
    def test_length_map_has_4_entries(self):
        assert len(LENGTH_MAP) == 4

    def test_length_map_keys_are_1_to_4(self):
        assert set(LENGTH_MAP.keys()) == {str(i) for i in range(1, 5)}

    def test_each_length_has_required_fields(self):
        for key, val in LENGTH_MAP.items():
            assert "name" in val, f"Length {key} missing 'name'"
            assert "min" in val, f"Length {key} missing 'min'"
            assert "max" in val, f"Length {key} missing 'max'"

    def test_min_less_than_or_equal_max(self):
        for key, val in LENGTH_MAP.items():
            assert val["min"] <= val["max"], f"Length {key}: min > max"


class TestPlatforms:
    def test_platforms_not_empty(self):
        assert len(PLATFORMS) > 0

    def test_each_platform_has_3_elements(self):
        for p in PLATFORMS:
            assert len(p) == 3

    def test_platform_urls_start_with_https(self):
        for name, _, url in PLATFORMS:
            assert url.startswith("https://"), f"{name} URL does not start with https://"


# ──────────────────────────────────────────────
# fetch_manga 測試 / fetch_manga Tests
# ──────────────────────────────────────────────

def _make_manga(title, chapters, status="Finished"):
    return {
        "title": title,
        "chapters": chapters,
        "status": status,
        "score": 8.5,
        "volumes": 5,
        "synopsis": "A great manga.",
        "genres": [{"name": "Action"}],
        "images": {"jpg": {"image_url": "https://example.com/img.jpg"}},
        "url": "https://myanimelist.net/manga/1",
    }


SAMPLE_API_DATA = [
    _make_manga("Short Manga", 10),
    _make_manga("Medium Manga", 50),
    _make_manga("Long Manga", 200),
    _make_manga("Ongoing Manga", None, "Publishing"),
    _make_manga("Another Short", 5),
]


class TestFetchManga:
    @patch("project.requests.get")
    def test_fetch_filters_short(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": SAMPLE_API_DATA}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = fetch_manga([36], min_ch=1, max_ch=20)
        titles = [m["title"] for m in results]
        assert "Short Manga" in titles
        assert "Another Short" in titles
        assert "Medium Manga" not in titles
        assert "Long Manga" not in titles

    @patch("project.requests.get")
    def test_fetch_filters_medium(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": SAMPLE_API_DATA}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = fetch_manga([1], min_ch=21, max_ch=100)
        titles = [m["title"] for m in results]
        assert "Medium Manga" in titles
        assert "Short Manga" not in titles

    @patch("project.requests.get")
    def test_fetch_includes_ongoing_for_long(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": SAMPLE_API_DATA}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = fetch_manga([1], min_ch=101, max_ch=9999)
        titles = [m["title"] for m in results]
        assert "Long Manga" in titles
        assert "Ongoing Manga" in titles

    @patch("project.requests.get")
    def test_fetch_excludes_ongoing_for_short(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": SAMPLE_API_DATA}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = fetch_manga([36], min_ch=1, max_ch=20)
        titles = [m["title"] for m in results]
        assert "Ongoing Manga" not in titles

    @patch("project.requests.get")
    def test_fetch_returns_max_5(self, mock_get):
        many = [_make_manga(f"Manga {i}", 10) for i in range(20)]
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": many}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        results = fetch_manga([36], min_ch=1, max_ch=20)
        assert len(results) <= 5

    @patch("project.requests.get")
    def test_fetch_api_error_returns_empty(self, mock_get):
        import requests as req
        mock_get.side_effect = req.exceptions.ConnectionError("timeout")

        results = fetch_manga([36], min_ch=1, max_ch=20)
        assert results == []

    @patch("project.requests.get")
    def test_fetch_sends_correct_params(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": []}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        fetch_manga([1, 2], min_ch=1, max_ch=20)
        mock_get.assert_called_once()
        call_kwargs = mock_get.call_args
        params = call_kwargs.kwargs.get("params") or call_kwargs[1].get("params")
        assert params["genres"] == "1,2"
        assert params["order_by"] == "score"
        assert params["sort"] == "desc"
        assert params["type"] == "manga"


# ──────────────────────────────────────────────
# ask 測試 / ask Tests
# ──────────────────────────────────────────────

class TestAsk:
    @patch("builtins.input", return_value="1")
    def test_ask_valid_first_try(self, mock_input):
        result = ask("選擇", {"1", "2", "3"})
        assert result == "1"

    @patch("builtins.input", side_effect=["x", "99", "2"])
    def test_ask_retries_on_invalid(self, mock_input):
        result = ask("選擇", {"1", "2", "3"})
        assert result == "2"
        assert mock_input.call_count == 3

    @patch("builtins.input", return_value="  3  ")
    def test_ask_strips_whitespace(self, mock_input):
        result = ask("選擇", {"1", "2", "3"})
        assert result == "3"


# ──────────────────────────────────────────────
# header 測試 / header Tests
# ──────────────────────────────────────────────

class TestHeader:
    @patch("project.RICH", False)
    def test_header_plain_text(self, capsys):
        header()
        captured = capsys.readouterr()
        assert "日文漫畫推薦系統" in captured.out
        assert "Jikan API" in captured.out


# ──────────────────────────────────────────────
# show_menu 測試 / show_menu Tests
# ──────────────────────────────────────────────

class TestShowMenu:
    @patch("project.RICH", False)
    def test_show_menu_plain_text(self, capsys):
        options = {
            "1": {"name": "Option A"},
            "2": {"name": "Option B"},
        }
        show_menu(options, "Test Menu")
        captured = capsys.readouterr()
        assert "Test Menu" in captured.out
        assert "Option A" in captured.out
        assert "Option B" in captured.out
        assert "[1]" in captured.out
        assert "[2]" in captured.out


# ──────────────────────────────────────────────
# display_results 測試 / display_results Tests
# ──────────────────────────────────────────────

class TestDisplayResults:
    @patch("project.RICH", False)
    def test_display_empty_results(self, capsys):
        display_results([], "Genre", "Length")
        captured = capsys.readouterr()
        assert "未找到" in captured.out

    @patch("project.RICH", False)
    @patch("builtins.input", return_value="n")
    def test_display_with_results(self, mock_input, capsys):
        manga_list = [_make_manga("Test Manga", 10)]
        display_results(manga_list, "療癒系", "短篇")
        captured = capsys.readouterr()
        assert "Test Manga" in captured.out
        assert "找到 1 套推薦" in captured.out
        assert "閱讀平台" in captured.out

    @patch("project.RICH", False)
    @patch("builtins.input", return_value="n")
    def test_display_shows_score_and_chapters(self, mock_input, capsys):
        manga_list = [_make_manga("Scored Manga", 42)]
        display_results(manga_list, "Genre", "Length")
        captured = capsys.readouterr()
        assert "8.5" in captured.out
        assert "42" in captured.out

    @patch("project.RICH", False)
    @patch("builtins.input", return_value="n")
    def test_display_shows_ongoing_status(self, mock_input, capsys):
        manga_list = [_make_manga("Ongoing", None, "Publishing")]
        display_results(manga_list, "Genre", "Length")
        captured = capsys.readouterr()
        assert "連載中" in captured.out

    @patch("project.RICH", False)
    @patch("builtins.input", return_value="n")
    def test_display_shows_platforms(self, mock_input, capsys):
        manga_list = [_make_manga("M", 10)]
        display_results(manga_list, "G", "L")
        captured = capsys.readouterr()
        assert "MangaDex" in captured.out
        assert "BookWalker" in captured.out


# ──────────────────────────────────────────────
# JIKAN_URL 測試 / JIKAN_URL Test
# ──────────────────────────────────────────────

def test_jikan_url():
    assert JIKAN_URL == "https://api.jikan.moe/v4/manga"
