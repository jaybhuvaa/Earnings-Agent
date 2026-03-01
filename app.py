import json

import streamlit as st

from agent import run_full_pipeline
from demo_data import get_demo_data


st.set_page_config(page_title="EarningsAI", layout="wide", page_icon="📊")

st.markdown(
    """
    <style>
    .stMetric { background-color: #1e293b; padding: 15px; border-radius: 10px; }
    </style>
    """,
    unsafe_allow_html=True,
)


if "result" not in st.session_state:
    st.session_state.result = None
if "company" not in st.session_state:
    st.session_state.company = ""
if "analyzing" not in st.session_state:
    st.session_state.analyzing = False
if "comparison_results" not in st.session_state:
    st.session_state.comparison_results = None
if "progress_step" not in st.session_state:
    st.session_state.progress_step = 0


def _normalize_result(result):
    if result is None:
        return None
    if isinstance(result, dict):
        return result
    if hasattr(result, "model_dump"):
        return result.model_dump()
    if hasattr(result, "dict"):
        return result.dict()
    return result


def render_earnings_analysis(data: dict):
    data = _normalize_result(data)
    if not data:
        return

    company = data.get("company", "")
    ticker = data.get("ticker", "")
    quarter = data.get("quarter", "")
    earnings_date = data.get("earnings_date", "")
    key_metrics = data.get("key_metrics", {}) or {}
    overall_sentiment = str(data.get("overall_sentiment", "")).lower()
    sentiment_score = data.get("sentiment_score", None)
    executive_summary = data.get("executive_summary", "")
    key_highlights = data.get("key_highlights", []) or []
    bull_case = data.get("bull_case", "")
    bear_case = data.get("bear_case", "")
    top_analyst_questions = data.get("top_analyst_questions", []) or []
    things_to_watch = data.get("things_to_watch", []) or []
    competitive_landscape = data.get("competitive_landscape", "")

    # Company header
    st.header(f"{company} — {ticker}")
    st.caption(f"{quarter} | Reported: {earnings_date}")

    # Sentiment row
    col_sentiment, col_score = st.columns([2, 1])

    sentiment_emoji = "🟡"
    sentiment_label = overall_sentiment.upper() if overall_sentiment else "N/A"
    if overall_sentiment == "bullish":
        sentiment_emoji = "🟢"
    elif overall_sentiment == "bearish":
        sentiment_emoji = "🔴"

    with col_sentiment:
        st.markdown(f"### {sentiment_emoji} {sentiment_label}")
    with col_score:
        if sentiment_score is not None:
            st.metric("Sentiment Score", f"{sentiment_score}/10")

    # Executive summary
    if executive_summary:
        st.info(executive_summary)

    # Key metrics
    st.subheader("📈 Key Metrics")
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Revenue", key_metrics.get("revenue", "N/A"))
    with m2:
        st.metric("Earnings Per Share", key_metrics.get("earnings_per_share", "N/A"))
    with m3:
        st.metric("Guidance", key_metrics.get("guidance", "N/A"))

    m4, m5, m6 = st.columns(3)
    with m4:
        st.metric("YoY Revenue Growth", key_metrics.get("yoy_revenue_growth", "N/A"))
    with m5:
        st.metric("Gross Margin", key_metrics.get("gross_margin", "N/A"))
    with m6:
        st.metric("Notable Metric", key_metrics.get("notable_metric", "N/A"))

    # Key highlights
    if key_highlights:
        st.subheader("🎯 Key Highlights")
        for idx, highlight in enumerate(key_highlights, start=1):
            st.markdown(f"{idx}. {highlight}")

    # Bull vs Bear
    st.subheader("⚖️ Bull vs Bear")
    bull_col, bear_col = st.columns(2)
    with bull_col:
        if bull_case:
            st.success(f"🟢 **Bull Case**\n\n{bull_case}")
    with bear_col:
        if bear_case:
            st.error(f"🔴 **Bear Case**\n\n{bear_case}")

    # Analyst Q&A
    if top_analyst_questions:
        st.subheader("🎤 Top Analyst Questions")
        for q in top_analyst_questions:
            firm = q.get("analyst_firm", "")
            topic = q.get("question_topic", "")
            question_summary = q.get("question_summary", "")
            management_response = q.get("management_response", "")
            signal = str(q.get("signal", "")).lower()

            label = "Neutral"
            if signal == "bullish":
                label = "🟢 Bullish"
            elif signal == "bearish":
                label = "🔴 Bearish"
            else:
                label = "🟡 Neutral"

            with st.expander(f"{firm} — {topic}"):
                st.markdown(f"**Q:** {question_summary}")
                st.markdown(f"**A:** {management_response}")
                st.caption(label)

    # Things to watch
    if things_to_watch:
        st.subheader("👁️ Things to Watch")
        for item in things_to_watch:
            st.warning(item)

    # Competitive landscape
    if competitive_landscape:
        st.subheader("🏆 Competitive Landscape")
        st.markdown(competitive_landscape)



