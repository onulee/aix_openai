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
# 소스 파일의 위치를 기준으로 과정 기본 디렉터리를 계산합니다.
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)

# 2. client생성
api_key = os.getenv("open_ai_key")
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

#-------------------------------------------------------------------

# api응답 추론 토큰 사용량 체크
def extract_reasoning_token(response:object) -> int:
    usage = getattr(response,'usage',None)  # api전체 사용량
    output_details = getattr(usage,'output_tokens_details',None) # 출력토큰 정보
    return getattr(output_details,'reasoning_tokens',0) or 0     # 추론에 사용된 토큰정보

#-------------------------------------------------------------------

# open ai 이미지 분석 전달
def analyze_image(image_source:str,effort:str,detail:str) -> tuple[str,float,int]:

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

    # 정상적인 결과
    result_text = response.output_text.strip()

    return result_text  # 추론결과,경과시간,토큰수


#---------------------------------------------------
# 입력정보 : 로컬이미지 경로 체크
def resolve_local_path(raw_path:str) -> Path:
    cleaned_path = raw_path.strip().strip("")

    candidate = Path(cleaned_path).expanduser() # 실제 경로로 변환
    if not candidate.is_absolute(): # 절대경로인지 확인
        candidate = BASE_DIR / candidate
    return candidate.resolve()  # 절대경로로 변환해서 return

#-----------------------------------------------------------
# 이미지 파일 형식 체크
def detect_image_mime(image_bytes):
    return 'image/webp'

#------------------------------------------------------------------
# Base64 파일변환 / open ai로 전달할 data변환해야 함.
def to_data_url(image_path:Path) -> str:
    
    # 이미지 파일 바이너리 데이터 읽음
    image_byte = image_path.read_bytes()
    # 이미지 형식이 맞는지 확인 - jpg,png,webp
    mime_type = detect_image_mime(image_byte)
    # base64 인코딩
    encoded = base64.b64encode(image_byte).decode('ascii')

    # data:image/png;base64,didfaldfiejldfladfadf....
    return f'data:{mime_type};base64,{encoded}'

#---------------------------------------------------------
# 프로그램 시작
def main() -> None:
    try:
        effort = effort or 'medium'
        detail = detail or 'high'

        # 상대경로이면 절대경로로 변경, jpg,png,webp인지 체크
        image_path = resolve_local_path(input('로컬 이미지 경로입력 : '))
        # base64 변경
        image_source = to_data_url(image_path)

        # 모델 전달 - openai 데이터 전달 / 분석결과,경과시간,사용토큰수
        result = analyze_image(
            image_source = image_source,
            effort = effort,
            detail = detail,
        )

        # 출력부분 
        print()
        print('[ 분석결과 ]')
        print(result)

    except Exception as e:
        print(f'에러코드 : {e}')

# 현재파일에서 시작하면 처음으로 main() 함수를 바로 시작해 줌.
# 실행한 위치의 이름이 __main__이면 main() 실행함.
if __name__ == '__main__':
    main()










#---------------------------------------------



