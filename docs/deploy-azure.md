# Giftia を Azure にデプロイする手順

画面（Next.js）を Azure の **Web アプリ**に、API（FastAPI）を Azure の **関数アプリ**に載せる手順です。
送り先は、講師の配布表にある**この班の** BE（関数アプリ）・FE（Web アプリ）のリソースです。

| 項目 | 値 |
|---|---|
| 送り元の GitHub リポジトリ | [Otagiri-Y/20261104_step3-1_12](https://github.com/Otagiri-Y/20261104_step3-1_12)（`https://github.com/Otagiri-Y/20261104_step3-1_12.git`） |
| 送るブランチ | `main` |
| API のフォルダ | `backend/` |
| 画面のフォルダ | `giftia-frontend/` |

- コード側の準備（`backend/function_app.py`・`backend/host.json`・`.github/workflows/deploy-*.yml`）は済んでいます
- この文書の手順は、すべて**人が** Azure ポータルと GitHub の画面で行います
- **DB のパスワードは、関数アプリの環境変数にだけ入れます。** GitHub・この文書・Slack・画面写真には残しません（AGENTS.md「絶対に守ること」）

## 全体の流れ

| 順 | やること | どこで |
|---|---|---|
| 0 | 始める前の確認 | 配布表・チーム |
| 1 | デプロイ用のコードを GitHub の main に入れる | GitHub |
| 2 | 関数アプリ（API）の設定 | Azure ポータル |
| 3 | Web アプリ（画面）の設定 | Azure ポータル |
| 4 | GitHub に鍵と名前を入れる | GitHub |
| 5 | 送る（API → 画面の順） | GitHub Actions |
| 6 | 確かめる | ブラウザ |

API を先に用意するのは、画面を組み立てるときに API の住所が要るためです。

## 0. 始める前の確認

1. **チームで合意する**：班のアプリに送ると、班の本番 URL の中身が入れ替わります。誰が・いつ送るかを決めて共有します
2. **配布表で名前を確かめる**：この班の BE リソース名（関数アプリ）・FE リソース名（Web アプリ）・DB の接続情報
3. **デプロイ センターを使わない**：Azure の「デプロイ センター」で GitHub をつなぐと、Azure が自分の指示書を main に直接足します。この班は指示書を用意してあるので、デプロイ センターは使わず「発行プロファイル」（手順 2-5・3-4）で送ります。すでにデプロイ センターが別のリポジトリにつながっていたら、止めてチームに相談します

## 1. デプロイ用のコードを main に入れる

- リポジトリ `Otagiri-Y/20261104_step3-1_12` で、ブランチ `feature/deploy-azure` の PR をレビューしてマージします
- この PR には、範囲B②（カード・商品詳細）③（計測）の変更も入っています（GitHub の main にまだ入っていなかったため）

## 2. 関数アプリ（API）の設定

Azure ポータル（portal.azure.com）の検索欄に「関数アプリ」と入れ、この班の BE リソースを開きます。毎回、いちばん上のアプリ名が合っているか確かめます。

1. **概要を確かめる**：プランが「フレックス従量課金（Flex Consumption）」、OS が Linux、ランタイムが Python 3.11。右上の「既定のドメイン」をコピーのマークで写して控えます（例：`xxxx.azurewebsites.net`）
2. **基本認証をオンにする**：設定 → 構成 → 全般設定 → 「SCM 基本認証の発行資格情報」にチェック → 下の Apply
3. **環境変数（DB の接続情報）を入れる**：設定 → 環境変数 → アプリ設定 → ＋追加。値は配布表からコピーし、前後に空白を入れません。1行ずつ右の欄の Apply、最後に画面いちばん下の Apply → Confirm

   | 名前 | 値 |
   |---|---|
   | `DB_HOST` | 配布表のホスト名（〜.mysql.database.azure.com） |
   | `DB_PORT` | `3306` |
   | `DB_NAME` | 班の DB 名 |
   | `DB_USER` | 配布表のユーザー名 |
   | `DB_PASSWORD` | 配布表のパスワード（画面共有に映さない） |

   `CORS_ORIGINS` は入れません（次の 2-4 で Azure の入口に任せます。両方に入れると許可が二重になり、ブラウザに断られます）。最初からある `AzureWebJobsStorage` などの設定は消しません
4. **CORS に画面の住所を入れる**：左メニューの検索欄に「CORS」→ Allowed Origins に `https://（Web アプリの既定のドメイン）`（末尾に / を付けない）→ Save。Web アプリの住所は手順 3-1 で控えたものを使います
5. **発行プロファイルを取る**：概要の上の「発行プロファイルの取得」でファイルを保存します。中身は手順 4 で GitHub の Secrets に貼り、貼ったらファイルは消します

## 3. Web アプリ（画面）の設定

ポータルの検索欄に「App Service」と入れ、この班の FE リソースを開きます。

1. **概要を確かめる**：ランタイムが Node 24 LTS、OS が Linux。「既定のドメイン」を写して控えます
2. **基本認証をオンにする**：設定 → 構成 → 全般設定 → 「SCM 基本認証の発行資格情報」にチェック → Apply
3. **起動のコマンドを入れる**：設定 → 構成 → スタック設定 → スタートアップ コマンドに次の1行 → Apply

   ```
   node node_modules/next/dist/bin/next start
   ```

   `SCM_DO_BUILD_DURING_DEPLOYMENT` は入れません（Azure がもう一度組み立てて、API の住所のない画面で上書きするため）
4. **発行プロファイルを取る**：概要の上の「発行プロファイルの取得」でファイルを保存します

## 4. GitHub に鍵と名前を入れる

リポジトリ [Otagiri-Y/20261104_step3-1_12](https://github.com/Otagiri-Y/20261104_step3-1_12) の Settings → Secrets and variables → Actions で入れます（Settings が見えないときは、リポジトリの持ち主に頼みます）。

| 種類 | 名前 | 値 |
|---|---|---|
| Secrets | `AZURE_FUNCTIONAPP_PUBLISH_PROFILE` | 関数アプリの発行プロファイルの中身（全部） |
| Secrets | `AZURE_WEBAPP_PUBLISH_PROFILE` | Web アプリの発行プロファイルの中身（全部） |
| Variables | `AZURE_FUNCTIONAPP_NAME` | 関数アプリの名前 |
| Variables | `AZURE_WEBAPP_NAME` | Web アプリの名前 |
| Variables | `NEXT_PUBLIC_API_URL` | `https://（関数アプリの既定のドメイン）`（末尾の / と /api は付けない） |

`NEXT_PUBLIC_API_URL` はブラウザに配られる値なので Variables に入れます。DB の接続情報は、GitHub には入れません。

## 5. 送る

1. Actions → 「Deploy API (Azure Functions)」→ Run workflow（main）。テスト → zip → 送る、が緑になるまで待ちます（数分）
2. Actions → 「Deploy Web (App Service)」→ Run workflow（main）。lint → build → 送る、が緑になるまで待ちます（5〜8分）

これ以降は、main に `backend/` の変更が入ると API が、`giftia-frontend/` の変更が入ると画面が、自動で送り直されます。

## 6. 確かめる

- [ ] `https://（関数アプリの既定のドメイン）/api/v1/health` が `{"status":"ok","products":8000}` を返す（1回目は起動待ちで十数秒かかる）
- [ ] `https://（Web アプリの既定のドメイン）` で、シーン「送別」で検索して候補が出る
- [ ] ブラウザの F12 →「コンソール」に、赤い CORS のエラーがない
- [ ] F12 →「ネットワーク」で、呼び先が `localhost` ではなく関数アプリの住所になっている
- [ ] 商品詳細を開き、「カートに入れる」を押すと案内が出る（計測の記録が班の DB の `site_event_log` に残る）

## 困ったとき

まずログを見ます。指示書は GitHub の Actions → 赤い実行 → 赤い手順、API は関数アプリの「ログ ストリーム」、画面は Web アプリの「ログ ストリーム」。

| 症状 | 原因と直し方 |
|---|---|
| Actions が「Variables に NEXT_PUBLIC_API_URL がありません」で止まる | 手順 4 の Variables を入れ忘れ |
| 送る手順で 401 Unauthorized | 基本認証がオフ（2-2・3-2）か、発行プロファイルが古い。取り直して Secrets を入れ直す |
| `/api/v1/health` が 404 | `backend/host.json` の `routePrefix` が空になっているか。`/api/api/v1/health` になっていないか |
| `/api/v1/health` が 503「データベースの設定が見つかりません」 | 環境変数（2-3）の名前の打ち間違い・入れ忘れ |
| `/api/v1/health` が 503「データベースに接続できません」 | 値の誤り（パスワードの前後の空白など）か、DB 側で Azure からの接続が許可されていない。後者は講師に確認 |
| API が ModuleNotFoundError で起動しない | 指示書の `remote-build: true` が消えていないか |
| 画面が「Application Error」 | スタートアップ コマンド（3-3）が空か `npm start` のまま |
| 画面は出るが検索が失敗し、呼び先が localhost | Variables を入れる前に組み立てた。「Deploy Web」を Run workflow で組み立て直す |
| 検索で CORS のエラー | 2-4 の住所が画面の住所と一字一句同じか（https:// あり・末尾の / なし） |
| 「multiple values」と出る | 許可が二重。関数アプリの環境変数に `CORS_ORIGINS` を入れていたら消す |