def render_blog_post_tab(blog_post: dict, earnings_data: dict | None = None):
    if not blog_post:
        st.info("No blog post available for this company.")
        return

    title = blog_post.get("title", "")
    subtitle = blog_post.get("subtitle", "")
    read_time = blog_post.get("read_time", "")
    tone = blog_post.get("tone", "")
    tldr = blog_post.get("tldr", "")
    body = blog_post.get("body", "")
    tags = blog_post.get("tags", []) or []

    if title:
        st.header(title)
    if subtitle:
        st.caption(subtitle)

    badge_cols = st.columns(2)
    with badge_cols[0]:
        if read_time:
            st.markdown(f"**⏱️ Read time:** {read_time}")
    with badge_cols[1]:
        if tone:
            st.markdown(f"**🎙️ Tone:** {tone}")

    if tldr:
        st.info(f"**TL;DR** {tldr}")

    if body:
        st.markdown(body)

    if tags:
        st.caption("Tags: " + " ".join(f"`{t}`" for t in tags))

    file_base = (
        (earnings_data or {}).get("ticker")
        or (earnings_data or {}).get("company")
        or "blog_post"
    )

    with st.expander("Copy Markdown"):
        st.code(body or "", language="markdown")

    st.download_button(
        "📥 Download Blog Post (.md)",
        data=body or "",
        file_name=f"{file_base}_blog_post.md",
        mime="text/markdown",
    )


