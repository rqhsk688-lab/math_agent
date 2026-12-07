import streamlit as st
import os
from agent_logic import run_agent_sync, setup_environment

# --- ページ基本設定 ---
st.set_page_config(
    page_title="数学的特徴 & 注目度判定 Agent",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- カスタム CSS (UIカスタマイズ用) ---
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E88E5;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #555555;
        margin-bottom: 1.5rem;
    }
    .rank-card {
        padding: 1.2rem;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
        color: white;
        margin-bottom: 1rem;
    }
    .rank-A { background-color: #4CAF50; }
    .rank-B { background-color: #2196F3; }
    .rank-C { background-color: #FF9800; }
    .rank-D { background-color: #9E9E9E; }
    .result-box {
        background-color: #F8F9FA;
        border-left: 5px solid #1E88E5;
        padding: 1.2rem;
        border-radius: 5px;
        font-size: 1.05rem;
        line-height: 1.6;
        color: #333;
    }
</style>
""", unsafe_allow_html=True)

# --- サイドバー (設定領域) ---
with st.sidebar:
    st.header("⚙️ 設定")
    
    gcp_project = st.text_input(
        "GCP Project ID",
        value=os.environ.get("GOOGLE_CLOUD_PROJECT", "project-ee6e4907-28fa-4f1b-9c9")
    )
    gcp_location = st.text_input(
        "GCP Location",
        value=os.environ.get("GOOGLE_CLOUD_LOCATION", "asia-northeast1")
    )
    model_name = st.selectbox(
        "使用モデル",
        options=["gemini-3.5-flash", "gemini-1.5-pro", "gemini-1.5-flash"],
        index=0
    )
    
    # 環境変数の更新
    setup_environment(gcp_project, gcp_location)
    
    st.markdown("---")
    st.markdown("### 💡 このアプリについて")
    st.write("""
    **SequentialAgent 構成:**
    1. **`prime_agent`**: Pythonコードで素数判定
    2. **`search_agent`**: Google検索で数学的性質調査
    3. **`evaluator_agent`**: 結果を総合評価しA〜Dランク判定
    """)

# --- メインコンテンツ ---
st.markdown('<div class="main-title">🧮 数学的特徴 & 注目度判定 Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">指定した整数について、素数判定・Google検索による性質分析・ランク評価を自動で行います。</div>', unsafe_allow_html=True)

# サンプル入力ボタン
st.markdown("**クイックサンプル:**")
col_s1, col_s2, col_s3, col_s4 = st.columns(4)

default_prompt = "整数の１３について数学的な特徴を調べて、注目度を判断してください"

if col_s1.button("🔢 13 を分析"):
    st.session_state["query_input"] = "整数の１３について数学的な特徴を調べて、注目度を判断してください"
if col_s2.button("🔢 28 を分析"):
    st.session_state["query_input"] = "整数の２８について数学的な特徴を調べて、注目度を判断してください"
if col_s3.button("🔢 7 を分析"):
    st.session_state["query_input"] = "整数の７について数学的な特徴を調べて、注目度を判断してください"
if col_s4.button("🔢 12 を分析"):
    st.session_state["query_input"] = "整数の１２について数学的な特徴を調べて、注目度を判断してください"

current_input = st.session_state.get("query_input", default_prompt)

# 入力フォーム
query = st.text_area("分析指示・質問を入力してください:", value=current_input, height=100)

if st.button("🚀 分析を開始する", type="primary", use_container_width=True):
    if not query.strip():
        st.warning("質問を入力してください。")
    else:
        with st.spinner("🤖 Agent チームが分析中... (素数判定 ➔ Web検索 ➔ 総合評価)"):
            try:
                # イベントループ安全な同期ラッパー関数の呼び出し
                result, raw_text = run_agent_sync(query, model_name=model_name)
                
                if result:
                    st.success("分析が完了しました！")
                    
                    tab1, tab2, tab3 = st.tabs(["📊 評価結果", "🔍 生の出力データ", "🛠 UI変更ガイド"])
                    
                    with tab1:
                        col1, col2 = st.columns([1, 3])
                        
                        rank = result.rank.upper().strip()
                        rank_class = f"rank-{rank}" if rank in ["A", "B", "C", "D"] else "rank-D"
                        
                        with col1:
                            st.markdown(f"""
                            <div class="rank-card {rank_class}">
                                <h3 style="margin:0; font-size:1.2rem; color:white;">注目度ランク</h3>
                                <h1 style="margin:0; font-size:3.5rem; color:white;">{rank}</h1>
                            </div>
                            """, unsafe_allow_html=True)
                            
                        with col2:
                            st.subheader("📝 分析要約 & 評価理由")
                            st.markdown(f'<div class="result-box">{result.statement}</div>', unsafe_allow_html=True)
                    
                    with tab2:
                        st.subheader("LLM からの生の JSON 応答")
                        st.json(raw_text)
                        
                    with tab3:
                        st.info("""
                        **UI カスタマイズのヒント:**
                        - `app.py` の `<style>` タグ部分を編集することで、カードの色やフォントサイズを自由に変更できます。
                        - 結果表示部分 (`st.columns` や `st.markdown`) を変更して、レイアウトを調整可能です。
                        """)
                else:
                    st.error(raw_text)
                    
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
