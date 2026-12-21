import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j_graphrag.llm import OpenAILLM
from neo4j_graphrag.retrievers import VectorCypherRetriever
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.generation import GraphRAG


load_dotenv()

# Neo4j 연결 정보
URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")


def create_graphrag():
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

    retrieval_query = """
    OPTIONAL MATCH (node)-[:CONTAINS]->(entity)
    OPTIONAL MATCH (entity)-[rel]->(related)
    RETURN node.text AS text,
           collect(DISTINCT entity.name) AS entities,
           collect(DISTINCT {from: entity.name, rel: type(rel), to: related.name}) AS relations
    """

    retriever = VectorCypherRetriever(
        driver=driver,
        index_name="chunk_embeddings",
        embedder=OpenAIEmbeddings(model="text-embedding-3-small"),
        retrieval_query=retrieval_query
    )

    graphrag = GraphRAG(
        llm=OpenAILLM(model_name="gpt-6-luna"),
        retriever=retriever
    )
    return graphrag, driver

def main():
    print("=" * 80)
    print("GraphRAG 채팅 인터페이스")
    print("'종료'를 입력하면 'quit'를 입력합니다.")
    print("=" * 80)

    graphrag, driver = create_graphrag()

    while True:
        question = input("\n질문: ").strip()
        if question.lower() in ['quit', 'exit', 'q']:
            break

        if not question:
            continue
    
        try:
            response = graphrag.search(query_text=question)
            print(f"답변: {response.answer}")
            print("-" * 80)
        except Exception as e:
            print(f"오류 발생: {e}")
            print("-" * 80)

    driver.close()
    print("프로그램 종료")

if __name__ == "__main__":
    main()