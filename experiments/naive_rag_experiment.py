from langfuse.experiment import ExperimentItem
from app.core.langfuse import langfuse
from app.services.chat import chat
from app.services.naive_rag_store import naive_rag_store


async def task(*, item: ExperimentItem, **kwargs) -> str:
    with langfuse.start_as_current_observation(
        as_type="span",
        name="naive_rag_experiment",
        input={"query": item.input["input"]},
    ) as root_trace:

        query: str = item.input["input"]
        documents = await naive_rag_store.query_documents(query=query)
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


dataset = langfuse.get_dataset("basic_scenarios")

result = dataset.run_experiment(
    name="Naive RAG Basic Scenarios",
    description="Testing Naive RAG with basic scenarios",
    task=task,
    max_concurrency=5,
)

print(result.format())
