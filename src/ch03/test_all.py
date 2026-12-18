import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from neo4j import GraphDatabase

load_dotenv()


print("="*50)
print("GraphRAG 환경 통합 테스트")
print("="*50)

# 1. Neo4j 연결 테스트
print("\n1. Neo4j 연결 테스트")
try:
    driver = GraphDatabase.driver(
        os.getenv("NEO4J_URI"),
        auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
    )
    driver.verify_connectivity()
    print("✅ Neo4j 연결 성공!")
except Exception as e:
    print(f"❌ Neo4j 연결 실패: {e}")


# 2. OpenAI LLM 테스트
print("\n2. OpenAI 연결 테스트")
try:
    llm = ChatOpenAI(model="gpt-6-luna")
    response = llm.invoke("1+1=?")
    print(f"💬 응답: {response.content}")
except Exception as e:
    print(f"❌ OpenAI 연결 실패: {e}")


# 3. OpenAI Embeddings 테스트
print("\n3. OpenAI Embeddings 테스트")
try:
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    text = "Hello, world!"
    embedding = embeddings.embed_query(text)
    print(f"🔍 임베딩 차원: {len(embedding)}")
except Exception as e:
    print(f"❌ OpenAI Embeddings 테스트 실패: {e}")


# 4. LangChain + Neo4j 통합 test
print("\n4. LangChain + Neo4j 통합 테스트")
try:
    from langchain_neo4j import Neo4jGraph

    graph = Neo4jGraph(
        url=os.getenv("NEO4J_URI"),
        username=os.getenv("NEO4J_USER"),
        password=os.getenv("NEO4J_PASSWORD")
    )
    
    # 스키마 정보 조회
    schema = graph.get_schema
    print(f" [OK] Neo4j Graph 연결 성공!")
    print(f" 현재 스키마: {schema[:100]}" if schema else "스키마 없음")
except Exception as e:
    print(f"❌ Neo4jGraph 생성 실패: {e}")

print("="*50)
print("GraphRAG 환경 통합 테스트 완료")
print("="*50)