import os
import json
import time

from dotenv import load_dotenv
from subconscious import Subconscious

from models import EarningsAnalysis, BlogPost, TwitterThread


load_dotenv()

client = Subconscious(api_key=os.environ["SUBCONSCIOUS_API_KEY"])


def analyze_earnings(company: str) -> dict:
    instructions = f"""You are a senior equity research analyst at Goldman Sachs. Your task is to analyze the most recent quarterly earnings for {company}.

STEP 1: Search the web for the most recent earnings call transcript, earnings report, press release, or quarterly results for {company}. Try multiple searches if needed — search for "{company} earnings Q4 2025" or "{company} quarterly results 2025" or "{company} earnings call transcript".

STEP 2: If you find an earnings transcript URL, use the page_reader tool to read the full transcript for deeper analysis.

STEP 3: Analyze the earnings data thoroughly and provide:
- Key financial metrics with ACTUAL numbers (revenue in dollars, EPS, margins, growth rates). Do NOT make up numbers — only report what you find.
- Overall sentiment — would a Wall Street analyst be bullish, bearish, or neutral after this call?
- Executive summary — a 2-3 sentence TL;DR a portfolio manager could read in 10 seconds
- Top highlights — the 4-5 most important things said on the call
- Bull case and bear case — specific to THIS quarter's results, not generic
- The 3 most notable analyst Q&A exchanges — what firms asked, what management said, and what it signals
- Things to watch — upcoming catalysts, risks, or events that will matter next quarter
- Competitive positioning — how does this earnings report position them vs peers

Be specific. Use real numbers. Cite what you found."""

    try:
        run = client.run(
            engine="tim-gpt-heavy",
            input={
                "instructions": instructions,
                "tools": [
                    {"type": "platform", "id": "web_search"},
                    {"type": "platform", "id": "news_search"},
                    {"type": "platform", "id": "page_reader"},
                ],
                "answerFormat": EarningsAnalysis,
            },
            options={"await_completion": True},
        )
        result = {
            "answer": run.result.answer,
            "reasoning": getattr(run.result, "reasoning", None),
        }
        return result
    except Exception as e:
        print(f"Error analyzing earnings for {company}: {e}")
        return None


def write_blog_post(earnings_data: dict) -> dict:
    """Agent 2: Convert earnings analysis into a casual blog post for retail investors."""
    key_metrics = earnings_data.get("key_metrics", {}) or {}
    instructions = f"""You are a financial content writer for a popular investing newsletter like Morning Brew or The Hustle. Your audience is retail investors aged 20-35 who are smart but not finance professionals.

You're writing about this company's latest earnings. Here is the structured analysis from our research team:

Company: {earnings_data.get('company', 'Unknown')}
Ticker: {earnings_data.get('ticker', '')}
Quarter: {earnings_data.get('quarter', '')}

Executive Summary: {earnings_data.get('executive_summary', '')}

Key Metrics:
- Revenue: {key_metrics.get('revenue', 'N/A')}
- EPS: {key_metrics.get('earnings_per_share', 'N/A')}
- YoY Growth: {key_metrics.get('yoy_revenue_growth', 'N/A')}
- Guidance: {key_metrics.get('guidance', 'N/A')}
- Gross Margin: {key_metrics.get('gross_margin', 'N/A')}

Highlights:
{chr(10).join('- ' + h for h in earnings_data.get('key_highlights', []))}

Bull Case: {earnings_data.get('bull_case', '')}
Bear Case: {earnings_data.get('bear_case', '')}

Things to Watch: {', '.join(earnings_data.get('things_to_watch', []))}

WRITING RULES:
1. Title should be catchy and attention-grabbing but NOT clickbait garbage. Think smart-casual.
2. Write like you're explaining to a friend over coffee. Use "you" and "your portfolio".
3. Use real numbers from the data. Don't be vague.
4. Structure with short paragraphs and ## subheadings in markdown.
5. Include a "So What?" section that tells the reader what this means for THEM.
6. Include a "The Bottom Line" section at the end with a clear takeaway.
7. Keep it 400-600 words. No fluff.
8. Sprinkle in personality — analogies, mild humor, pop culture references are good.
9. Do NOT give explicit buy/sell recommendations. Say things like "worth watching" or "keep on your radar".
10. The body should be fully formatted in markdown."""

    try:
        run = client.run(
            engine="tim-gpt",
            input={
                "instructions": instructions,
                "answerFormat": BlogPost,
            },
            options={"await_completion": True},
        )
        return run.result.answer
    except Exception as e:
        print(f"Error writing blog post: {e}")
        return None


