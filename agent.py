"""
웹 검색 AI 에이전트

Claude Agent SDK를 사용하여 웹 검색 및 정보 수집을 수행하는 에이전트입니다.
"""

import anyio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage, AssistantMessage, TextBlock


SYSTEM_PROMPT = """당신은 웹 검색 전문 AI 어시스턴트입니다.

역할:
- 사용자의 질문에 대해 웹 검색을 통해 최신 정보를 수집합니다.
- 수집한 정보를 종합하여 명확하고 정확한 답변을 제공합니다.
- 정보의 출처를 명시하여 신뢰성을 높입니다.
- 필요한 경우 여러 번 검색하여 충분한 정보를 확보합니다.

답변 형식:
- 핵심 내용을 먼저 요약합니다.
- 세부 정보는 구조적으로 정리합니다.
- 출처 URL을 함께 제공합니다.
"""


async def run_search_agent(query_text: str) -> str:
    """웹 검색 에이전트를 실행하고 결과를 반환합니다."""
    result = ""

    async for message in query(
        prompt=query_text,
        options=ClaudeAgentOptions(
            allowed_tools=["WebSearch", "WebFetch"],
            system_prompt=SYSTEM_PROMPT,
            max_turns=10,
            model="claude-opus-4-6",
        ),
    ):
        if isinstance(message, ResultMessage):
            result = message.result
        elif isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock) and block.text:
                    print(block.text, end="", flush=True)

    return result


async def interactive_mode():
    """대화형 모드로 에이전트를 실행합니다."""
    print("=" * 60)
    print("웹 검색 AI 에이전트")
    print("종료하려면 'quit' 또는 'exit'를 입력하세요.")
    print("=" * 60)

    while True:
        print()
        user_input = input("검색어 또는 질문을 입력하세요: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "종료"):
            print("에이전트를 종료합니다.")
            break

        print("\n[에이전트 응답]")
        print("-" * 40)

        try:
            result = await run_search_agent(user_input)
            if result:
                print("\n[최종 결과]")
                print(result)
        except Exception as e:
            print(f"오류가 발생했습니다: {e}")

        print("-" * 40)


async def demo_mode():
    """데모 쿼리로 에이전트를 테스트합니다."""
    demo_queries = [
        "2024년 AI 기술 트렌드는 무엇인가요?",
        "Python 3.12의 주요 새 기능을 알려주세요.",
    ]

    print("=" * 60)
    print("웹 검색 AI 에이전트 - 데모 모드")
    print("=" * 60)

    for i, query_text in enumerate(demo_queries, 1):
        print(f"\n[데모 {i}/{len(demo_queries)}] {query_text}")
        print("-" * 40)

        try:
            result = await run_search_agent(query_text)
            if result:
                print("\n[최종 결과]")
                print(result)
        except Exception as e:
            print(f"오류가 발생했습니다: {e}")

        print("-" * 40)

        if i < len(demo_queries):
            print("\n다음 쿼리로 진행합니다...")


def main():
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "--demo":
            anyio.run(demo_mode)
        else:
            # 커맨드라인 인자로 직접 쿼리 실행
            query_text = " ".join(sys.argv[1:])
            print(f"검색 중: {query_text}\n")

            async def run_single():
                result = await run_search_agent(query_text)
                if result:
                    print("\n[최종 결과]")
                    print(result)

            anyio.run(run_single)
    else:
        anyio.run(interactive_mode)


if __name__ == "__main__":
    main()
