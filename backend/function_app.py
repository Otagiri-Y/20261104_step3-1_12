"""Azure Functions（関数アプリ）の入り口。

手元では `uvicorn app.main:app` で動かす FastAPI を、Azure の関数アプリでもそのまま動かすための薄い包み。
ルート（/api/v1/...）は FastAPI 側のものをそのまま使う（host.json で関数アプリの /api の付け足しを外している）。
DB の接続情報は、関数アプリの「環境変数（アプリ設定）」に人が入れる。このファイルやリポジトリには書かない。
"""
import azure.functions as func

from app.main import app as fastapi_app

# 認証はかけない（画面から誰でも呼べる API。書き込みは計測の記録だけ）
app = func.AsgiFunctionApp(app=fastapi_app, http_auth_level=func.AuthLevel.ANONYMOUS)
