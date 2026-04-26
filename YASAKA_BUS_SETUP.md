# ヤサカバス対応手順

ヤサカバスは公式にGTFS-JPデータを公開していないため、手動でデータを入力する必要があります。

## 手順

### 1. ヤサカバスの公式サイトから時刻表を取得

[ヤサカバス公式サイト](https://www.yasakabus.co.jp/) から以下を確認：

1. 路線検索で「樫原鴫谷」→「桂御陵坂」を検索
2. 該当する路線の時刻表をメモ
3. 平日・土休日の区別を確認

### 2. CSVファイルの作成

`data/manual/yasaka_timetable.csv` を作成します（サンプルは `yasaka_timetable.csv.example` を参照）。

```bash
cp data/manual/yasaka_timetable.csv.example data/manual/yasaka_timetable.csv
```

#### CSVフォーマット

```csv
route_name,trip_headsign,departure_stop,arrival_stop,departure_time,arrival_time,service_type,days_of_week
11,桂坂中央,樫原鴫谷,桂御陵坂,06:30,06:38,平日,月火水木金
11,桂坂中央,樫原鴫谷,桂御陵坂,08:00,08:08,土休日,土日
```

#### フィールド説明

| フィールド | 説明 | 例 |
|-----------|------|-----|
| `route_name` | 路線番号 | `11` |
| `trip_headsign` | 行先 | `桂坂中央` |
| `departure_stop` | 出発停留所名 | `樫原鴫谷` |
| `arrival_stop` | 到着停留所名 | `桂御陵坂` |
| `departure_time` | 出発時刻（HH:MM） | `06:30` |
| `arrival_time` | 到着時刻（HH:MM） | `06:38` |
| `service_type` | 運行タイプ | `平日` または `土休日` |
| `days_of_week` | 運行曜日（メモ用） | `月火水木金` または `土日` |

### 3. データのインポート

Docker Composeが起動している状態で、以下を実行：

```bash
docker-compose exec backend python scripts/yasaka_manual_importer.py
```

成功すると以下のように表示されます：

```
=== Importing Yasaka Bus (manual data) ===
  Source: /app/../data/manual/yasaka_timetable.csv
  Created operator: ヤサカバス
  Registered 2 stops
  Registered 1 routes
  Registered 2 service calendars
  Done! Imported 12 trips for Yasaka Bus
```

### 4. 動作確認

ブラウザで http://localhost:5173 を開き、検索してみてください。
ヤサカバスの時刻表も表示されるはずです。

## 時刻表の調べ方（参考）

### オプション1: ヤサカバス公式サイト

1. [ヤサカバス公式サイト](https://www.yasakabus.co.jp/) にアクセス
2. 「路線バス」→「時刻表検索」
3. 「樫原鴫谷」で検索
4. 該当する路線の時刻表を確認
5. 各便の出発・到着時刻をCSVに記入

### オプション2: Googleマップ

1. Googleマップで「樫原鴫谷」を検索
2. 「経路」→「公共交通機関」
3. 目的地に「桂御陵坂」を入力
4. 表示されたバス便の中からヤサカバスを探す
5. 時刻をCSVに記入

### オプション3: バス停の時刻表を直接確認

樫原鴫谷バス停に掲示されている時刻表を写真に撮るか、メモを取る。

## 注意事項

- **正確性**: 手動入力のため、誤りがないよう注意してください
- **更新**: ダイヤ改正があった場合は、CSVを手動で更新して再インポートが必要です
- **データ量**: 全時間帯を入力する必要はありません。よく使う時間帯のみでもOKです

## トラブルシューティング

### インポートエラーが出る

- CSVのフォーマットが正しいか確認（ヘッダー行が必須）
- 文字コードがUTF-8になっているか確認
- カンマ区切りになっているか確認（タブ区切りは不可）

### 停留所名が一致しない

検索時に使う停留所名は、CSVで指定した名前と完全一致する必要があります。
例: CSV では `樫原鴫谷` と入力した場合、検索時も `樫原鴫谷` で検索してください。

### データを修正したい

1. `yasaka_timetable.csv` を修正
2. データベースからヤサカバスのデータを削除（SQL実行）:
   ```bash
   docker-compose exec db psql -U busapp -d bus_timetable -c "DELETE FROM stop_times WHERE trip_id IN (SELECT id FROM trips WHERE operator_id = (SELECT id FROM operators WHERE operator_key = 'yasaka'));"
   docker-compose exec db psql -U busapp -d bus_timetable -c "DELETE FROM trips WHERE operator_id = (SELECT id FROM operators WHERE operator_key = 'yasaka');"
   docker-compose exec db psql -U busapp -d bus_timetable -c "DELETE FROM routes WHERE operator_id = (SELECT id FROM operators WHERE operator_key = 'yasaka');"
   docker-compose exec db psql -U busapp -d bus_timetable -c "DELETE FROM stops WHERE operator_id = (SELECT id FROM operators WHERE operator_key = 'yasaka');"
   docker-compose exec db psql -U busapp -d bus_timetable -c "DELETE FROM calendar WHERE operator_id = (SELECT id FROM operators WHERE operator_key = 'yasaka');"
   ```
3. 再インポート: `docker-compose exec backend python scripts/yasaka_manual_importer.py`

または、データベース全体をリセット：
```bash
docker-compose down -v
docker-compose up -d
# 全社のGTFSデータを再インポート
```
