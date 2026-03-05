# Meeting Action Extractor

会議メモや議事録を保存し、AIでアクションアイテムとフォローアップ担当を抽出するバックエンドです。

## 30秒で伝わる要点

- 何を解くか: 会議後のタスク漏れと担当曖昧化を減らす。
- 何を実装したか: 議事録保存、AI抽出、結果再取得、テスト、Docker、CI を最小構成で完成させた。
- 学生としての強み: 「便利ツール」で終わらせず、再実行・監査しやすいデータ分離を入れている。

## 面接での60秒説明テンプレ

1. 課題: 会議の決定事項が文章のまま残り、実行に移るまで時間がかかる。  
2. 設計: 議事録原文と抽出結果を別テーブルにして、抽出ロジックの再実行を可能にした。  
3. 技術選択: FastAPI + SQLAlchemy で API を作り、AI は `mock/openai` 切替で開発と本番を両立した。  
4. 成果: 小規模でも実務の運用フローに繋がる構造化データを返せるようにした。

面接で話す補助資料は [docs/INTERVIEW_GUIDE.md](./docs/INTERVIEW_GUIDE.md) に整理しています。

## 設計思想

会議本文そのものと抽出結果を分けることで、監査証跡を残しつつ再実行可能にしました。業務オペレーション系の設計として説明しやすい構成です。

### なぜこの設計にしたのか

- ルーティング、ユースケース、永続化、AI呼び出しを分離して、責務を明確にするため。
- `mock` と `openai` を切り替えられるようにして、ローカル開発と本番連携を両立するため。
- 解析結果を元データと別テーブルで持ち、再生成と監査をしやすくするため。
- 認証、例外整形、入力制約を最初から入れ、実務に近い非機能要件まで示すため。

## 技術スタック

- Python 3.11+
- FastAPI
- SQLAlchemy 2.x
- SQLite（`DATABASE_URL` を差し替えれば Postgres に移行可能）
- OpenAI互換API / mock provider
- Pytest / Ruff / Black / Mypy
- Docker / GitHub Actions

## ディレクトリ構成

```text
.
├── .env.example
├── .github/workflows/ci.yml
├── app
│   ├── api/routes.py
│   ├── core/config.py
│   ├── core/errors.py
│   ├── core/security.py
│   ├── db.py
│   ├── main.py
│   ├── models.py
│   ├── repositories.py
│   ├── schemas.py
│   └── services
│       ├── ai.py
│       └── domain.py
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── README.md
└── tests
    ├── conftest.py
    ├── test_health.py
    └── test_workflow.py
```

## API概要

- `POST /meetings`: 会議記録を登録
- `GET /meetings/{id}`: 会議記録を取得
- `POST /meetings/{id}/extract-actions`: AI解析を実行
- `GET /meetings/{id}/analysis`: 解析結果を取得

## 最小実装コード例

```python
@router.post(
    "/meetings/{record_id}/extract-actions",
    response_model=schemas.MeetingAnalysisResponse,
    dependencies=[Depends(verify_internal_api_key)],
)
def analyze_record(
    record_id: str,
    service: MeetingService = Depends(get_service),
) -> schemas.MeetingAnalysisResponse:
    return service.extract_actions(record_id)
```

## ローカル起動

```bash
cp .env.example .env
make install
make run
```

Dockerでも起動できます。

```bash
cp .env.example .env
docker compose up --build
```

デフォルトでは `AI_PROVIDER=mock` のため、外部AIキーなしで動作確認できます。

## テスト

```bash
make test
make lint
make typecheck
```

## セキュリティ配慮

- 議事録は業務情報を含む想定のため、外部公開を避ける前提で内部APIキー認証に限定する。
- AIプロバイダはタイムアウト付きHTTPクライアントで呼び、長時間ハングを防ぐ。
- 入力サイズの制限により、長大なログ貼り付けでのリソース圧迫を避ける。

## エラーハンドリング設計

- 抽出失敗時も元の議事録は保持し、再実行できるよう解析結果だけを再生成する。
- 未存在会議の解析要求は 404 とし、曖昧な 200/204 を返さない。

## CI

GitHub Actions で以下を実行します。

- `ruff check .`
- `black --check .`
- `mypy app tests`
- `pytest`

## サンプルリクエスト

```bash
curl -X POST http://localhost:8000/meetings \
  -H "Content-Type: application/json" \
  -H "X-Internal-API-Key: dev-internal-key" \
  -d '{
  "title": "Sprint planning",
  "organizer_email": "pm@example.com",
  "transcript": "Alice will update the onboarding copy by Friday. Bob will review the analytics dashboard next Tuesday."
}'
```

## READMEテンプレとして使う場合の章立て

- 背景 / 課題設定
- コンセプト
- 設計思想
- 技術スタック
- ディレクトリ構成
- ローカル起動手順
- API仕様
- テスト / CI
- セキュリティ
- 今後の拡張
