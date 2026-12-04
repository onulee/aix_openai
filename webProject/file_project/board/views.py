from django.shortcuts import render
import os
from pathlib import Path

import openai
from dotenv import load_dotenv
from openai import OpenAI

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# 소스 파일의 위치를 기준으로 과정 기본 디렉터리를 계산합니다.
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)


# json형태로 보냄.
def bopenAi(request):
    # open ai api 모델 전달
    # response

    return 'response.output_text'

def blist(request):
    api_key = os.getenv("open_ai_key")
    print(api_key)
    return render(request,'blist.html')
