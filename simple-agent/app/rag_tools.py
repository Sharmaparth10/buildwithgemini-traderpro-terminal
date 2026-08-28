from google.genai import types
from google.genai import Client

PROJECT_ID = "qwiklabs-gcp-03-cc5fb095adb6"
RAG_CORPUS_NAME = "projects/879504481203/locations/us-central1/ragCorpora/4949007389736042496"


def consult_trading_playbook(query: str) -> str:
    """Retrieve official TraderPro institutional trading strategy guidelines, risk limits, RSI/SMA rules, position sizing formulas, and max drawdown limits from the Vertex AI RAG Corpus.

    Args:
        query: Specific risk or strategy question e.g. 'What is the maximum risk per trade?', 'What are the RSI overbought rules?'.

    Returns:
        Relevant excerpts retrieved from the institutional playbook.
    """
    try:
        client = Client(vertexai=True, project=PROJECT_ID, location="us-central1")
        response = client.vertex_rag.retrieve_contexts(
            rag_resources=[
                types.VertexRagStore.RagResource(
                    rag_corpus=RAG_CORPUS_NAME,
                )
            ],
            query=query,
            similarity_top_k=3,
        )

        if not response.contexts or not response.contexts.contexts:
            return "No specific playbook instructions found for this query."

        contexts = [c.text for c in response.contexts.contexts]
        return "Trading Playbook Excerpts:\n\n" + "\n---\n".join(contexts)
    except Exception as e:
        return f"Error retrieving from trading playbook: {str(e)}"
