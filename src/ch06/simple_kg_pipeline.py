import asyncio
import os

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.experimental.pipeline.kg_builder import SimpleKGPipeline
from neo4j_graphrag.llm import OpenAILLM

load_dotenv()

# Neo4j 연결
URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")
AUTH = (USER, PASSWORD)

driver = GraphDatabase.driver(URI, auth=AUTH)

# LLM 및 임베딩 설정
llm = OpenAILLM(model_name="gpt-6-luna")
embedder = OpenAIEmbeddings(model="text-embedding-3-small")

# 엔티티 및 관계 유형 정의 (선택사항)
entities = ["Person", "Achievement", "Organization", "Event"]
relations = ["CREATED", "INVENTED", "ESTABLISHED", "WORKED_AT", "PARTICIPATED_IN"]

# 파이프라인 생성
pipeline = SimpleKGPipeline(
    llm=llm,
    driver=driver,
    embedder=embedder,
    schema={"node_types": entities, "relationship_types": relations},
    from_file=False,  # 파일 대신 텍스트를 직접 입력
    on_error="IGNORE",  # 오류 시 무시하고 계속
)

# 문서 준비
documents = [
    """세종대왕(1397-1450)은 조선의 제4대 왕이다. 
    그는 1443년에 훈민정음을 창제했다.
    집현전을 설치하여 학문 연구를 장려했다.""",

    """장영실은 조선시대의 과학자이다.
    세종대왕의 명을 받아 측우기, 앙부일구, 자격루 등을 발명했다.
    그는 노비 출신이었으나 뛰어난 재능으로 왕의 신임을 받았다.""",

    """정조(1752-1800)는 조선의 제22대 왕이다.
    규장각을 설립하여 학문을 장려했다.
    정약용 등 실학자들을 등용했다.""",
]

# 파이프라인 실행
async def build_kg():
    print("지식 그래프 구축 시작...")

    for i, doc in enumerate(documents, 1):
        print(f"문서 {i}/{len(documents)} 처리 중...")
        await pipeline.run_async(text=doc)

    print("지식 그래프 구축 완료!")

# 실행
asyncio.run(build_kg())

driver.close()
