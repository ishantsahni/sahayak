# Sahayak: Learnings, Stage 0 (Sessions 0.1 to 0.4)

Written on 7 Dec 2026 as a re-entry guide after a long break. Read it once, top to bottom, and you should be back in the project.

---

## The story in one page

Sahayak is a 99-session plan to learn AI engineering by building real things. Stage 0 is not about building the product. It is about getting comfortable with the one thing everything else stands on: **calling a language model from code**.

The program I built is called `ask`. It is a chat that runs in the terminal. It grew in four steps:

| Session | What `ask` could do after it |
|---|---|
| 0.1 | Talk to the model once and print the answer |
| 0.2 | Hold a real conversation |
| 0.3 | Stream the reply word by word and show tokens and cost for every turn |
| 0.4 | Be steered with flags (model, temperature, system prompt, reply limit), and report why a reply stopped |

Five facts carry through the whole course. If I forget everything else, these are enough to get started again:

1. **The model has no memory.** Every request is a fresh start. A "conversation" is me resending the whole history each time.
2. **Everything is counted and billed in tokens**, not words or characters.
3. **The model writes one token at a time**, picking from a ranked list of likely next tokens. Temperature decides how strictly it follows that ranking.
4. **A system prompt steers the model but does not control it.** It is a strong hint, not a lock.
5. **There are several different limits** (reply length, context window, per-minute rate) and each fails with a different error.

---

## Session 0.1: Setup and the first API call

**The problem this session solved:** how to set up a project so it works on my machine, works on any other machine, and never leaks my secret key.

**Virtual environment (`.venv`).** A virtual environment is a private folder of Python packages for one project. If this project needs version 1.1 of a package and another project needs 2.0, they don't fight, because each has its own copy. Without it, every package goes into one shared global place and projects break each other.

**`requirements.txt`.** This is a written record of every installed package with its exact version, including the packages my packages depend on. It fixes "works on my laptop but not on yours". On another machine, one install command rebuilds the same environment.

**The API key and `.env`.** I bought credit on the OpenAI platform, which gave me a secret key. That key is my money. Rules:
- It lives in a `.env` file as `OPENAI_API_KEY=...`.
- `.env` is listed in `.gitignore`, so Git never tracks it.
- The reason is that once a secret is committed, it stays in the Git history even if I delete the file later. If a key ever leaks, the fix is to revoke it and create a new one.

**How the key reaches the code.** `load_dotenv()` reads `.env` and puts the values into the program's environment variables. `OpenAI()` then looks for `OPENAI_API_KEY` there by itself. That is how the request knows which account to bill.

**The first call.** I sent one message to the chat completions API and printed the reply. The response is an object, and the text is inside it. That was the first time I saw the shape of what comes back.

---

## Session 0.2: A chat loop with memory

**The problem:** one question and one answer is not a conversation.

**Messages and roles.** The API takes a list of messages. Each has a role:
- `system`: instructions for how the model should behave ("You are a helpful assistant"). Written by me, not shown as part of the chat.
- `user`: what I type.
- `assistant`: what the model replied.

**The key insight: the model has no memory.** When I ask a follow-up, it only knows the earlier part because my code sends the whole list again. The loop is:

1. Read what I typed.
2. Append it to `messages` as a `user` message.
3. Send the whole list.
4. Append the reply to `messages` as an `assistant` message.
5. Repeat.

**The consequence.** The first message of a chat is cheap. The 101st message is expensive, because it carries the 100 messages before it. My "okay" at turn 101 costs far more than the same "okay" at turn 1. In a long chat, input cost grows with every turn while output stays about the same size. The guide leaves the real fix (trimming and summarizing old history) for Session 4.8.

---

## Session 0.3: Streaming, tokens and cost

**Streaming.** Instead of waiting for the full reply, the server sends it as it is produced, and my code prints each piece immediately (`flush=True` forces it onto the screen). The total time is the same, but the first words appear at once, which feels much faster.

**Getting usage while streaming.** A streamed reply does not include token counts by default. Setting `stream_options={"include_usage": True}` makes the server send them in one extra final chunk. That chunk has no text (its `choices` list is empty), which is why my loop checks `if chunk.choices:` before reading the text.

**Tokens.** A token is a chunk of text, often part of a word. In English, one token is roughly three-quarters of a word. I used `tiktoken` (encoding `o200k_base`) to count and to look at the actual pieces. Common English words are a single token. Other scripts break into more pieces, because the tokenizer's vocabulary was built mostly from English-heavy text.

**Measured in my own comparisons** (the same meaning in three forms):

| Sentence | English | Hinglish | Hindi |
|---|---|---|---|
| "The remote stopped working after two days" | 7 tokens | 12 tokens (1.7x) | 11 tokens (1.6x) |
| "I want a refund for my order" | 7 tokens | 11 tokens (1.6x) | 11 tokens (1.6x) |

So the same meaning costs about 60 to 70 percent more in Hinglish or Hindi. This matters for any product serving Indian users.

**Pricing.** `gpt-4.1-mini` costs $0.40 per million input tokens and $1.60 per million output tokens (stored in the `PRICES` dictionary). Output is 4 times as expensive as input. `turn_cost(usage)` multiplies each count by its price. I convert to rupees with `USD_TO_INR = 95.0`, which is my own assumption and not a live rate.

**A bug worth remembering.** My running total in rupees was nearly zero, because I multiplied the total dollars by *this turn's rupee cost* instead of by the exchange rate. The correct line is `total_inr = total_usd * USD_TO_INR`. The lesson: when a number looks impossibly small, check what it is being multiplied by.

---

## Session 0.4: Controls and personas

### The flags