def render_twitter_thread_tab(twitter_thread: dict, earnings_data: dict | None = None):
    if not twitter_thread:
        st.info("No Twitter thread available for this company.")
        return

    hook = twitter_thread.get("hook_tweet", "") or ""
    tweets = twitter_thread.get("thread", []) or []
    closing = twitter_thread.get("closing_tweet", "") or ""
    hashtags = twitter_thread.get("hashtags", []) or []

    def char_count(text: str) -> int:
        return len(text or "")

    # Hook tweet
    if hook:
        count = char_count(hook)
        st.info(f"📌 Hook Tweet ({count}/280 chars)\n\n{hook}")

    # Thread tweets
    for tweet in tweets:
        number = tweet.get("tweet_number")
        content = tweet.get("content", "") or ""
        count = char_count(content)
        with st.container(border=True):
            st.markdown(f"**Tweet {number}** ({count}/280 chars)")
            st.markdown(content)
            if count > 280:
                st.warning("⚠️ This tweet is over 280 characters and will need trimming.")

    # Closing tweet
    if closing:
        count = char_count(closing)
        st.success(f"✅ Closing Tweet ({count}/280 chars)\n\n{closing}")

    # Hashtags
    if hashtags:
        st.caption("Hashtags: " + " ".join(hashtags))

    # Full thread text for copy/download
    parts = []
    if hook:
        parts.append(hook)
    for tweet in tweets:
        content = tweet.get("content", "") or ""
        if content:
            parts.append(content)
    if closing:
        parts.append(closing)
    full_thread_text = "\n\n".join(parts)

    with st.expander("📋 Copy Full Thread"):
        st.code(full_thread_text, language="text")

    # Ready-to-post formatted thread
    def format_thread_for_posting(twitter_data: dict) -> str:
        hook_tweet = twitter_data.get("hook_tweet", "") or ""
        tweets_data = twitter_data.get("thread", []) or []
        closing_tweet = twitter_data.get("closing_tweet", "") or ""
        hashtags_list = twitter_data.get("hashtags", []) or []

        lines: list[str] = []
        lines.append("TWEET 1 (Hook):")
        lines.append(hook_tweet)
        lines.append("")

        for idx, tw in enumerate(tweets_data, start=2):
            content = tw.get("content", "") or ""
            lines.append(f"TWEET {idx}:")
            lines.append(content)
            lines.append("")

        lines.append("FINAL TWEET:")
        lines.append(closing_tweet)
        lines.append("")
        if hashtags_list:
            lines.append("Hashtags: " + " ".join(hashtags_list))

        return "\n".join(lines)

    st.subheader("✅ Ready to Post")
    st.code(format_thread_for_posting(twitter_thread), language="text")

    # Character count summary table
    rows: list[dict] = []

    if hook:
        rows.append(
            {
                "Tweet #": "1 (Hook)",
                "Characters": char_count(hook),
                "Status": "✅ OK" if char_count(hook) <= 280 else "🔴 Over limit!",
            }
        )

    for idx, tw in enumerate(tweets, start=2):
        content = tw.get("content", "") or ""
        count = char_count(content)
        rows.append(
            {
                "Tweet #": str(idx),
                "Characters": count,
                "Status": "✅ OK" if count <= 280 else "🔴 Over limit!",
            }
        )

    if closing:
        idx_final = len(rows) + 1
        count = char_count(closing)
        rows.append(
            {
                "Tweet #": f"{idx_final} (Final)",
                "Characters": count,
                "Status": "✅ OK" if count <= 280 else "🔴 Over limit!",
            }
        )

    if rows:
        st.dataframe(rows, use_container_width=True)

    file_base = (
        (earnings_data or {}).get("ticker")
        or (earnings_data or {}).get("company")
        or "thread"
    )

    st.download_button(
        "📥 Download Thread (.txt)",
        data=full_thread_text,
        file_name=f"{file_base}_thread.txt",
        mime="text/plain",
    )


def render_pipeline_details_tab(pipeline_result: dict):
    if not pipeline_result:
        st.info("No pipeline details available.")
        return

    earnings_ok = bool(pipeline_result.get("earnings_analysis"))
    blog_ok = bool(pipeline_result.get("blog_post"))
    twitter_ok = bool(pipeline_result.get("twitter_thread"))

    line = (
        f"Agent 1 (Analyst) {'✅' if earnings_ok else '❌'} → "
        f"Agent 2 (Writer) {'✅' if blog_ok else '❌'} → "
        f"Agent 3 (Twitter) {'✅' if twitter_ok else '❌'}"
    )
    st.markdown(line)

    errors = pipeline_result.get("errors", []) or []
    if errors:
        st.subheader("Errors")
        for err in errors:
            st.error(f"- {err}")

    # Timing info
    timings = pipeline_result.get("timings") or {}
    if timings:
        a1 = int(round(timings.get("agent1_seconds", 0)))
        a2 = int(round(timings.get("agent2_seconds", 0)))
        a3 = int(round(timings.get("agent3_seconds", 0)))
        total = int(round(timings.get("total_seconds", a1 + a2 + a3)))
        st.markdown(
            f"**Timings:** Agent 1: {a1}s | Agent 2: {a2}s | Agent 3: {a3}s | Total: {total}s"
        )

    # Reasoning steps (from Agent 1)
    with st.expander("🧠 Agent Reasoning Steps"):
        reasoning = pipeline_result.get("reasoning")
        if reasoning:
            st.json(reasoning)
        else:
            st.info("No reasoning steps available")

    # Raw JSON
    with st.expander("🔧 Raw Pipeline JSON"):
        st.json(pipeline_result)

    # Download full pipeline JSON
    base = (
        pipeline_result.get("earnings_analysis", {}).get("ticker")
        or pipeline_result.get("company")
        or "pipeline"
    )
    st.download_button(
        "📥 Download Full Pipeline (JSON)",
        data=json.dumps(pipeline_result, indent=2),
        file_name=f"{base}_pipeline.json",
        mime="application/json",
    )


