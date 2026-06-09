import os
import google.generativeai as genai

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def get_ai_suggestion(prompt):
    if not GEMINI_API_KEY:
        return "⚠️ AI 功能未配置。出門在外請記得多加件外套、注意防曬！"
    try:
        # 使用現行穩定之模型進行自然語言生成
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Gemini API System Error: {e}")
        return "🤖 AI 生活顧問正在休息中。建議依氣溫適度調整衣物，攜帶雨具出門！"