def generate_twitter_thread(earnings_data: dict, blog_post: dict) -> dict:
    """Agent 3: Create a viral Twitter/X thread from earnings analysis and blog post."""
    key_metrics = earnings_data.get("key_metrics", {}) or {}
    instructions = f"""You are a fintwit (financial Twitter) expert who creates viral earnings threads. Your threads get thousands of likes because they break down complex earnings into simple, punchy tweets.

You're creating a thread about {earnings_data.get('company', '')} ({earnings_data.get('ticker', '')}) {earnings_data.get('quarter', '')} earnings.

Here's the data:
- Revenue: {key_metrics.get('revenue', 'N/A')}
- EPS: {key_metrics.get('earnings_per_share', 'N/A')}
- YoY Growth: {key_metrics.get('yoy_revenue_growth', 'N/A')}
- Sentiment: {earnings_data.get('overall_sentiment', '')} ({earnings_data.get('sentiment_score', '')}/10)

Key highlights:
{chr(10).join('- ' + h for h in earnings_data.get('key_highlights', []))}

Bull case: {earnings_data.get('bull_case', '')}
Bear case: {earnings_data.get('bear_case', '')}

Blog title for reference: {blog_post.get('title', '')}

THREAD RULES:
1. Hook tweet MUST stop the scroll. Start with something like "🚨 $NVDA just reported earnings. Here's everything you need to know:" or "{earnings_data.get('company', '')} just printed {key_metrics.get('revenue', '')} in revenue. Let that sink in."
2. EVERY tweet must be under 280 characters. This is a HARD limit. Count characters.
3. Use the 🧵 emoji on the hook tweet to signal it's a thread.
4. Thread should be 5-8 tweets total (including hook and closing).
5. Each tweet should cover ONE point. Don't cram.
6. Use emojis strategically — 📈 for good numbers, 📉 for bad, 🔑 for key points, ⚠️ for warnings.
7. Tweet 2-3 should cover the headline numbers (revenue, EPS, growth).
8. Tweet 4-5 should cover the narrative (bull/bear case, key highlights).
9. Second-to-last tweet should be "Things to watch" or a forward-looking take.
10. Closing tweet should be a CTA: "Follow for more earnings breakdowns" or "RT if you found this useful".
11. Include $TICKER cashtag in relevant tweets.
12. Sound like a smart 28-year-old investor, not a boomer analyst. Confident but not arrogant.
13. Do NOT give buy/sell advice. Keep it informational.
14. Hashtags should include the ticker cashtag and 2-3 relevant tags."""

    try:
        run = client.run(
            engine="tim-gpt",
            input={
                "instructions": instructions,
                "answerFormat": TwitterThread,
            },
            options={"await_completion": True},
        )
        return run.result.answer
    except Exception as e:
        print(f"Error generating Twitter thread: {e}")
        return None


def run_full_pipeline(company: str) -> dict:
    """Run the full 3-agent pipeline: Analyze → Blog → Twitter"""

    results: dict = {
        "company": company,
        "earnings_analysis": None,
        "blog_post": None,
        "twitter_thread": None,
        "status": "running",
        "errors": [],
        "timings": {},
    }

    pipeline_start = time.time()

    # Stage 1: Earnings Analysis
    print(f"🔍 Agent 1: Analyzing {company} earnings...")
    t1_start = time.time()
    earnings_result = analyze_earnings(company)

    if earnings_result is None:
        results["status"] = "failed"
        t1_end = time.time()
        results["timings"]["agent1_seconds"] = t1_end - t1_start
        results["timings"]["total_seconds"] = t1_end - pipeline_start
        results["errors"].append("Earnings analysis failed")
        return results

    # Handle wrapper structure {"answer": ..., "reasoning": ...}
    if isinstance(earnings_result, dict) and "answer" in earnings_result:
        earnings_data = earnings_result["answer"]
        results["reasoning"] = earnings_result.get("reasoning")
    else:
        earnings_data = earnings_result

    t1_end = time.time()
    results["earnings_analysis"] = earnings_data
    results["timings"]["agent1_seconds"] = t1_end - t1_start

    # Stage 2: Blog Post
    print("✍️ Agent 2: Writing blog post...")
    t2_start = time.time()
    blog_result = write_blog_post(earnings_data)

    if blog_result is None:
        results["errors"].append("Blog generation failed")
    else:
        results["blog_post"] = blog_result
    t2_end = time.time()
    results["timings"]["agent2_seconds"] = t2_end - t2_start

    # Stage 3: Twitter Thread
    print("🐦 Agent 3: Generating Twitter thread...")
    t3_start = time.time()
    twitter_result = generate_twitter_thread(earnings_data, blog_result or {})

    if twitter_result is None:
        results["errors"].append("Twitter thread generation failed")
    else:
        results["twitter_thread"] = twitter_result
    t3_end = time.time()
    results["timings"]["agent3_seconds"] = t3_end - t3_start

    pipeline_end = time.time()
    results["timings"]["total_seconds"] = pipeline_end - pipeline_start

    results["status"] = "complete" if not results["errors"] else "partial"
    return results


def analyze_earnings_comparison(company1: str, company2: str) -> dict:
    result1 = analyze_earnings(company1)
    result2 = analyze_earnings(company2)
    return {"company1": result1, "company2": result2}


if __name__ == "__main__":
    result = run_full_pipeline("NVIDIA")
    print(json.dumps(result, indent=2))