# Sidebar
st.sidebar.title("Settings")
demo_mode = st.sidebar.toggle("Demo Mode (offline)", value=False)
st.sidebar.info("Demo mode uses cached data. Turn off for live agent analysis.")
st.sidebar.divider()
st.sidebar.subheader("Quick Pick")

# Handle quick picks in sidebar with rerun pattern
sb_col1, sb_col2, sb_col3 = st.sidebar.columns(3)
with sb_col1:
    if st.button("NVIDIA", use_container_width=True):
        st.session_state.company = "NVIDIA"
        st.session_state.analyzing = True
        st.rerun()
with sb_col2:
    if st.button("Apple", use_container_width=True):
        st.session_state.company = "Apple"
        st.session_state.analyzing = True
        st.rerun()
with sb_col3:
    if st.button("Tesla", use_container_width=True):
        st.session_state.company = "Tesla"
        st.session_state.analyzing = True
        st.rerun()

# Trigger analysis based on session state
if st.session_state.analyzing:
    st.session_state.analyzing = False
    company = (st.session_state.company or "").strip()
    if company:
        if demo_mode:
            st.session_state.result = get_demo_data(company)
        else:
            with st.status(f"Running pipeline for {company}...", expanded=True) as status:
                st.write("🔍 Agent 1: Analyzing earnings...")
                st.write("✍️ Agent 2: Writing blog post...")
                st.write("🐦 Agent 3: Generating Twitter thread...")
                progress = st.progress(0.0)
                progress.progress(0.05)
                result = run_full_pipeline(company)
                # Update progress based on which stages succeeded
                if result and result.get("status") != "failed":
                    ea_ok = bool(result.get("earnings_analysis"))
                    blog_ok = bool(result.get("blog_post"))
                    tw_ok = bool(result.get("twitter_thread"))
                    stage_fraction = 1 / 3
                    progress_value = 0.0
                    if ea_ok:
                        progress_value += stage_fraction
                    if blog_ok:
                        progress_value += stage_fraction
                    if tw_ok:
                        progress_value += stage_fraction
                    progress.progress(progress_value)
                    status.update(
                        label=f"✅ Pipeline complete for {company}!",
                        state="complete",
                    )
                    st.session_state.result = result
                else:
                    progress.progress(0.0)
                    status.update(
                        label=f"❌ Pipeline failed for {company}", state="error"
                    )
                    st.session_state.result = None
                    st.error(
                        "❌ Could not run pipeline for this company. "
                        "Try a different company name or enable Demo Mode."
                    )


# Header section
st.title("📊 EarningsAI")
st.caption("30-page earnings calls → 30-second AI summaries. Powered by Subconscious agents.")

# Global pipeline progress summary (after any run)
if st.session_state.result is not None:
    pr = _normalize_result(st.session_state.result)
    if pr:
        ea_ok = bool(pr.get("earnings_analysis"))
        blog_ok = bool(pr.get("blog_post"))
        tw_ok = bool(pr.get("twitter_thread"))
        st.markdown(
            f"**Pipeline:** "
            f"Analyzing {'✅' if ea_ok else '❌'} → "
            f"Writing {'✅' if blog_ok else '❌'} → "
            f"Tweeting {'✅' if tw_ok else '❌'}"
        )

# Tabs for single vs comparison
tab1, tab2 = st.tabs(["Single Company", "Compare Two"])

