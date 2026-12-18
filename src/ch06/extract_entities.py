from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from langchain_neo4j import Neo4jGraph

load_dotenv()

# LLM 설정
llm = ChatOpenAI(model="gpt-6-luna")

# 프롬프트 템플릿
extraction_prompt = ChatPromptTemplate.from_messages([
    ("system", """당신은 텍스트에서 엔티티와 관계를 추출하는 전문가입니다.

주어진 텍스트에서 다음을 추출하세요:
1. 엔티티: 인물, 조직, 업적, 장소, 사건 등
2. 관계: 엔티티 간의 연결

엔티티 유형은 Person, Achievement, Organization, Event 중에서, 관계 유형은 CREATED, INVENTED, ESTABLISHED, WORKED_AT, PARTICIPATED_IN 중에서 고르세요.


JSON 형식으로 출력하세요:
{{
    "entities": [
        {{"name": "엔티티명", "type": "유형", "properties": {{"속성": "값"}}}}
    ],
    "relationships": [
        {{"source": "시작엔티티", "target": "끝엔티티", "type": "관계유형"}}
    ]
}}"""),
    ("human", "{text}")
])

# 파서
parser = JsonOutputParser()

# 체인 구성
chain = extraction_prompt | llm | parser

# 테스트
text = """
세종대왕은 1397년에 태어나 1450년에 사망한 조선의 제4대 왕이다.
그는 1443년에 훈민정음을 창제하여 백성들이 쉽게 글을 읽고 쓸 수 있게 했다.
세종대왕은 집현전을 설치하고, 장영실과 함께 측우기와 해시계를 발명했다.
"""

result = chain.invoke({"text": text})

print("추출된 엔티티")
for entity in result["entities"]:
    print(f" - {entity['name']} ({entity['type']})")

print("\n추출된 관계")
for rel in result["relationships"]:
    print(f" - {rel['source']} {rel['type']} {rel['target']}")


URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")
graph = Neo4jGraph(url=URI, username=USER, password=PASSWORD)

# 라벨과 관계 유형은 쿼리 문자열에 들어가므로 허용 목록을 검사합니다.
ALLOWED_LABELS = ["Person", "Achievement", "Organization", "Event"]
ALLOWED_REL_TYPES = ["CREATED", "INVENTED", "ESTABLISHED", "WORKED_AT", "PARTICIPATED_IN"]


def save_to_neo4j(extraction_result):
    """추출된 데이터를 neo4j에 저장"""
    for entity in extraction_result["entities"]:
        if entity["type"] not in ALLOWED_LABELS:
            print(f"건너뜀: {entity['name']} ({entity['type']})")
            continue

        props = entity.get("properties", {})
        props_str = ", ".join([f"{k}: ${k}" for k in props.keys()])

        query = f"""
        MERGE (n:`{entity["type"]}` {{name: $name}})
        SET n += $properties        
        """

        graph.query(query, params={"name": entity["name"], "properties": props})

        
    for rel in extraction_result["relationships"]:
        if rel["type"] not in ALLOWED_REL_TYPES:
            print(f"건너뜀: {rel['source']} --[{rel['type']}]--> {rel['target']}")
            continue

        query = f"""
        MATCH (s:{rel["source"]} {{name: $source}})
        MATCH (t:{rel["target"]} {{name: $target}})
        MERGE (s)-[:`{rel["type"]}`]->(t)
        """

        graph.query(query, params={"source": rel["source"], "target": rel["target"]})

    
# 저장 실행
save_to_neo4j(result)    
print("모든 데이터가 성공적으로 저장되었습니다.")