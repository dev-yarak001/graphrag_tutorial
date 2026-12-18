from langchain_neo4j import Neo4jGraph
from dotenv import load_dotenv
import os

load_dotenv()


URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

graph = Neo4jGraph(url=URI, username=USER, password=PASSWORD)

# 스키마 확인
print("데이터베이스 스키마:")
print(graph.get_schema)


# 읽기 쿼리
result = graph.query("""
    MATCH (p:Person)-[:ACTED_IN]->(m:Movie)
    RETURN p.name AS actor, m.title AS movie
    LIMIT 5
""")

print("배우와 영화:")
for row in result:
    print(f" - {row['actor']} in {row['movie']}")

# 매개 변수가 있는 쿼리
result = graph.query("""
    MATCH (p:Person {name: $name})-[:ACTED_IN]->(m:Movie)
    RETURN m.title AS movie
""", params={"name": "Tom Hanks"})

print("Tom Hanks가 출연한 영화:")
for row in result:
    print(f" - {row['movie']}")

# 데이터 생성