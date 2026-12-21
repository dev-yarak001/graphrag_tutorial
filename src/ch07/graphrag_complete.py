import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_neo4j import Neo4jGraph
from langchain_openai import ChatOpenAI
from neo4j import GraphDatabase
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.generation import GraphRAG
from neo4j_graphrag.llm import OpenAILLM
from neo4j_graphrag.retrievers import VectorCypherRetriever

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

# Neo4j 드라이버 생성
driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

graph = Neo4jGraph(
    url=URI,
    username=USER,
    password=PASSWORD
)

# 임베딩 모델 생성
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# LLM 모델 생성
llm = OpenAILLM(model_name="gpt-6-luna")

# 벡터 검색 후 그래프 확장 쿼리
retrieval_query = """
// 청크가 언급하는 엔티티와 그 관계 탐색
OPTIONAL MATCH (node)-[:CONTAINS]->(entity)
OPTIONAL MATCH (entity)-[rel]->(related)

// 결과 포맷
WITH node, score,
    collect(DISTINCT {
        name: entity.name,
        type: labels(entity)[0]
    }) AS entities,
    collect(DISTINCT {
        from: entity.name,
        relation: type(rel),
        to: related.name
    }) AS relationships
RETURN node.text AS text,
       score AS relevance_score,
       entities,
       relationships
"""

# Retriever 생성
vector_cypher_retriever = VectorCypherRetriever(
    driver=driver,
    index_name="chunk_embeddings",
    embedder=embeddings,
    retrieval_query=retrieval_query
)

# 전통적인 RAG: 벡터 검색 결과를 컨텍스트로 만들어 LLM에 전달
chat_llm = ChatOpenAI(model="gpt-6-luna")

traditional_rag_prompt = ChatPromptTemplate.from_messages([
    ("system", """당신은 주어진 문서만 사용해 질문에 답하는 도우미입니다.
문서에 없는 내용은 추측하지 말고, 문서에서 확인할 수 없다고 답하세요.

문서:
{context}"""),
    ("human", "{question}"),
])


def _retrieve_traditional_context(question: str) -> dict:
    """질문을 벡터로 바꾸고 chunk_embeddings에서 상위 청크를 가져온다."""
    query_embedding = embeddings.embed_query(question)
    results = graph.query(
        """
        MATCH (node:Chunk)
        SEARCH node IN (
            VECTOR INDEX `chunk_embeddings`
            FOR $embedding
            LIMIT $k
        )
        SCORE AS relevance_score
        RETURN node.text AS text, relevance_score
        ORDER BY relevance_score DESC
        """,
        params={"k": 3, "embedding": query_embedding},
    )
    if not results:
        context = "관련 문서가 없습니다."
    else:
        context = "\n\n".join(
            f"[관련도 {row['relevance_score']:.3f}]\n{row['text']}"
            for row in results
        )
    return {"question": question, "context": context}


traditional_rag_chain = (
    RunnableLambda(_retrieve_traditional_context)
    | traditional_rag_prompt
    | chat_llm
    | StrOutputParser()
)

# GraphRAG 생성
rag = GraphRAG(
    llm=llm,
    retriever=vector_cypher_retriever,
)

#  GraphRAG로 질문에 답변하는 함수
def ask_with_graphrag(question: str):
    """GraphRAG로 질문에 답변"""
    
    response = rag.search(
        query_text=question, 
        retriever_config={"top_k": 3}
    )

    print(f"GraphRAG 답변: {response.answer}")
    print("-" * 80)
    return response

def ask_with_traditional_rag(question: str):
    """전통적인 RAG로 질문에 답변"""
    answer = traditional_rag_chain.invoke(question)

    print(f"전통적인 RAG 답변: {answer}")
    print("-" * 80)
    return answer
    

# 테스트
if __name__ == "__main__":
    # 다양한 질문 테스트
    questions = [
        # "세종대왕이 창제한 것은 무엇인가요?",
        # "장영실이 발명한 과학 기구들을 알려주세요.",
        # "세종대왕이 설립한 기관에서 누가 활동했나요?",
        # "세종대왕과 장영실의 관계는 무엇인가요?",
        "측우기를 만든 사람이 살던 시대의 왕이 만든 기관에 참여했던 사람들이 만든 것",
        # "팽년이 근무한 기관에서 만든 것을 창제한 왕은 조선의 몇대 왕이야?"
    ]

    for question in questions:
        print(f"질문: {question}")
        print("-" * 80)
        ask_with_graphrag(question)
        ask_with_traditional_rag(question)
        print()

driver.close()