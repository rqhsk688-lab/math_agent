import os
import math
import asyncio
from pydantic import BaseModel, Field
from typing import List, Optional, Tuple
from google.genai import types

import google.adk
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.agents.sequential_agent import SequentialAgent

def setup_environment(project_id: str = "project-ee6e4907-28fa-4f1b-9c9", location: str = "asia-northeast1"):
    """環境変数の初期化設定"""
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
    os.environ["GOOGLE_CLOUD_LOCATION"] = location
    os.environ["GCP_PROJECT"] = project_id
    os.environ["GCP_LOCATION"] = location

# 初期環境変数セット
setup_environment()

# --- Pydantic Data Schemas ---
class PrimeResult(BaseModel):
    num: int = Field(description="素数かどうかを調べる整数")
    is_prime: bool = Field(description="素数であればTrue、素数でなければFalseを返す")
    reason: str = Field(description="思考過程")

class SearchResult(BaseModel):
    num: int = Field(description="数学的な性質を調べる対象となる整数")
    details: str = Field(description="検索結果")

class EvaluateResult(BaseModel):
    rank: str = Field(description="調べた結果を踏まえた評価。A,B,C,Dで表される")
    statement: str = Field(description="総合判定の理由とまとめ")

# --- Custom Tools ---
def prime_num(num: int) -> Tuple[bool, int]:
    """与えられた整数が素数かどうか判定するツール"""
    if num < 2:
        return False, num
    for i in range(2, int(math.sqrt(num)) + 1):
        if (num % i) == 0:
            return False, num
    return True, num

google_search = GoogleSearchTool(bypass_multi_tools_limit=True)

# --- Agents Definition ---
prime_agent = Agent(
    name="prime_agent",
    model="gemini-3.5-flash",
    description="素数かどうかを判定し、構造化データを返すエージェント",
    instruction="与えられた数が素数かどうかを、prime_num toolを使って判断し、指定されたフォーマットで出力してください。",
    tools=[prime_num],
    output_schema=PrimeResult
)

search_agent = Agent(
    name="search_agent",
    model="gemini-3.5-flash",
    description="数の性質を調べ、構造化データを返すエージェント",
    instruction="""与えられた数の性質をgoogle検索を使って調べ、必ず、その検索結果を要約した文書をつくり、指定されたフォーマットで出力してください。
以下の数の性質について、よく調べてください。
・完全数
・フィボナッチ数
・三角数
・そのほかの特徴的な性質""",
    tools=[google_search],
    output_schema=SearchResult
)

evaluator_agent = Agent(
    name="evaluator_agent",
    model="gemini-3.5-flash",
    instruction="""あなたは、最終評価を行い、指定されたフォーマットで出力するagentです。
これまでのprime_agentとsearch_agentの回答をふまえて、以下の＜基準＞に従って、その数の注目度を判断してください。
さらに、prime_agentとsearch_agentの回答を400字以内で要約してください。
＜基準＞
・素数であり、かつ、素数以外の他の数学的な性質を２つ以上持っている場合は、Aランク
・素数であり、かつ、素数以外の数学的な性質を１つ持つ場合は、Bランク
・素数であるが、他の数学的な性質がない場合は、Cランク
・素数でもなく、他の数学的な性質も持たない場合は、Dランク""",
    output_schema=EvaluateResult
)

root_agent = SequentialAgent(
    name="root_agent",
    sub_agents=[prime_agent, search_agent, evaluator_agent]
)

# --- Execution Function ---
async def ask_agent(query: str, model_name: str = "gemini-3.5-flash") -> Tuple[Optional[EvaluateResult], str]:
    """エージェントを実行して結果を返す"""
    prime_agent.model = model_name
    search_agent.model = model_name
    evaluator_agent.model = model_name
    
    runner = InMemoryRunner(agent=root_agent)
    user_id = 'default_user'
    session_id = 'default_session'

    try:
        await runner.session_service.create_session(
            app_name=runner.app_name,
            user_id=user_id,
            session_id=session_id
        )
    except Exception:
        pass

    message = types.Content(role="user", parts=[types.Part.from_text(text=query)])
    final_response_text = ""

    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
        if event.is_final_response():
            current = ""
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        current += part.text
            if current:
                final_response_text = current

    if not final_response_text:
        return None, "応答が得られませんでした。"

    try:
        results = EvaluateResult.model_validate_json(final_response_text)
        return results, final_response_text
    except Exception as e:
        return None, f"JSON解析エラー: {e}\n\n生の応答:\n{final_response_text}"

def run_agent_sync(query: str, model_name: str = "gemini-3.5-flash") -> Tuple[Optional[EvaluateResult], str]:
    """Streamlit 等のマルチスレッド再実行環境に対応した安全な同期実行ラッパー"""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(ask_agent(query, model_name))
