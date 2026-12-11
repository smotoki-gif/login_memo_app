# ログイン付き連絡先メモアプリ (login_memo_app)

Flask と SQLite で作成した、ログイン機能付きのシンプルな連絡先メモアプリです。

## 機能
- ログイン / ログアウト（セッション管理）
- 名前・メールアドレスの登録と一覧表示（SQLite 保存）

## ローカルでの起動方法

```bash
# 1. 仮想環境の作成と有効化
python3 -m venv venv
source venv/bin/activate

# 2. 依存パッケージのインストール
pip install -r requirements.txt

# 3. アプリの起動
python app.py
```

起動後、ブラウザで `http://localhost:5000` にアクセスしてください。