with tab1:
    # Search section
    search_cols = st.columns([3, 1])
    with search_cols[0]:
        company_input = st.text_input(
            "Company",
            value=st.session_state.company,
            placeholder="Enter company name (e.g. NVIDIA, Apple, Tesla)",
        )
    with search_cols[1]:
        if st.button("🔍 Analyze", type="primary", use_container_width=True):
            st.session_state.company = company_input
            st.session_state.analyzing = True
            st.rerun()

    # Quick pick buttons below
    qp1, qp2, qp3 = st.columns(3)
    with qp1:
        if st.button("Try NVIDIA"):
            st.session_state.company = "NVIDIA"
            st.session_state.analyzing = True
            st.rerun()
    with qp2:
        if st.button("Try Apple"):
            st.session_state.company = "Apple"
            st.session_state.analyzing = True
            st.rerun()
    with qp3:
        if st.button("Try Tesla"):
            st.session_state.company = "Tesla"
            st.session_state.analyzing = True
            st.rerun()

    # Run Again button
    if st.session_state.result is not None:
        if st.button("🔄 Run Again"):
            st.session_state.result = None
            st.session_state.company = ""
            st.session_state.comparison_results = None
            st.session_state.analyzing = False
            st.experimental_rerun()

    # Results display
    if st.session_state.result is not None:
        pipeline_result = _normalize_result(st.session_state.result)
        if pipeline_result:
            earnings_data = pipeline_result.get("earnings_analysis") or {}
            blog_post = pipeline_result.get("blog_post") or {}
            twitter_thread = pipeline_result.get("twitter_thread") or {}

            tab_e1, tab_e2, tab_e3, tab_e4 = st.tabs(
                ["📊 Earnings Analysis", "✍️ Blog Post", "🐦 Twitter Thread", "🔧 Pipeline Details"]
            )

            with tab_e1:
                render_earnings_analysis(earnings_data)

            with tab_e2:
                render_blog_post_tab(blog_post, earnings_data)

            with tab_e3:
                render_twitter_thread_tab(twitter_thread, earnings_data)

            with tab_e4:
                render_pipeline_details_tab(pipeline_result)

with tab2:
    # Comparison mode
    comp_input_cols = st.columns(2)
    with comp_input_cols[0]:
        company1 = st.text_input(
            "Company 1",
            value=st.session_state.get("comp_company1", "NVIDIA"),
            key="comp_company1",
        )
    with comp_input_cols[1]:
        company2 = st.text_input(
            "Company 2",
            value=st.session_state.get("comp_company2", "Apple"),
            key="comp_company2",
        )

    compare_clicked = st.button("Compare")

    if compare_clicked:
        results = {}
        if demo_mode:
            results["company1"] = get_demo_data(company1)
            results["company2"] = get_demo_data(company2)
        else:
            with st.status(
                f"Running pipeline for {company1} and {company2}...", expanded=True
            ) as status:
                status.write(f"🔍 Analyzing {company1} and {company2}...")
                results["company1"] = run_full_pipeline(company1)
                results["company2"] = run_full_pipeline(company2)
                status.update(label="✅ Comparison pipelines complete", state="complete")

        st.session_state.comparison_results = results

    if st.session_state.get("comparison_results"):
        col_left, col_right = st.columns(2)
        with col_left:
            left_pipeline = _normalize_result(
                st.session_state.comparison_results.get("company1")
            )
            if left_pipeline:
                render_earnings_analysis(left_pipeline.get("earnings_analysis") or {})
        with col_right:
            right_pipeline = _normalize_result(
                st.session_state.comparison_results.get("company2")
            )
            if right_pipeline:
                render_earnings_analysis(right_pipeline.get("earnings_analysis") or {})

        # Key metrics comparison table
        rows = []
        for label, pipe in [
            ("Company 1", st.session_state.comparison_results.get("company1")),
            ("Company 2", st.session_state.comparison_results.get("company2")),
        ]:
            p = _normalize_result(pipe) or {}
            ea = p.get("earnings_analysis") or {}
            km = ea.get("key_metrics", {}) or {}
            rows.append(
                {
                    "Slot": label,
                    "Company": ea.get("company", ""),
                    "Ticker": ea.get("ticker", ""),
                    "Revenue": km.get("revenue", ""),
                    "EPS": km.get("earnings_per_share", ""),
                    "YoY Growth": km.get("yoy_revenue_growth", ""),
                    "Sentiment": ea.get("overall_sentiment", ""),
                    "Sentiment Score": ea.get("sentiment_score", ""),
                }
            )
        if rows:
            st.subheader("Key Metrics Comparison")
            st.dataframe(rows, use_container_width=True)

# Footer
st.divider()
st.caption("Built with Subconscious.dev × 3 AI Agents | Agents of Tomorrow Hackathon 2025")

