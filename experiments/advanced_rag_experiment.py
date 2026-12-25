from app.core.langfuse import langfuse
from app.services.advanced_rag_store import advanced_rag_store
from app.services.chat import chat
from experiments.datasets.basic_scenarios import DATA_SET, DatasetItem
from experiments.evaluators.llm_judge import llm_judge_evaluator


async def task(*, item: DatasetItem, **kwargs) -> str:
    with langfuse.start_as_current_observation(
        as_type="span",
        name="advanced_rag_experiment",
        input={"query": item["input"]},
    ) as root_trace:

        query: str = item["input"]
        documents = await advanced_rag_store.query_documents(query=query)
        llm_response = await chat.query_llm(prompt=query, context=documents)

        response = {
            "response": llm_response,
            "references": [
                {"content": doc.page_content, "metadata": doc.metadata}
                for doc in documents
            ],
        }

        root_trace.update(output=response)

    return llm_response


result = langfuse.run_experiment(
    name="Advanced RAG Basic Scenarios",
    description="Testing Advanced RAG with basic scenarios",
    task=task,
    max_concurrency=1,  # CPU Bound Task
    data=DATA_SET,
    evaluators=[llm_judge_evaluator],
)

print(result.format())
