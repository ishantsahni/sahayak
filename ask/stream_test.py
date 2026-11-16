from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

stream = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[{"role": "user", "content": "Explain how a TV remote work in 6 sentences."}],
    stream=True,
    stream_options={"include_usage": True}
)

for chunk in stream:
    if chunk.choices:
        piece = chunk.choices[0].delta.content

        if piece:
            print(piece, end="", flush=True)

print()
print("usage:", chunk.usage)
