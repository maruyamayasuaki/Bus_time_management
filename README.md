# 京都バス横断検索アプリ

複数のバス会社（京都市バス・京都バス・京阪京都交通・ヤサカバス）の時刻表を横断的に一括検索できるWebアプリ（PWA）

## 概要

**解決する課題**: 同じ区間を複数のバス会社が運行している場合、各社のWebサイトを個別に調べる必要がある  
**ソリューション**: GTFS-JPデータを統合し、バス会社を意識せずに停留所間の全バスを時刻順に検索

## 技術スタック

- **Backend**: Python 3.11 + FastAPI + SQLAlchemy + PostgreSQL
- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS（PWA対応）
- **Data**: GTFS-JP（公共交通オープンデータセンター）
- **Hosting**: Vercel（Frontend） + Railway（Backend）

## ローカル開発

### 前提条件

- Docker & Docker Compose
- Python 3.11+（スクリプト実行用）
- Node.js 20+（フロントエンド開発用）

### セットアップ

1. **環境変数の設定**

```bash
cp backend/.env.example backend/.env
```

`backend/.env` を編集し、以下を設定：
- `DATABASE_URL`: PostgreSQL接続先（Docker Composeを使う場合はデフォルトのまま）
- `GTFS_SOURCES`: GTFSダウンロードURL（後述）

2. **GTFSデータの取得**

[公共交通オープンデータセンター（ODPT）](https://developer-tokyochallenge.odpt.org/) から以下のGTFS-JPデータをダウンロード：

- 京都市バス
- 京都バス
- 京阪京都交通

ダウンロードしたZIPファイルを `data/gtfs/` に配置：

```
data/gtfs/
├── kyoto_city.zip
├── kyoto_bus.zip
└── keihan_kyoto.zip
```

**ヤサカバス対応**: GTFSデータ未公開のため、手動入力が必要です。詳細は [YASAKA_BUS_SETUP.md](YASAKA_BUS_SETUP.md) を参照してください。

3. **Docker Composeで起動**

```bash
docker-compose up -d
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

4. **GTFSデータをインポート**

```bash
# Docker内のバックエンドコンテナで実行
docker-compose exec backend python scripts/gtfs_importer.py --all

# またはローカルのPython環境で実行
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python scripts/gtfs_importer.py --operator kyoto_city --gtfs-zip ../data/gtfs/kyoto_city.zip
python scripts/gtfs_importer.py --operator kyoto_bus --gtfs-zip ../data/gtfs/kyoto_bus.zip
python scripts/gtfs_importer.py --operator keihan_kyoto --gtfs-zip ../data/gtfs/keihan_kyoto.zip
```

5. **動作確認**

ブラウザで http://localhost:5173 を開き、以下を試す：
- 出発停留所: 「樫原鴫谷」
- 到着停留所: 「桂御陵坂」
- 検索タイプ: 「現在時刻以降」

## 本番デプロイ

### GitHub Secretsの設定

リポジトリの Settings > Secrets and variables > Actions で以下を設定：

#### バックエンド（Railway）
- `DATABASE_URL`: RailwayのPostgreSQL接続URL
- `GTFS_SOURCES`: JSON形式（例: `{"kyoto_city": "https://...", "kyoto_bus": "https://..."}`）

#### フロントエンド（Vercel）
- `VERCEL_TOKEN`: Vercelのアクセストークン
- `VERCEL_ORG_ID`: VercelのOrganization ID
- `VERCEL_PROJECT_ID`: VercelのProject ID
- `API_BASE_URL`: デプロイ後のバックエンドURL（例: `https://your-app.railway.app`）

### GitHub Actionsの有効化

`.github/workflows/deploy.yml` のスケジュールジョブのコメントを解除：

```yaml
on:
  push:
    branches: [main]
  workflow_dispatch:
  schedule:
    - cron: "0 18 * * *"  # 毎日JST 3:00にGTFSデータ更新
```

### デプロイフロー

1. `main` ブランチにpush → 自動デプロイ
2. 毎日午前3時（JST） → GTFSデータ自動更新
3. GitHub Actionsの「Actions」タブから手動実行も可能（workflow_dispatch）

## API仕様

### エンドポイント

#### `POST /api/v1/search/timetable`

時刻表検索（全バス会社横断）

**リクエスト**:
```json
{
  "origin_stop_normalized_name": "樫原鴫谷",
  "destination_stop_normalized_name": "桂御陵坂",
  "search_type": "current",  // "current" | "departure" | "arrival"
  "time": "09:30",           // HH:MM（departure/arrival時のみ）
  "date": "2026-04-26",      // YYYY-MM-DD（省略時は今日）
  "limit": 20
}
```

**レスポンス**:
```json
[
  {
    "operator_name": "京都市バス",
    "route_short_name": "西6",
    "route_long_name": null,
    "trip_headsign": "桂坂中央行き",
    "departure_time": "09:15",
    "arrival_time": "09:23",
    "travel_minutes": 8
  }
]
```

#### `GET /api/v1/stops/search?query=樫原`

停留所検索（オートコンプリート用）

**レスポンス**:
```json
[
  {
    "id": 123,
    "stop_name": "樫原鴫谷",
    "normalized_name": "樫原鴫谷",
    "operator_name": "京都市バス",
    "stop_lat": 34.9876,
    "stop_lon": 135.6789
  }
]
```

#### `GET /api/v1/health`

ヘルスチェック

## プロジェクト構造

```
/
├── backend/                 # FastAPI バックエンド
│   ├── app/
│   │   ├── api/routes/      # APIエンドポイント
│   │   ├── core/            # 設定・DB・セキュリティ
│   │   ├── models/          # SQLAlchemyモデル
│   │   ├── schemas/         # Pydanticスキーマ
│   │   └── services/        # ビジネスロジック（横断検索）
│   ├── scripts/
│   │   ├── gtfs_importer.py # GTFSインポートスクリプト
│   │   └── update_data.py   # 定期更新スクリプト
│   └── tests/               # ユニットテスト
├── frontend/                # React フロントエンド
│   ├── src/
│   │   ├── components/      # UIコンポーネント
│   │   ├── hooks/           # カスタムフック
│   │   ├── services/        # APIクライアント
│   │   └── types/           # TypeScript型定義
│   └── public/              # PWA manifest等
├── data/gtfs/               # GTFSデータ（.gitignore）
├── docker-compose.yml       # ローカル開発環境
└── .github/workflows/       # CI/CD
```

## 今後の拡張計画

### Phase 2: 機能拡張
- [ ] ヤサカバス対応（Webスクレイピングまたは手動入力）
- [ ] お気に入り停留所登録
- [ ] リアルタイムバス位置情報（GTFS-RT）
- [ ] プッシュ通知
- [ ] 車椅子対応・急行便フィルター

### Phase 3: エリア拡大
- [ ] 京都市内の他の区間
- [ ] 大阪・神戸などへの展開

## ライセンス

MIT

## 注意事項

- GTFSデータは各バス会社・公共交通オープンデータセンターの利用規約に従ってください
- 本アプリはMVP（最小機能製品）であり、正確性を保証するものではありません
- リアルタイム運行情報は含まれていません（ダイヤ改正による更新遅延の可能性があります）
