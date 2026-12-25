
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from app.core.settings import settings
from langfuse import Evaluation

judge_model = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=settings.google_api_key,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    temperature=0,
)


class JudgeResult(BaseModel):
    score: int = Field(
        ge=0,
        le=10,
        description="Evaluation score between 0 and 10.",
    )
    reasoning: str = Field(description="Brief explanation of the assigned score.")


JUDGE_PROMPT = """
You are an expert AI response evaluator.

Your task is to evaluate how closely the assistant's output
matches the expected output.

## Evaluation Guidelines

- Evaluate semantic similarity, factual accuracy, and coverage.
- Prioritize meaning over literal word matching.
- Accept paraphrases, synonyms, and equivalent terminology.
- Consider all distinct pieces of information in the expected output.
- Missing relevant information must reduce the score.
- Incorrect or contradictory information must significantly
  reduce the score.
- Do not reward verbosity or irrelevant additional information.

## Scoring Scale

- 10: Complete and accurate match.
- 8-9: Excellent match, with minor omissions.
- 6-7: Good match, but some relevant information is missing.
- 4-5: Partial match.
- 2-3: Poor match, with significant omissions or inaccuracies.
- 0-1: No meaningful match or fundamentally incorrect.

## Golden Rule

The higher the semantic and factual alignment with the
expected output, the higher the score.

## Evaluation Data

Question:
{input}

Expected output:
{expected_output}

Assistant output:
{output}
"""

prompt = ChatPromptTemplate.from_template(JUDGE_PROMPT)

judge_chain = prompt | judge_model.with_structured_output(JudgeResult)


async def llm_judge_evaluator(
    *,
    input,
    output,
    expected_output,
    **kwargs,
) -> Evaluation:
    """
    Evaluates a RAG response using an LLM-as-a-Judge.

    Returns a Langfuse Evaluation containing:
    - name: score name
    - value: score from 0 to 10
    - comment: evaluation reasoning
    """

    result: JudgeResult = await judge_chain.ainvoke(
        {
            "input": (input.get("input", "") if isinstance(input, dict) else input),
            "expected_output": expected_output,
            "output": output,
        }
    )

    return Evaluation(
        name="answer_quality",
        value=result.score,
        comment=result.reasoning,
    )
