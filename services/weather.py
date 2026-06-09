import os
import requests

CWA_API_KEY = os.environ.get('CWA_API_KEY')

def get_weather_data(city):
    if not CWA_API_KEY:
        print("Error: Missing CWA_API_KEY environmental variable.")
        return None
        
    # 中央氣象署「一般天氣預報-今明36小時天氣預報」API
    url = f"https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001?Authorization={CWA_API_KEY}&locationName={city}"
    
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()
            locations = data.get('records', {}).get('location', [])
            if not locations:
                return None
            
            weather_elements = locations[0].get('weatherElement', [])
            
            # 解析中央氣象署預設的五大基本天氣要素
            wx = weather_elements[0]['time'][0]['parameter']['parameterName']       # 天氣現象
            pop = weather_elements[1]['time'][0]['parameter']['parameterName']      # 降雨機率
            min_temp = weather_elements[2]['time'][0]['parameter']['parameterName'] # 最低溫度
            ci = weather_elements[3]['time'][0]['parameter']['parameterName']       # 舒適度
            max_temp = weather_elements[4]['time'][0]['parameter']['parameterName'] # 最高溫度
            
            return {
                "wx": wx,
                "pop": pop,
                "min_temp": min_temp,
                "max_temp": max_temp,
                "ci": ci
            }
    except Exception as e:
        print(f"Fetch CWA API Error: {e}")
    return None

def get_aqi_data(city):
    # 環境部環境資料開放平臺 AQI API (此為公開資料，利用 limit 篩選全台測站)
    url = "https://data.moenv.gov.tw/api/v2/aqx_p_432?api_key=e8dd42e6-9b8b-43f8-991e-b3dee723a52d&limit=100&format=JSON"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()
            records = data.get('records', [])
            
            # 比對傳入的縣市名稱（例如比對 "臺中" 是否在該測站的 county 欄位中）
            for record in records:
                if city[:2] in record.get('county', ''):
                    return {
                        "aqi": record.get('aqi', 'N/A'),
                        "status": record.get('status', '未知'),
                        "pollutant": record.get('mainpollutant', '無(空氣良好)') if record.get('mainpollutant', '') != '' else '無'
                    }
    except Exception as e:
        print(f"Fetch AQI API Error: {e}")
    return None
