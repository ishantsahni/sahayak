import tiktoken

enc = tiktoken.get_encoding("o200k_base")

def count_tokens(text):
    return len(enc.encode(text))

def show_tokens(text):
    ids = enc.encode(text)
    print(f"\n{text} -> {len(ids)} tokens")
    for i in ids:
        piece = enc.decode_single_token_bytes(i)
        print(" ", i, piece, piece.decode("utf-8", errors="replace"))

comparisons = [
    (
        "I liked this product",
        "Mujhe yeh product pasand aaya",
        "मुझे यह प्रोडक्ट पसंद आया",
    ),
    (
        "The remote stopped working after two days",
        "Remote do din baad kaam karna band ho gaya",
        "रिमोट दो दिन बाद काम करना बंद हो गया",
    ),
    (
        "I want a refund for my order",
        "Mujhe apne order ka refund chahiye",
        "मुझे अपने ऑर्डर का रिफंड चाहिए",
    ),
]

for english, hinglish, hindi in comparisons:
    en = count_tokens(english)
    hg = count_tokens(hinglish)
    hi = count_tokens(hindi)

    print(f"\nEnglish:  {en:3} tokens | {english}")
    print(f"Hinglish: {hg:3} tokens | {hinglish}  ({hg / en:.1f}x English)")
    print(f"Hindi:    {hi:3} tokens | {hindi}  ({hi / en:.1f}x English)")