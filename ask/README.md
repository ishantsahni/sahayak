# ask

A small command-line chat program for OpenAI models. It streams replies, remembers the conversation, and prints tokens and cost (in $ and ₹) for every turn.

## Setup

1. Activate the venv (Python 3.11).
2. Put your key in a `.env` file in the project root:

   ```
   OPENAI_API_KEY=your-key-here
   ```

## Run

From the project root:

```powershell
python ask/ask.py
```

Type `quit` or press Ctrl+C to exit.

## Flags

| Flag | Default | What it does |
|---|---|---|
| `--model` | `gpt-4.1-mini` | Model to use. Only models listed in `PRICES` are allowed, so the cost can always be calculated. |
| `--temperature` | `0.1` | 0 gives nearly the same answer every time. Higher gives more variety. The API accepts 0 to 2. |
| `--system` | `You are a concise, friendly assistant!` | System prompt: who the model should act as. |
| `--max-tokens` | no limit | Maximum length of the reply in tokens. If the reply is cut off, `finish_reason: length` is printed. |

## Examples

Support-style assistant, repeatable answers:

```powershell
python ask/ask.py --temperature 0 --system "You are a support agent for an electronics store. Only answer questions about electronics."
```

Creative brainstorming:

```powershell
python ask/ask.py --temperature 1.0
```

One-line answers, capped length:

```powershell
python ask/ask.py --system "Answer in one line only." --max-tokens 50
```

See all flags:

```powershell
python ask/ask.py --help
```

## What each turn prints

```
[prompt: 26 | completion: 20 | cost: $0.000042 / ₹0.0040]
[session total: $0.000042 / ₹0.0040]
[finish_reason: stop]
```

- `prompt` is the tokens sent (system prompt plus the whole history).
- `completion` is the tokens the model wrote.
- `finish_reason` is `stop` if the model finished, or `length` if it hit `--max-tokens`.

## Errors

A wrong API key, a rate limit, or a rejected request (for example, a bad temperature or too much text) prints a one-line message. The chat keeps running.