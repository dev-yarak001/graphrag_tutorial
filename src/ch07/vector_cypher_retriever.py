import os

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.retrievers import VectorCypherRetriever
from neo4j_graphrag.types import RetrieverResultItem

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# 백터 검색 후 그래프 확장 쿼리
retrieval_query = """
// 벡터 검색으로 찾은 청크에서 시작
// node: 검색된 Chunk 노드
// score: 유사도 점수

// 청크가 언급하는 엔티티 찾기
OPTIONAL MATCH (node)-[:CONTAINS]->(entity)

// 엔티티의 관계 탐색
OPTIONAL MATCH(entity)-[rel]->(related)

// 결과 반영
RETURN node.text AS chunk_text,
       score,
       collect(DISTINCT entity.name) AS entities,
       collect(DISTINCT {
        entity: entity.name,
        relation: type(rel),
        related: related.name
       }) AS relationships
"""

# 커스텀 결과 포맷터: 기본 포맷터는 결과를 문자열로 반환하므로, 딕셔너리 형태로 접근하려면 포맷터가 필요
def result_formatter(record):
    return RetrieverResultItem(
        content=dict(record),
        metadata={"score": record.get("score", 0)}
    )

retriever = VectorCypherRetriever(
    driver=driver,
    index_name="chunk_embeddings",
    embedder=embeddings,
    retrieval_query=retrieval_query,
    result_formatter=result_formatter
)

# 검색
query = "세종대왕이 설립한 기관에서 누가 일했나요?"
results = retriever.search(query_text=query, top_k=3)

print(f"질문: {query}\n")
for item in results.items:
    print(f"청크: {item.content.get('chunk_text', '').strip()[:80]}...")
    print(f"언급된 엔티티: {item.content.get('entities', [])}")
    print(f"관계: {item.content.get('relationships', [])}")
    print("-" * 80)

driver.close()
