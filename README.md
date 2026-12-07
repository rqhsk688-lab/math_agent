# 🧮 数学的特徴 & 注目度判定 Agent Web アプリ

Google ADK (`google.adk`) の 3 つのエージェント（素数判定・Google検索・総合評価）を統合した **Streamlit Web アプリケーション** です。

---

## 📁 フォルダ構成

```
math_agent_app/
├── app.py              # メインの Streamlit UI アプリケーション
├── agent_logic.py      # ADK Agent の構築・非同期実行ロジック
├── requirements.txt    # 必要ライブラリ一覧
└── README.md           # 本ドキュメント
```

---

## 🚀 起動手順

### 1. 依存ライブラリのインストール
```bash
pip install -r requirements.txt
```

### 2. アプリの起動

#### ローカル環境の場合:
```bash
streamlit run app.py
```
起動後、ブラウザで `http://localhost:8501` が自動的に開きます。

#### GCP 上の Colab の場合:
Colab 上で起動する場合は、`localtunnel` や `pyngrok` を使って公開URLを発行できます。
```python
!pip install -r requirements.txt
!npm install -g localtunnel

# バックグラウンドで Streamlit 起動
import subprocess
subprocess.Popen(["streamlit", "run", "app.py", "--server.port", "8501"])

# 公開URL発行
!npx localtunnel --port 8501
```

---

## 🎨 UI カスタマイズ方法
`app.py` ファイル内の以下の部分を調整することで、デザインを簡単に変更できます。

- **CSS デザインの変更**: `app.py` 内の `<style>` ブロック（16行目〜45行目あたり）で、ランクカードの色（`.rank-A`, `.rank-B` など）やフォントサイズを自由に修正できます。
- **レイアウトの変更**: `st.columns` や `st.tabs` の構造を変更することで、コンポーネントの位置や表示項目を追加・削除できます。
