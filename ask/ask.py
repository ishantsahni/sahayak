from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

MODEL = "gpt-4.1-mini"

PRICES = {
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
}

USD_TO_INR = 95.0


def turn_cost(usage):
    price = PRICES[MODEL]
    input_cost = usage.prompt_tokens * price["input"] / 1_000_000
    output_cost = usage.completion_tokens * price["output"] / 1_000_000
    return input_cost + output_cost


messages = [
    {"role": "system", "content": "You are a concise, friendly assistant!"}
]


def chat(messages):
    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},
    )

    reply = ""
    for chunk in stream:
        if chunk.choices:
            piece = chunk.choices[0].delta.content
            if piece:
                print(piece, end="", flush=True)
                reply += piece

    print()
    return reply, chunk.usage

total_usd = 0.00


try:
    while True:
        user_input = input("You: ")

        if user_input.strip().lower() == "quit":
            print("Bye!")
            break

        messages.append({"role": "user", "content": user_input})

        print("Bot: ", end="", flush=True)
        reply, usage = chat(messages)

        cost_usd = turn_cost(usage)
        cost_inr = cost_usd * USD_TO_INR
        total_usd = total_usd + cost_usd
        total_inr = total_usd * cost_inr
        print(f" [prompt: {usage.prompt_tokens} | completion: {usage.completion_tokens} | cost: ${cost_usd:.6f} / ₹{cost_inr:.4f}]")
        print(f" [session total: ${total_inr:.6f} / ₹{total_inr:.4f}]")

        messages.append({"role": "assistant", "content": reply})
except KeyboardInterrupt:
    print("\nBye!")