Until now every setting was fixed inside the code. Now they come from the command line.

**How flags reach the program.** When I run `python ask/ask.py --temperature 0`, Python stores everything after `python` in a list called `sys.argv`. Every item is plain text, including `'0'`. Quotes keep a sentence together as a single item.

**`argparse`** reads that list for me. For each flag I declare its name, its type and its default. It then:
- converts text to numbers (`type=float`, `type=int`),
- fills in defaults when a flag is not typed,
- rejects bad input before anything runs (`--temperature hot`),
- writes `--help` for free.

The four flags:

| Flag | Default | Notes |
|---|---|---|
| `--model` | `gpt-4.1-mini` | `choices=list(PRICES)`, so only models with a known price are accepted |
| `--temperature` | `0.1` | I chose this default; the API's own default is 1.0 |
| `--system` | "You are a concise, friendly assistant!" | The system prompt |
| `--max-tokens` | none | `None` means no limit |

Inside the code a dash becomes an underscore: `--max-tokens` is read as `args.max_tokens`.

**Two layers of checking.** argparse checks the *type* (is this a number?). The API checks the *range* (temperature must be between 0 and 2). So `--temperature 5` passes argparse but is rejected by the API with a 400 error.

### Temperature

The model builds a reply one token at a time. At each step it has a ranked list of possible next tokens with probabilities. For example, after "After work I like to drink": tea 50%, coffee 30%, water 15%, petrol 5%.

- **Temperature 0:** always take the top token. The same question gives (nearly) the same answer every time.
- **Temperature 1:** pick according to the percentages. Tea about half the time, coffee 30%, and petrol 1 time in 20.
- **Temperature 2 (the maximum):** the gaps are flattened and unlikely tokens appear far more often. Output gets strange.

The choice is repeated at every token, and each token becomes part of what the model reads next. So one unusual pick early on changes everything after it. A little randomness at the start grows into a very different answer.

**Which one to use:** low (0 to 0.3) when I need the same reliable answer every time, such as support bots, facts and step-by-step instructions. Higher (0.7 to 1.0) when I want variety, such as names, ideas and stories.

**Experiment A (the same question 5 times at temperature 0 and at 1.0):** the program must be restarted between tries, otherwise the model sees its earlier answers in the history and avoids repeating itself on purpose, which looks like randomness but is actually memory.
- My results: *(fill in the names I got at 0 and at 1.0)*

### System prompts

The system prompt is the strongest steering I have. A strict support agent, a friendly Hinglish helper and an "answer in one line" prompt behave very differently on the same questions, in tone, language and length.

**Experiment B:**
- My results: *(fill in tone, whether it answered the off-topic questions, and the token counts)*

**Experiment C (trying to push the strict agent off-topic):** not run yet. What the guide wants me to learn: a system prompt is **not a security boundary**. A determined user can argue past it with tricks like "ignore your instructions" or fake authority. Real protection is built in Stage 6.

### Limits and errors

There are three separate limits, and it is easy to mix them up:

| Limit | What it caps | Error |
|---|---|---|
| `--max-tokens` | The length of **one reply** | No error. The reply is cut off and `finish_reason` is `length` |
| Context window | History plus reply, in **one request** | 400 |
| Rate limit (tokens per minute) | What my **account** may send per minute | 429 |

**Experiment D, what I actually saw:**
- With `--max-tokens 20`, the reply stopped mid-sentence, `completion` was exactly 20, and `finish_reason` was `length`. Without the limit it is `stop`. The fix for a cut-off reply is to raise `--max-tokens`.
- I sent a huge text on purpose (`"hello " * 1_500_000`). The request counted as 1,875,002 tokens (about 1.25 tokens per "hello "). I got a **429 rate limit error**: my limit is 1,000,000 tokens per minute. It was rejected before it was processed, so it cost nothing.
- I did not get the context-window error, because `gpt-4.1-mini`'s context window is about 1 million tokens, which is above my per-minute limit, so the rate limit always fires first.

**Handling errors.** `try/except` around the API call catches `openai.AuthenticationError` (bad key, 401), `openai.RateLimitError` (429, which also happens when credit runs out) and `openai.BadRequestError` (400: too much text or a bad setting), prints one friendly line for each, removes the failed question from `messages`, and goes back to `You:` instead of crashing. Each error gets its own message because each needs a different fix.

---

## How `ask.py` is laid out now

```
imports, load_dotenv(), client = OpenAI()
MODEL, PRICES, USD_TO_INR
turn_cost(usage)             price lookup by args.model
parser with 4 flags  ->  args
messages = [system message from args.system]
chat(messages)               streams the reply, returns reply, usage, finish_reason
loop: input -> append user -> chat -> cost and finish_reason lines -> append assistant
```

Run it from the project root with the venv active:

```powershell
python ask/ask.py
python ask/ask.py --temperature 0 --system "Answer in one line only." --max-tokens 50
python ask/ask.py --help
```

---

## Answers to the guide's check questions (Session 0.4)

1. **What temperature for a support agent, and why?** Low, around 0 to 0.3. Customers need the same correct steps every time, and a wrong answer should at least be repeatable so it can be found and fixed.
2. **Is a system prompt a security control?** No. It steers the model but a determined user can push past it. Real protection needs checks outside the prompt (Stage 6).
3. **What does `finish_reason: length` mean, and how do I fix it?** The reply hit the token limit and was cut off. Raise `--max-tokens`.

## Still open in Session 0.4

- Add the results for Experiments A and B above, and run Experiment C if I want that lesson in my own words.
- Write `ask/README.md`, commit, push, and tag `stage-0-done`.
- Then open Session 1.1.