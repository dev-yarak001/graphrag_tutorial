import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_neo4j import Neo4jGraph

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")


# db.index.vector.queryNodes 사용
graph = Neo4jGraph(url=URI, username=USER, password=PASSWORD)

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

def vector_search(query, k=3):
    """벡터 유사도 검색"""
    query_embedding = embeddings.embed_query(query)

    result = graph.query("""
        CALL db.index.vector.queryNodes(
            "chunk_embeddings", 
            $k,
            $embedding
        )        
        YIELD node, score
        RETURN node.text AS text, score
    """, params={"k": k, "embedding": query_embedding})

    return result


# 테스트
query = "한글을 만든 사람은 누구인가요?"
results = vector_search(query)

print(f"질문: {query}\n")
print("검색 결과:")
for i, r in enumerate(results, 1):
    print(f"\n{i}. 점수: {r['score']:.4f}")
    print(f"  {r['text'][:100]}...")


from neo4j import GraphDatabase
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.retrievers import VectorRetriever


# neo4j-graphrag의 VectorRetriever 사용
# Neo4j 연결
driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

# 임베딩 설정
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# 벡터 검색기 설정
retriever = VectorRetriever(
    driver=driver,
    index_name="chunk_embeddings",
    embedder=embeddings,
    return_properties=["text", "source"],
)

# 검색
query = "세종대왕이 만든 것은?"
results = retriever.search(query_text=query, top_k=3)

print(f"질문: {query}\n")
for item in results.items:
    print(f" - {item.content[:80]}...")

driver.close()


# LangChain Neo4jVector 사용
from langchain_openai import OpenAIEmbeddings
from langchain_neo4j import Neo4jVector

# 기존 인덱스 연결
vector_store = Neo4jVector.from_existing_index(
    url=URI,
    username=USER,
    password=PASSWORD,
    index_name="chunk_embeddings",
    embedding=OpenAIEmbeddings(model="text-embedding-3-small"),
    text_node_property="text"
)

# 검색
results = vector_store.similarity_search("세종대왕의 업적?", k=3)

for doc in results:
    print(f" - {doc.page_content[:80]}...")