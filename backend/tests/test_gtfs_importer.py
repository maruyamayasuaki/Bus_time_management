"""GTFSインポーターのユーティリティ関数テスト"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.gtfs_importer import normalize_stop_name


def test_normalize_removes_spaces():
    assert normalize_stop_name("樫原 鴫谷") == "樫原鴫谷"


def test_normalize_fullwidth_to_halfwidth():
    # 全角英数字を半角に変換
    assert normalize_stop_name("Ａ１") == "A1"


def test_normalize_same_name():
    assert normalize_stop_name("桂御陵坂") == "桂御陵坂"


def test_normalize_removes_fullwidth_space():
    assert normalize_stop_name("桂　御陵坂") == "桂御陵坂"
