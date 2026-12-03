import requests

url = "https://stream.wikimedia.org/v2/stream/recentchange"
headers = {"User-Agent": "realtime-data-platform/0.1 (bulat2444@gamil.com)"}

r = requests.get(url, headers=headers, stream=True)

for line in r.iter_lines():
    if line:
        print(line.decode())