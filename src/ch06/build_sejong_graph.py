from dotenv import load_dotenv
import os
from langchain_neo4j import Neo4jGraph

load_dotenv()


URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

graph = Neo4jGraph(url=URI, username=USER, password=PASSWORD)

# 한번에 모든 데이터 생성
graph.query("""
    // 인물 생성
    MERGE (sejong:Person {name: "세종대왕"})
    SET sejong.born = 1397, sejong.died = 1450, sejong.role = "왕"
    MERGE (jang:Person {name: "장영실"})
    SET jang.born = 1390, jang.role = "과학자"
    MERGE (sung:Person {name: "성삼문"})
    SET sung.born = 1418, sung.died = 1456, sung.role = "학자"

    // 업적 생성
    MERGE (hangul:Achievement {name: "훈민정음"})
    SET hangul.year = 1443, hangul.type = "문자"
    MERGE (raingauge:Achievement {name: "측우기"})
    SET raingauge.year = 1441, raingauge.type = "발명"
    
    // 기관 생성
    MERGE (jiphyeon:Organization {name: "집현전"})
    SET jiphyeon.type = "학술기관"
    
    // 관계 생성
    MERGE (sejong)-[:CREATED]->(hangul)
    MERGE (sejong)-[:ESTABLISHED]->(jiphyeon)
    MERGE (sejong)-[:COLLABORATED_WITH]->(jang)
    MERGE (jang)-[:INVENTED]->(raingauge)
    MERGE (sung)-[:WORKED_AT]->(jiphyeon)
    MERGE (sung)-[:PARTICIPATED_IN]->(hangul)

    """)

print("데이터 생성 완료")

# 스키마 확인
print(graph.get_schema)

# 확인
result = graph.query("""
    MATCH (n)-[r]->(m)
    WHERE n:Person OR n:Achievement OR n:Organization
    RETURN count(*) AS 총관계수
""")
print(f"생성된 관계: {result[0]['총관계수']}개")
