from google import genai
from google.genai import types
from config.settings import Settings


client = genai.Client(api_key=Settings().GEMINI_API_TOKEN)

FALLBACK_MODELS = [
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
]


def should_retry(status_code: int | None) -> bool:
    """
    Temporary failures that may succeed on retry.
    """
    return status_code in {
        408,  # Request Timeout
        429,  # Rate Limit
        500,  # Internal Server Error
        502,  # Bad Gateway
        503,  # Service Unavailable
        504,  # Gateway Timeout
    }

def get_medical_response(question, max_tokens=250):
    medical_prompt = f"""
        Answer only medical questions.
        If the question is not medical, reply:
        'I only provide medical-related information.'

        Answer in:
            - complete all sentences
            - include only the most relevant information


        Question: {question}
    """

    last_error = None

    for model in FALLBACK_MODELS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=medical_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    top_p=0.5,
                    max_output_tokens=max_tokens,
                ),
            )

            print(f"Response generated using {model}")
            print(response.text)
            print("type of response", type(response))
            print("response: ", response)
            return response.text

        except Exception as e:
            status_code = getattr(e, "code", None)

            print(f"{model} failed: {e}")

            if should_retry(status_code):
                print(f"Retryable error ({status_code})")
                continue

            raise

    raise Exception(
        f"All Gemini models failed. Last error: {last_error}"
    )
