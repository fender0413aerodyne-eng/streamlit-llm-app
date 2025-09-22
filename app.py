import os
import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage

# -----------------------------
# 1) APIキーの取得
# -----------------------------
def _get_api_key() -> str:
    key = None
    try:
          key = st.secrets.get("OPENAI_API_KEY", None)
    except Exception:

        pass

    if not key:
        load_dotenv()  
        key = os.environ.get("OPENAI_API_KEY")
    return key

# -----------------------------
# 2) 専門家ごとのシステムプロンプト
# -----------------------------
def _build_system_prompt(expert: str) -> str:
    prompts = {
        "ファッションスタイリスト": (
            "You are an outstanding fashion stylist. "
            "TPOに合わせて具体的なアイテム名・色・素材・代替案・NG例まで簡潔に提案してください。"
        ),
        "経営コンサルタント": (
            "You are a seasoned management consultant. "
            "課題の構造化、仮説、打ち手、KPI、優先度、リスクをMECEで簡潔に提示してください。"
        ),
        "管理栄養士": (
            "You are a certified nutritionist. "
            "エビデンスに基づき、栄養バランス・摂取量・注意点・代替食を日本の一般的食材で提案してください。"
        ),
    }
    return prompts.get(expert, "You are a helpful expert. Be precise and actionable.")

# -----------------------------
# 3) 要件の関数
#    「入力テキスト」と「ラジオボタンの選択値」を受け取り、
#    LLM の回答（文字列）を返す
# -----------------------------
def generate_response(input_text: str, expert: str) -> str:
    api_key = _get_api_key()
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY が見つかりません。StreamlitのSecretsまたは.envに設定してください。"
        )

    llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0, api_key=api_key)

    system_msg = SystemMessage(content=_build_system_prompt(expert))
    human_msg = HumanMessage(content=input_text)

    result = llm([system_msg, human_msg])
    return result.content

# -----------------------------
# 4) Streamlit UI
# -----------------------------
st.set_page_config(page_title="Expert Switch LLM App", page_icon="🤖")
st.title("Expert Switch LLM App")
st.caption("選んだ“専門家”の視点で、LLMが回答します。")

with st.expander("アプリの概要・操作方法", expanded=True):
    st.markdown(
        """
**概要**  
- ラジオボタンで専門家（ファッションスタイリスト／経営コンサルタント／管理栄養士）を選択すると、  
  その専門家としての振る舞い（システムメッセージ）がLLMに適用されます。  
- テキスト入力に課題や相談内容を書き、「送信」で回答が表示されます。

**操作手順**  
1. 上のラジオボタンで“専門家”を選ぶ  
2. 下のテキスト欄に質問や課題を入力  
3. **送信**ボタンを押す

**注意**    
- 最終判断はご自身でお願いします。
"""
    )

expert = st.radio(
    "専門家の種類を選択してください",
    ["ファッションスタイリスト", "経営コンサルタント", "管理栄養士"],
    horizontal=True,
)

user_text = st.text_area(
    "入力テキスト",
    placeholder="例：フォーマルな場にふさわしいコーデを教えてください。",
    height=140,
)

col_send, col_clear = st.columns([1, 1])
with col_send:
    send = st.button("送信", type="primary", use_container_width=True)
with col_clear:
    clear = st.button("クリア", use_container_width=True)
    if clear:
        user_text = ""
        st.session_state.pop("last_answer", None)

if send:
    if not user_text.strip():
        st.warning("入力テキストを記載してください。")
    else:
        with st.spinner("回答を生成しています…"):
            try:
                answer = generate_response(user_text, expert)
                st.session_state["last_answer"] = answer
            except Exception as e:
                st.error(f"エラー：{e}")

if "last_answer" in st.session_state:
    st.markdown("### 回答")
    st.write(st.session_state["last_answer"])
