# バーチャルバスガイドシステム

バーチャルキャラクターが位置情報に応じて観光ガイドを行うシステムのプロトタイプ。

## 機能

### Phase 1: 基本機能（現在実装中）
- ✅ WebSocket通信（バックエンド ⇄ フロントエンド）
- ✅ VOICEVOX連携による音声合成
- ✅ ボタンクリックでのガイド音声再生
- ✅ 位置情報取得（Geolocation API）
- ✅ バーチャルキャラクター表示

### Phase 2: 位置情報連携（予定）
- 位置情報のリアルタイム送信
- サーバー側での位置データ処理
- 位置ログ保存機能

### Phase 3: 自動ガイド（予定）
- ジオフェンシング
- マーカー検知
- 自動トリガーシステム

## 技術スタック

- **バックエンド**: Python 3.11+ / FastAPI / WebSocket
- **フロントエンド**: React 18 / TypeScript / Vite
- **音声合成**: VOICEVOX Engine
- **インフラ**: Docker / Docker Compose

## セットアップ

### 前提条件
- Docker Desktop がインストールされていること
- Git がインストールされていること

### 起動手順

1. リポジトリのクローン
```bash
git clone <repository-url>
cd bus-navi-demo
```

2. Docker環境の起動
```bash
docker-compose up -d
```

3. アクセス
- フロントエンド: http://localhost:3000
- バックエンドAPI: http://localhost:8000
- API ドキュメント: http://localhost:8000/docs
- VOICEVOX API: http://localhost:50021

### 初回起動時の注意
- VOICEVOX Engineの起動には時間がかかる場合があります（1-2分程度）
- バックエンドはVOICEVOXの起動を待機してから起動します

## 開発

### ログ確認
```bash
# すべてのサービスのログを表示
docker-compose logs -f

# 特定のサービスのログを表示
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f voicevox
```

### コンテナ内で作業
```bash
# バックエンドコンテナに入る
docker-compose exec backend bash

# フロントエンドコンテナに入る
docker-compose exec frontend sh
```

### テスト実行
```bash
# バックエンドのテスト
docker-compose exec backend pytest

# カバレッジ付きでテスト
docker-compose exec backend pytest --cov=app
```

### 停止と削除
```bash
# サービスを停止
docker-compose stop

# サービスを停止して削除
docker-compose down

# ボリュームも削除
docker-compose down -v
```

## プロジェクト構造

```
bus-navi-demo/
├── backend/              # バックエンドアプリケーション
│   ├── app/
│   │   ├── main.py      # FastAPIメインアプリ
│   │   ├── websocket.py # WebSocket通信
│   │   ├── voicevox.py  # VOICEVOX連携
│   │   └── location.py  # 位置情報処理
│   └── tests/           # テストコード
├── frontend/            # フロントエンドアプリケーション
│   └── src/
│       ├── components/  # Reactコンポーネント
│       ├── hooks/       # カスタムフック
│       └── App.tsx      # メインアプリ
├── docker-compose.yml   # Docker構成
└── README.md
```

## 使い方

1. ブラウザで http://localhost:3000 を開く
2. 位置情報の使用を許可
3. 定型メッセージボタンまたはカスタムメッセージでガイドを実行
4. バーチャルキャラクターが音声でガイドを行う

## トラブルシューティング

### VOICEVOX接続エラー
```bash
# VOICEVOXが起動しているか確認
curl http://localhost:50021/speakers

# VOICEVOXコンテナを再起動
docker-compose restart voicevox
```

### WebSocket接続エラー
- ブラウザのコンソールでエラーを確認
- バックエンドのログを確認: `docker-compose logs backend`
- ファイアウォール設定を確認

### 位置情報取得エラー
- ブラウザで位置情報の使用を許可しているか確認
- HTTPS環境で実行しているか確認（本番環境の場合）

## ライセンス

個人プロジェクト用
