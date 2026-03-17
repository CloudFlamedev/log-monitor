import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

def summarize_errors(service: str, error_messages: list[str]) -> str:
    if not error_messages:
        return "No errors to summarize."

    errors_text = "\n".join(f"- {msg}" for msg in error_messages)

    prompt = f"""You are a DevOps engineer analyzing production logs.
The service '{service}' triggered an alert with these errors:

{errors_text}

In 2-3 sentences, summarize what went wrong, how critical it is, and what action should be taken."""

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    return response.text.strip()


if __name__ == '__main__':
    test_errors = [
        "Database connection refused",
        "SSL certificate expired"
    ]
    summary = summarize_errors("auth-service", test_errors)
    print("AI Summary:")
    print(summary)
