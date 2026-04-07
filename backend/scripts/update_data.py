"""
定期データ更新スクリプト（GitHub Actions から実行される想定）

使い方:
  python scripts/update_data.py

GTFSデータのダウンロードURLは GTFS_SOURCES 環境変数または config.py で設定します。
ダウンロードしたZIPを一時ディレクトリに保存し、gtfs_importer を呼び出します。
"""

import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import settings
from scripts.gtfs_importer import import_gtfs


def download_gtfs(url: str, dest_path: str) -> bool:
    """GTFSデータをダウンロードする"""
    try:
        print(f"  Downloading: {url}")
        urllib.request.urlretrieve(url, dest_path)
        return True
    except Exception as e:
        print(f"  [ERROR] Download failed: {e}")
        return False


def main():
    print("=== GTFS Data Update ===")
    with tempfile.TemporaryDirectory() as tmpdir:
        for op_key, url in settings.GTFS_SOURCES.items():
            zip_path = str(Path(tmpdir) / f"{op_key}.zip")
            if download_gtfs(url, zip_path):
                import_gtfs(op_key, zip_path)
            else:
                print(f"  [SKIP] {op_key}: download failed")
    print("=== Update complete ===")


if __name__ == "__main__":
    main()
