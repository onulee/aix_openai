# 이미지분석 - 이미지를 업로드 해서 어떤 이미지인지 분석하는 프로그램 구현
import os
import time
from pathlib import Path
from dotenv import load_dotenv
import openai
from openai import OpenAI

import base64
from urllib.parse import urlparse

# 1. 파일 불러오기
load_dotenv()
api_key = os.getenv('open_ai_key')

# 2. client생성
client = OpenAI(api_key=api_key)

#----------------------------------------------
# 모델 전달설정
model = 'gpt-5.6'
allowed_efforts = {'low','medium','high'} # 이미지품질
allowed_details = {'auto','low','high','original'} # 이미지분석난이도
max_image_bytes = 10*1024*1024  # 업로드 이미지 크기 10MB 

system_instructions = (
    "당신은 중고등학교 과학 관찰 활동을 돕는 조교입니다. "
    "이미지에서 보이지 않는 내용이나 사람의 신원, 감정, 건강 상태 같은 "
    "민감한 속성을 추측하지 않습니다."
)

analysis_prompt = '''
이미지를 다음 형식으로 분석해 주세요.
[관찰 사실]
- 화면에서 직접 확인되는 대상, 색상, 모양, 위치, 상태만 작성합니다.
[가능한 해석]
- 관찰 사실에 근거한 해석만 작성하고 확정적인 표현을 피합니다.
[추가 확인]
- 더 정확한 판단에 필요한 정보나 촬영 조건을 질문으로 작성합니다.

흐리거나 가려져 확인할 수 없는 내용은 '확인 어려움'이라고 표시해 주세요.
'''.strip()

#----------------------------------------------
# 사용자 입력 체크
def validate_options(effort:str,detail:str) -> tuple[str,str]:
    normalized_effort = effort.strip().lower() # 'low','medium','high'   LOW
    normalized_detail = detail.strip().lower()

    if normalized_effort not in allowed_efforts:
        raise ValueError("'low','medium','high'중에 선택해 주세요. ")
    if normalized_detail not in allowed_details:
        raise ValueError("'auto','low','high','original' 중에 선택해 주세요. ")

    return normalized_effort, normalized_detail 

#-------------------------------------------------------------------

# api응답 추론 토큰 사용량 체크
def extract_reasoning_token(response:object) -> int:
    usage = getattr(response,'usage',None)  # api전체 사용량
    output_details = getattr(usage,'output_tokens_details',None) # 출력토큰 정보
    return getattr(output_details,'reasoning_tokens',0) or 0     # 추론에 사용된 토큰정보

#-------------------------------------------------------------------

# open ai 이미지 분석 전달
def analyze_image(image_source:str,effort:str,detail:str) -> tuple[str,float,int]:
    effort,detail = validate_options(effort,detail) # 입력정보체크
    started_at = time.perf_counter() # 시작시간

    # 모델정보전달 - open ai전달
    response = client.responses.create(
        model = model,
        reasoning={'effort':effort},   # 추론수준 - 정밀하게 추론할지
        instructions = system_instructions,
        input = [
            {
                'role':'user',
                'content':[
                    {'type': 'input_text','text':analysis_prompt},
                    {
                        'type':'input_image',
                        'image_url':image_source,
                        'detail':detail,            # 이미지분석 난이도
                    },
                ],
            }
        ],
        # 실습이미지에 대한 응답을 서버측 대화상태로 보관하지 않음.
        store = False
    )

    # 종료시간 - 시작시간 
    elapsed = time.perf_counter() - started_at    

    # 정상종료가 되지 않았으면 에러처리
    if response.status != 'completed':
        details = getattr(response,'incomplete_details',None)
        reason = getattr(details,'reason','모름')
        raise RuntimeError(f'응답이 완료되지 않았습니다.:{reason}')

    # 정상적인 결과
    result_text = response.output_text.strip()

    # 추론에 사용된 토큰 수
    reasoning_tokens = extract_reasoning_token(response)
    return result_text,elapsed,reasoning_tokens   # 추론결과,경과시간,토큰수


#----------------------------------------------------------
# 입력된 url 체크
def validate_web_url(image_url:str) -> str:
    cleaned_url = image_url.strip()    # 공백제거
    if any(charactor.isspace() for charactor in cleaned_url): # 공백확인
        raise ValueError('URL에는 공백을 포함할 수 없습니다.')

    parsed = urlparse(cleaned_url)  # urlparse : url 파싱하는 함수











#---------------------------------------------



