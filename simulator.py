
import requests
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:5000/api/checkout"


def simulate_customer(customer_id):
    try:
        response = requests.post(URL, timeout=20)
        data = response.json()

        if "success" not in data:
            print(f"Customer {customer_id}: API error")
            return

        status = "SUCCESS" if data["success"] else "FAILED"

        print(
            f"Customer {customer_id}: {status} | "
            f"{data['version']} | "
            f"{data['response_time']} ms"
        )

    except requests.RequestException as e:
        print(f"Customer {customer_id}: {e}")


if __name__ == "__main__":
    print("Starting traffic simulation...\n")

    with ThreadPoolExecutor(max_workers=5) as executor:
        list(executor.map(simulate_customer, range(1, 101)))

    print("\nTraffic simulation completed!")
