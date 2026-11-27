
import os
import time
import requests
from dotenv import load_dotenv
from flagsmith import Flagsmith

load_dotenv(override=True)

env_key = os.environ["FLAGSMITH_ENVIRONMENT_KEY"].strip()

client = Flagsmith(
    environment_key=env_key,
    api_url="https://edge.api.flagsmith.com/api/v1/"
)


def get_checkout_status():
    flags = client.get_environment_flags()
    return flags.is_feature_enabled("new_checkout")


def rollback_checkout():

    key = os.environ["FLAGSMITH_MANAGEMENT_KEY"].strip()

    headers = {
        "Authorization": f"Api-Key {key}",
        "Content-Type": "application/json"
    }

    url = (
        "https://api.flagsmith.com/api/v1/"
        f"environments/{env_key}/featurestates/"
    )

    response = requests.get(
        url,
        headers=headers,
        params={"feature_name": "new_checkout"},
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    states = data.get("results", []) if isinstance(
        data, dict
    ) else data

    if len(states) != 1:
        raise ValueError("Expected exactly one feature state")

    state = states[0]
    feature = state["feature"]

    feature_id = (
        feature["id"] if isinstance(feature, dict)
        else feature
    )

    update_url = (
        "https://api.flagsmith.com/api/__future__/"
        f"environments/{env_key}/features/{feature_id}/"
    )

    payload = {
        "environment_default": {
            "enabled": False
        }
    }

    result = requests.patch(
        update_url,
        headers=headers,
        json=payload,
        timeout=15
    )

    if not result.ok:
        print("API status:", result.status_code)
        print("API error details:", result.text)

    result.raise_for_status()

    for attempt in range(10):
        if not get_checkout_status():
            print("Flagsmith update verified successfully!")
            return True

        time.sleep(2)

    raise RuntimeError(
        "Update submitted, but flag OFF status is not verified."
    )


if __name__ == "__main__":
    try:
        status = get_checkout_status()
        print("Connected to Flagsmith successfully!")
        print("New checkout:", "ON" if status else "OFF")
    except Exception as e:
        print("Connection failed:", e)
