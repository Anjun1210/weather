import os
import json
from flask import Flask, request, jsonify
from services.weather import get_weather_data, get_aqi_data
from services.gemini import get_ai_suggestion
from firestore.firebase import log_user_query

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return "WeatherBot Webhook is running successfully!"

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        req = request.get_json(force=True)
        query_result = req.get('queryResult', {})
        action = query_result.get('action', '')
        parameters = query_result.get('parameters', {})
        
        # 取得 LINE 使用者的 Unique ID (Dialogflow 整合會包裝在 originalDetectIntentRequest 內)
        user_id = req.get('originalDetectIntentRequest', {}).get('payload', {}).get('data', {}).get('source', {}).get('userId', 'anonymous_user')
        
        # 擷取 Dialogflow 抓到的城市名稱參數
        city = parameters.get('city', '臺中市')
        
        # 標準化台灣常使用的「台」與「臺」
        city = city.replace("台", "臺")
        if not city.endswith(("市", "縣")) and len(city) <= 3:
            # 簡單補齊縣市名稱（例如：台中 -> 臺中市）
            if city in ["臺北", "新北", "桃園", "臺中", "臺南", "高雄", "基隆", "新竹", "嘉義"]:
                city += "市"
            else:
                city += "縣"

        response_text = "抱歉，我目前無法處理這個請求。"

        # 分流邏輯：對應 Dialogflow 中設定的 Action
        if action == 'weather.query':
            weather_info = get_weather_data(city)
            if weather_info:
                response_text = (
                    f"🌦️ {city} 即時天氣預報\n"
                    f"━━━━━━━━━━━━\n"
                    f"🔹 天氣狀況：{weather_info['wx']}\n"
                    f"🔹 氣溫範圍：{weather_info['min_temp']}°C ~ {weather_info['max_temp']}°C\n"
                    f"🔹 降雨機率：{weather_info['pop']}%\n"
                    f"🔹 舒適度感受：{weather_info['ci']}\n\n"
                    f"💡 提示：詢問穿甚麼可以取得 AI 穿搭建議喔！"
                )
                log_user_query(user_id, city, "天氣查詢")
            else:
                response_text = f"系統暫時查不到「{city}」的天氣，請確認城市名稱是否輸入正確。"

        elif action == 'aqi.query':
            aqi_info = get_aqi_data(city)
            if aqi_info:
                response_text = (
                    f"🍃 {city} 空氣品質報告\n"
                    f"━━━━━━━━━━━━\n"
                    f"🔹 AQI 指數：{aqi_info['aqi']}\n"
                    f"🔹 空氣狀態：{aqi_info['status']}\n"
                    f"🔹 主要污染物：{aqi_info['pollutant']}\n\n"
                    f"※ 資料來源：環境部環境資料開放平臺"
                )
                log_user_query(user_id, city, "AQI查詢")
            else:
                response_text = f"目前無法取得 {city} 的空氣品質資料。"

        elif action == 'cloth.query':
            weather_info = get_weather_data(city)
            if weather_info:
                # 建立結構化 Prompt 傳給 Gemini
                prompt = (
                    f"請扮演一位溫暖親切的氣象生活顧問。以下是 {city} 的今日天氣資訊：\n"
                    f"天氣狀況：{weather_info['wx']}，氣溫：{weather_info['min_temp']}°C 至 {weather_info['max_temp']}°C，降雨機率：{weather_info['pop']}%。\n"
                    f"請根據上述氣溫與降雨機率，提供一段約 100 字左右的幽默或溫馨穿搭建議與出門提醒（例如是否帶傘、洋蔥式穿法等）。"
                )
                ai_suggestion = get_ai_suggestion(prompt)
                response_text = f"👕 {city} 專屬 AI 智慧穿搭建議\n━━━━━━━━━━━━\n\n{ai_suggestion}"
                log_user_query(user_id, city, "穿搭建議")
            else:
                response_text = f"因無法取得 {city} 的即時氣象，暫時無法產生 AI 穿搭建議。"

        return jsonify({"fulfillmentText": response_text})

    except Exception as e:
        print(f"Webhook Error: {e}")
        return jsonify({"fulfillmentText": "天氣助手系統忙碌中，請稍後再試。"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
