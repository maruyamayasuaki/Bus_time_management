# ローカルセットアップ手順

## 前提条件

以下をインストールしてください：

### Docker Desktop
- **Windows/Mac**: [Docker Desktop](https://www.docker.com/products/docker-desktop/) をダウンロード・インストール
- **Linux**: 
  ```bash
  # Ubuntu/Debian
  sudo apt-get update
  sudo apt-get install docker.io docker-compose
  ```

### Git
- **Windows**: [Git for Windows](https://git-scm.com/download/win)
- **Mac**: `brew install git`（Homebrewインストール済みの場合）
- **Linux**: `sudo apt-get install git`

## セットアップ手順

### 1. リポジトリをクローン

```bash
git clone https://github.com/maruyamayasuaki/Bus_time_management.git
cd Bus_time_management
```

### 2. GTFSデータの取得

#### 京都市バス・京都バス・京阪京都交通

[公共交通オープンデータセンター（ODPT）](https://developer-tokyochallenge.odpt.org/) からダウンロード：

1. ODPTにアクセス
2. 「データセット」→「京都」で検索
3. 以下をダウンロード：
   - 京都市バスのGTFS-JP（ZIP）
   - 京都バスのGTFS-JP（ZIP）
   - 京阪京都交通のGTFS-JP（ZIP）

ダウンロードしたZIPファイルを `data/gtfs/` フォルダに配置：

```bash
mkdir -p data/gtfs
# ダウンロードしたファイルを以下の名前で保存
# data/gtfs/kyoto_city.zip
# data/gtfs/kyoto_bus.zip
# data/gtfs/keihan_kyoto.zip
```

#### ヤサカバス（手動対応）

ヤサカバスは公式GTFSデータが公開されていないため、以下の選択肢があります：

**オプションA**: 公式サイトから時刻表を取得して手動で入力（推奨）
- [ヤサカバス公式サイト](https://www.yasakabus.co.jp/) から樫原鴫谷〜桂御陵坂間の時刻表を確認
- 後述のスクリプトで手動入力

**オプションB**: 後回しにする（まず他3社で動作確認）

### 3. 環境変数の設定

```bash
cp backend/.env.example backend/.env
```

`backend/.env` の内容（デフォルトのままでOK）：
```env
DATABASE_URL=postgresql://busapp:busapp@db:5432/bus_timetable
CORS_ORIGINS=["http://localhost:5173"]
RATE_LIMIT_ENABLED=true
```

### 4. Docker Composeで起動

```bash
docker-compose up -d
```

初回起動時は以下が自動で行われます：
- PostgreSQLコンテナの起動
- バックエンド（FastAPI）のビルド・起動
- フロントエンド（React）の依存関係インストール・起動

起動確認：
```bash
docker-compose ps
# すべてのサービスが "Up" になっていることを確認
```

### 5. GTFSデータのインポート

```bash
# 京都市バス
docker-compose exec backend python scripts/gtfs_importer.py --operator kyoto_city --gtfs-zip /data/gtfs/kyoto_city.zip

# 京都バス
docker-compose exec backend python scripts/gtfs_importer.py --operator kyoto_bus --gtfs-zip /data/gtfs/kyoto_bus.zip

# 京阪京都交通
docker-compose exec backend python scripts/gtfs_importer.py --operator keihan_kyoto --gtfs-zip /data/gtfs/keihan_kyoto.zip
```

インポート完了まで数分かかります（データ量によります）。

### 6. アクセス

- **フロントエンド**: http://localhost:5173
- **バックエンドAPI**: http://localhost:8000
- **API ドキュメント**: http://localhost:8000/docs

### 7. 動作確認

1. ブラウザで http://localhost:5173 を開く
2. 出発停留所に「樫原鴫谷」と入力（オートコンプリートで候補が出る）
3. 到着停留所に「桂御陵坂」と入力
4. 「検索」ボタンをクリック
5. 京都市バス・京都バス・京阪京都交通の時刻表が時刻順に表示される

## トラブルシューティング

### ポートが既に使用されている

他のアプリケーションがポート 5173, 8000, 5432 を使用している場合：

`docker-compose.yml` のポート番号を変更：
```yaml
services:
  frontend:
    ports:
      - "3000:5173"  # 左側を変更（右側は変更不要）
```

### Docker Composeが起動しない

```bash
# ログを確認
docker-compose logs

# 再ビルド
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### GTFSインポートが失敗する

- ZIPファイルが正しい場所にあるか確認: `ls -la data/gtfs/`
- ZIPファイルが破損していないか確認
- Docker内からファイルが見えるか確認: `docker-compose exec backend ls /data/gtfs/`

## 停止・削除

```bash
# 停止
docker-compose stop

# 停止＋コンテナ削除
docker-compose down

# データベースのデータも削除
docker-compose down -v
```

## ヤサカバス対応

ヤサカバスのデータを手動で追加する方法は、別途手順書を作成します。
