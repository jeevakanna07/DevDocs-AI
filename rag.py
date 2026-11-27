
from retrieval.retriever import retrieve
from generation.generator import generate_answer, rewrite_query


def answer_question(question, history=None):

    # Step 1: Rewrite question using conversation history
    search_query = rewrite_query(
        question,
        history
    )

    # Step 2: Retrieve relevant documents
    documents = retrieve(search_query)

    # Step 3: Build context
    context = "\n\n".join(
        doc.page_content
        for doc in documents
    )

    print("=== SEARCH QUERY ===")
    print(search_query)

    print("\n=== RETRIEVED SOURCES ===")

    sources = []

    for doc in documents:
        source = {
            "technology": doc.metadata.get("technology"),
            "title": doc.metadata.get("title"),
            "source_file": doc.metadata.get("source_file")
        }

        sources.append(source)
        print(source)

    # Step 4: Generate final answer
    answer = generate_answer(
        question,
        context,
        history
    )

    return {
        "answer": answer,
        "sources": sources
    }
