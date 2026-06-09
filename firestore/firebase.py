import os
import json
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore

# 從環境變數讀取完整的 Service Account Credentials JSON 字串
fb_config = os.environ.get('FIREBASE_SERVICE_ACCOUNT')

if fb_config and not firebase_admin._apps:
    try:
        cred_dict = json.loads(fb_config)
        cred = credentials.Certificate(cred_dict)
        firebase_admin.initialize_app(cred)
        print("Firebase Admin SDK initialized successfully.")
    except Exception as e:
        print(f"Firebase Initialization Failed: {e}")

def log_user_query(user_id, city, query_type):
    """
    將使用者的查詢行為儲存至 Google Firestore
    """
    if not firebase_admin._apps:
        print("Firestore client is unavailable.")
        return

    try:
        db = firestore.client()
        current_time = datetime.utcnow() # 建議使用 UTC 時間確保雲端平台部署一致性

        # 1. 更新使用者動態 (Collection: users)
        user_ref = db.collection('users').document(user_id)
        user_ref.set({
            'userId': user_id,
            'lastQueryCity': city,
            'lastQueryType': query_type,
            'lastActiveTime': current_time
        }, merge=True)

        # 2. 寫入流水日誌 (Collection: weather_logs)
        log_ref = db.collection('weather_logs').document()
        log_ref.set({
            'userId': user_id,
            'city': city,
            'queryType': query_type,
            'timestamp': current_time
        })
        print(f"Firestore logged successfully: {user_id} queried {city} for {query_type}")
    except Exception as e:
        print(f"Firestore Write Error: {e}")
