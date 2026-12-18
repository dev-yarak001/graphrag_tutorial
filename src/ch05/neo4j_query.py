from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()


URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

# 읽기 쿼리 실행
def get_movies(tx, limit=5):
    query = """
    MATCH (m:Movie)
    RETURN m.title AS title, m.year AS year
    LIMIT $limit
    """

    result = tx.run(query, limit=limit)
    return [{"title": row["title"], "year": row["year"]} for row in result]

# 세션으로 실행
with driver.session() as session:
    movies = session.execute_read(get_movies)

    print("영화 목록:")

    for movie in movies:
        print(f" - {movie['title']} ({movie['year']})")
    
driver.close()

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))


def create_person(tx, name, born):
    query = """
    MERGE (p:Person {name: $name})
    ON CREATE SET p.born = $born
    RETURN p
    """

    result = tx.run(query, name=name, born=born)
    return result.single()

with driver.session() as session:
    person = session.execute_write(create_person, "테스트인물", 2000)
    print(f"생성됨: {person}")

driver.close()