from django.shortcuts import render

# json형태로 보냄.
def bopenAi(request):
    # open ai api 모델 전달
    # response

    return 'response.output_text'

def blist(request):
    return render(request,'blist.html')
