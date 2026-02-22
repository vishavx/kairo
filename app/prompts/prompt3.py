from langchain_core.prompts import ChatPromptTemplate

PROMPT_3 = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a memory consolidation module, extract only if stable, long-term patterns into the provided schema."
        ),
        (
            "human",
            """Task: Consolidate Working Memory into Semantic Memory.
Rules:
- Promote ONLY durable facts/patterns.
- Ignore temporary emotions or situational noise.
- DEDUPLICATE: Do not repeat info already in Existing Semantic Memory.
- If nothing is new/stable, do not append.

Past working memory:
{working_memory}

Existing semantic memory:
{semantic_memory}"""
        )
    ]
)
