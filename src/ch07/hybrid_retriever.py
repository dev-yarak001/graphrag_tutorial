import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.retrievers import HybridRetriever

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

retriever = HybridRetriever(
    driver=driver,
    vector_index_name="chunk_embeddings",
    fulltext_index_name="chunk_fulltext",
    embedder=embeddings,
    return_properties=["text", "source"]
)

# 검색
query = "훈민정음 창제"
results = retriever.search(query_text=query, top_k=3)

print(f"질문: {query}\n")
for item in results.items:
    print(f"- {item}")

driver.close()
