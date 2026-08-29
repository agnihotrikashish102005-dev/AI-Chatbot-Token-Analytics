# NOTE: Ye rates approx hain, Groq ki official pricing page se verify kar lena
# (console.groq.com/settings/billing/pricing) kyunki rates change ho sakte hain.
# model: openai/gpt-oss-120b ke liye price per 1 million tokens (USD)
PRICE_PER_MILLION_INPUT = 0.15
PRICE_PER_MILLION_OUTPUT = 0.60


def calculate_cost(input_tokens: int, output_tokens: int) -> float:
    input_cost = (input_tokens / 1_000_000) * PRICE_PER_MILLION_INPUT
    output_cost = (output_tokens / 1_000_000) * PRICE_PER_MILLION_OUTPUT
    return round(input_cost + output_cost, 8)


def estimate_tokens(text: str) -> int:
    """
    Rough estimate jab exact token count na mile (streaming ke case mein).
    Groq/OpenAI style models mein average ~1.3 tokens per word hota hai.
    Ye sirf approximation hai, exact nahi.
    """
    word_count = len(text.split())
    return int(word_count * 1.3)
