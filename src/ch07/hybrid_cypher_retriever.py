import os

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.retrievers import HybridCypherRetriever
from neo4j_graphrag.types import RetrieverResultItem

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# 커스텀 결과 포맷터: 기본 포맷터는 결과를 문자열로 반환하므로, 딕셔너리 형태로 접근하려면 포맷터가 필요
def result_formatter(record):
    return RetrieverResultItem(
        content=dict(record),
        metadata={"score": record.get("score", 0)}
    )

retrieval_query = """
OPTIONAL MATCH (node)-[:CONTAINS]->(entity)
OPTIONAL MATCH (entity)-[r]->(related)
WITH node, score,
    collect(DISTINCT entity.name) AS entities,
    collect(DISTINCT {
        from: entity.name,
        rel: type(r),
        to: related.name
    }) AS rels
RETURN node.text AS text,
       score,
       entities,
       rels
"""


retriever = HybridCypherRetriever(
    driver=driver,
    vector_index_name="chunk_embeddings",
    fulltext_index_name="chunk_fulltext",
    embedder=embeddings,
    retrieval_query=retrieval_query,
    result_formatter=result_formatter
)

# 검색
query = "장영실이 발명한 과학 기구"
results = retriever.search(query_text=query, top_k=3)

print(f"질문: {query}\n")
for item in results.items:
    print(f"텍스트: {item.content.get('text', '').strip()[:80]}...")
    print(f"언급된 엔티티: {item.content.get('entities', [])}")
    print(f"관계: {item.content.get('rels', [])}")
    print("-" * 80)

driver.close()
