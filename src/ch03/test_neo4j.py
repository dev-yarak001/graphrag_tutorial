from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()

# 연결 정보
URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")
AUTH = (USER, PASSWORD)

# 드라이버 생성 및 연결 테스트
driver = GraphDatabase.driver(URI, auth=AUTH)

try:
    # 연결 확인
    driver.verify_connectivity()
    print("✅ Neo4j 연결 성공!")

    # 간단한 쿼리 실행
    with driver.session() as session:
        result = session.run("RETURN 'Hello from Python!' AS message")
        record = result.single()
        print(f"📝 응답: {record['message']}")

except Exception as e:
    print(f"❌ 연결 실패: {e}")

finally:
    driver.close()
