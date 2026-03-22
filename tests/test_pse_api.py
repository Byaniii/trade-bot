import requests

headers = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://edge.pse.com.ph/"
}

# Fetch charting data using cmpy_id = 86 (JFC)
url = "https://edge.pse.com.ph/common/DisclosureCnsCEdgeApiService/getQuoteHistory"
payload = {
    "cmpy_id": 86,
    "security_id": 259, # Usually cmpy_id but sometimes different. We can get it from the page
    "startDate": "12-01-2023",
    "endDate": "03-01-2024"
}

res = requests.post("https://edge.pse.com.ph/companyPage/stockData.do", data={"cmpy_id": 86}, headers=headers)
print("Stock Data:", res.status_code)

# Try fetching via company charting API
res2 = requests.post("https://edge.pse.com.ph/companyTradingInfo/getChartData.ax", data={"cmpy_id": "86", "security_id": "259", "startDate": "12-01-2023", "endDate": "03-01-2024"}, headers=headers)
print("Chart Data Status:", res2.status_code)
try:
    data = res2.json()
    print("Keys:", data.keys())
    print("Records count:", len(data.get('chartData', [])))
except Exception as e:
    print(e)
    print(res2.text[:200])

