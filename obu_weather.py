import csv
from datetime import datetime
import requests


def fetch_obu_weather():
    # 愛知県大府市の緯度・経度
    latitude = 35.0089
    longitude = 136.9628

    # Open-Meteo API（登録不要の無料気象API）
    url = "https://open-meteo.com"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum"],
        "timezone": "Asia/Tokyo",
    }

    print("大府市の気象データを取得中...")
    response = requests.get(url, params=params)

    # 通信が成功したかチェック
    if response.status_code != 200:
        print(f"データの取得に失敗しました。ステータスコード: {response.status_code}")
        return

    data = response.json()
    daily = data["daily"]

    # 保存するCSVファイル名（例: obu_weather_20261205.csv）
    today_str = datetime.now().strftime("%Y%m%d")
    filename = f"obu_weather_{today_str}.csv"

    # CSVファイルへの書き込み（Excelで文字化けしないよう utf-8-sig を指定）
    with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        # ヘッダー行
        writer.writerow(["日付", "最高気温(℃)", "最低気温(℃)", "降水量(mm)", "農作業アラート"])

        # 7日分のデータを1日ずつ処理
        for i in range(len(daily["time"])):
            date = daily["time"][i]
            max_temp = daily["temperature_2m_max"][i]
            min_temp = daily["temperature_2m_min"][i]
            rain = daily["precipitation_sum"][i]

            # 簡易的な農作業アラート判定（独自ロジック）
            alerts = []
            if max_temp >= 25.0:
                alerts.append("高温注意")
            if min_temp <= 5.0:
                alerts.append("低温注意")
            if rain >= 10.0:
                alerts.append("大雨・水やり調整")

            alert_text = " / ".join(alerts) if alerts else "通常"

            # CSVに1行書き込み
            writer.writerow([date, max_temp, min_temp, rain, alert_text])
            print(f"{date}: 最高 {max_temp}℃ / 最低 {min_temp}℃ / 降水量 {rain}mm [{alert_text}]")

    print(f"\n完了！データを '{filename}' に保存しました。")


if __name__ == "__main__":
    fetch_obu_weather()
