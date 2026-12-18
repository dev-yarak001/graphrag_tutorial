from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_core.documents import Document
from langchain_neo4j import Neo4jGraph
import os

load_dotenv()

# Neo4j 연결
URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

# LLM 설정
llm = ChatOpenAI(model="gpt-6-luna")

# 그래프 트랜스포머
transformer = LLMGraphTransformer(
    llm=llm,
    allowed_nodes=["Person", "Achievement", "Organization", "Event"],
    allowed_relationships=["CREATED", "INVENTED", "ESTABLISHED", "WORKED_AT"],
)

# 문서
documents = [
    Document(page_content="""
    세종대왕은 조선의 제4대 왕으로 훈민정음을 창제했다.
    집현전을 설치하고 장영실과 함께 과학 발전에 힘썼다.
    장영실은 측우기, 앙부일구 등을 발명했다.
    """)
]

# 그래프 문서로 변환
graph_documents = transformer.convert_to_graph_documents(documents)

# 결과 확인
for doc in graph_documents:
    print("노드:")
    for node in doc.nodes:
        print(f"  - {node.id} ({node.type})")
    print("관계:")
    for rel in doc.relationships:
        print(f"  - {rel.source.id} --[{rel.type}]--> {rel.target.id}")

# Neo4j에 저장
graph = Neo4jGraph(url=URI, username=USER, password=PASSWORD)

graph.add_graph_documents(graph_documents)
print("Neo4j에 저장됨")