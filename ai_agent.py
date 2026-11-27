
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)


def analyze_incident(stable, experimental, flag_enabled):

    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    )

    performance_data = {
        "feature": "new_checkout",
        "flag_enabled": flag_enabled,
        "stable_checkout": stable,
        "experimental_checkout": experimental
    }

    prompt = f"""
    You are FlagGuardian, an AI release safety agent.

    Analyze the following simulated application
    performance data:

    {json.dumps(performance_data, indent=2)}

    Provide:
    1. Incident summary
    2. Severity level
    3. Suspected cause
    4. Performance comparison
    5. Recommended action
    6. Reason for the recommendation

    Use only the supplied data.
    Do not invent statistics.
    Mention uncertainty about the cause.
    If data is insufficient, recommend monitoring.
    If the flag is already disabled, do not recommend
    disabling it again.
    Never execute changes without human approval.

    Keep your response concise and professional.
    """

    response = client.models.generate_content(
        model=os.environ["GEMINI_MODEL"],
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("AI returned an empty response")

    return response.text


if __name__ == "__main__":

    # Example data for testing the AI connection
    stable = {
        "total_requests": 100,
        "success_rate": 98,
        "error_rate": 2,
        "average_latency": 199.05
    }

    experimental = {
        "total_requests": 200,
        "success_rate": 66,
        "error_rate": 34,
        "average_latency": 1020.12
    }

    try:
        result = analyze_incident(
            stable, experimental, True
        )

        print("\nFLAGGUARDIAN AI ANALYSIS\n")
        print(result)

    except Exception as e:
        print("AI connection failed:", e)
