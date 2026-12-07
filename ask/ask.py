from dotenv import load_dotenv
from openai import OpenAI
import argparse
import openai

load_dotenv()
client = OpenAI()

MODEL = "gpt-4.1-mini"

PRICES = {
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
}

USD_TO_INR = 95.0


def turn_cost(usage):
    price = PRICES[args.model]
    input_cost = usage.prompt_tokens * price["input"] / 1_000_000
    output_cost = usage.completion_tokens * price["output"] / 1_000_000
    return input_cost + output_cost

parser = argparse.ArgumentParser()
parser.add_argument("--model", default=MODEL, choices=list(PRICES))
parser.add_argument("--temperature", type=float, default=0.1)
parser.add_argument("--system", default="You are a concise, friendly assistant!")
parser.add_argument("--max-tokens", type=int, default=None)
args = parser.parse_args()

messages = [
    {"role": "system", "content": args.system}
]



def chat(messages):
    stream = client.chat.completions.create(
        model=args.model,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},
        temperature=args.temperature,
        max_completion_tokens=args.max_tokens
    )

    reply = ""
    finish_reason = None
    for chunk in stream:
        if chunk.choices:
            choice = chunk.choices[0]
            piece = choice.delta.content
            if piece:
                print(piece, end="", flush=True)
                reply += piece
            if choice.finish_reason:
                finish_reason = choice.finish_reason

    print()
    return reply, chunk.usage, finish_reason

total_usd = 0.00


try:
    while True:
        user_input = input("You: ")

        if user_input.strip().lower() == "quit":
            print("Bye!")
            break

        messages.append({"role": "user", "content": user_input})

        print("Bot: ", end="", flush=True)
        
        try:
            reply, usage, finish_reason = chat(messages)
        except openai.AuthenticationError:
            print("\n [error: your API key is wrong or missing. Check OPENAI_API_KEY in .env]")
            messages.pop()
            continue
        except openai.RateLimitError:
            print("\n [error: too many requests, too many tokens per minute, or your credit has run out. Wait a minute and try again]")
            messages.pop()
            continue
        except openai.BadRequestError as e:
            print(f"\n [error: the request was rejected, usually too much text or a bad setting. Details: {e.message}]")
            messages.pop()
            continue


        cost_usd = turn_cost(usage)
        cost_inr = cost_usd * USD_TO_INR
        total_usd = total_usd + cost_usd
        total_inr = total_usd * USD_TO_INR
        print(f" [prompt: {usage.prompt_tokens} | completion: {usage.completion_tokens} | cost: ${cost_usd:.6f} / ₹{cost_inr:.4f}]")
        print(f" [session total: ${total_usd:.6f} / ₹{total_inr:.4f}]")
        print(f" [finish_reason: {finish_reason}]")

        if(finish_reason == "length"):
            print(f" [reply was cut off: raise --max-tokens]")

        messages.append({"role": "assistant", "content": reply})
except KeyboardInterrupt:
    print("\nBye!")