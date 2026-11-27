
import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

key = os.environ["FLAGSMITH_MANAGEMENT_KEY"]

url = "https://api.flagsmith.com/api/v1/organisations/"

headers = {
    "Authorization": f"Api-Key {key}"
}

response = requests.get(
    url, headers=headers, timeout=15
)

print("Status code:", response.status_code)

if response.status_code == 200:
    print("Management API connected successfully!")
else:
    print("Management API connection failed.")
