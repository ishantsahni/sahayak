from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

huge_text = "hello" * 1_500_000

response = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[{"role": "user", "content": huge_text}]
)

print(response.choices[0].message.content)