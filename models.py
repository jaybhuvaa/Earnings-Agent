from pydantic import BaseModel


class KeyMetrics(BaseModel):
    revenue: str  # e.g. "$39.3B"
    earnings_per_share: str  # e.g. "$0.89"
    guidance: str  # e.g. "$43B ± 2% for next quarter"
    yoy_revenue_growth: str  # e.g. "+78%"
    gross_margin: str  # e.g. "73.5%"
    notable_metric: str  # one additional standout metric specific to this company


class AnalystQuestion(BaseModel):
    analyst_firm: str  # e.g. "Morgan Stanley"
    question_topic: str  # brief topic label, e.g. "China exposure"
    question_summary: str  # what the analyst asked
    management_response: str  # how management answered
    signal: str  # "bullish", "bearish", or "neutral" — what this exchange signals


class EarningsAnalysis(BaseModel):
    company: str
    ticker: str
    quarter: str  # e.g. "Q4 FY2025"
    earnings_date: str  # e.g. "February 26, 2025"
    key_metrics: KeyMetrics
    overall_sentiment: str  # "bullish", "bearish", or "neutral"
    sentiment_score: int  # 1-10 scale
    executive_summary: str  # 2-3 sentence TL;DR of the entire call
    key_highlights: list[str]  # top 4-5 takeaways
    bull_case: str  # why an investor should be optimistic, specific to this quarter
    bear_case: str  # why an investor should be cautious, specific to this quarter
    top_analyst_questions: list[AnalystQuestion]  # 3 most important Q&A exchanges
    things_to_watch: list[str]  # 3 upcoming catalysts or risks to monitor
    competitive_landscape: str  # 1-2 sentences on how this positions them vs competitors


class BlogPost(BaseModel):
    title: str  # catchy, clickbait-y but not cringe, e.g. "NVIDIA Just Dropped a Nuke on Wall Street"
    subtitle: str  # one-line hook, e.g. "Here's what $39B in revenue really means for your portfolio"
    body: str  # full blog post, 400-600 words, markdown formatted with ## headers
    tldr: str  # 2-3 sentence summary for people who won't read the whole thing
    tags: list[str]  # e.g. ["NVIDIA", "AI", "earnings", "stocks"]
    read_time: str  # e.g. "3 min read"
    tone: str  # should always be "casual" for our use case


class Tweet(BaseModel):
    tweet_number: int  # 1, 2, 3, etc.
    content: str  # the actual tweet text, max 280 characters
    has_emoji: bool  # whether this tweet uses emojis


class TwitterThread(BaseModel):
    hook_tweet: str  # the first tweet that grabs attention, must be under 280 chars
    thread: list[Tweet]  # the rest of the thread, 4-7 tweets
    closing_tweet: str  # final tweet with CTA, e.g. "Follow for more earnings breakdowns 📊"
    total_tweets: int  # total count including hook and closing
    hashtags: list[str]  # e.g. ["#NVDA", "#earnings", "#stocks", "#AI"]


class PipelineResult(BaseModel):
    """Full output from all 3 agents"""
    company: str
    earnings_analysis: dict  # from Agent 1
    blog_post: dict  # from Agent 2
    twitter_thread: dict  # from Agent 3
