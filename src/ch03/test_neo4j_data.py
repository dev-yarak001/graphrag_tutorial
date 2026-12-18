from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")
AUTH = (USER, PASSWORD)

driver = GraphDatabase.driver(URI, auth=AUTH)

with driver.session() as session:
    # 노드 생성
    session.run("""
        CREATE (p:Person {name: '김철수', age: 30})
        CREATE (c:Company {name: 'AI 스타트업'})
        CREATE (p)-[:WORKS_AT]->(c)
    """)
    print("✅ 데이터 생성 완료!")

    # 데이터 조회
    result = session.run("""
        MATCH (p:Person)-[:WORKS_AT]->(c:Company)
        RETURN p.name AS person, c.name AS company
    """)

    for record in result:
        print(f"👤 {record['person']}님은 {record['company']}에서 일합니다.")

driver.close()
