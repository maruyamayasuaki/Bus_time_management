"""
検索サービスの基本テスト

注意: 実際のGTFSデータがロードされた状態でのテストは別途E2Eテストで実施します。
ここではサービスのユーティリティ関数をテストします。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.search_service import _time_to_minutes, _minutes_to_hhmm


def test_time_to_minutes_hhmm():
    assert _time_to_minutes("09:30") == 570


def test_time_to_minutes_hhmmss():
    assert _time_to_minutes("09:30:00") == 570


def test_time_to_minutes_midnight():
    assert _time_to_minutes("00:00") == 0


def test_minutes_to_hhmm():
    assert _minutes_to_hhmm(570) == "09:30"


def test_minutes_to_hhmm_midnight():
    assert _minutes_to_hhmm(0) == "00:00"


def test_minutes_to_hhmm_noon():
    assert _minutes_to_hhmm(720) == "12:00"
