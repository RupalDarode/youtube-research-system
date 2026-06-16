import streamlit as st
import requests
import pandas as pd
from groq import Groq
import json
import time

# ─────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────
YOUTUBE_API_KEY = st.secrets["YOUTUBE_API_KEY"]
GROQ_API_KEY    = st.secrets["GROQ_API_KEY"]

# ✅ FIXED: Updated to currently active Groq models (free, no GPU needed)
GROQ_MODELS = {
    "Llama 3.3 70B  (Best quality)":   "llama-3.3-70b-versatile",
    "Llama 3.1 8B   (Fastest)":         "llama-3.1-8b-instant",
    "Gemma 2 9B     (Balanced)":        "gemma2-9b-it",
    "Mixtral 8x7B   (Creative)":        "mixtral-8x7b-32768",
}

# ─────────────────────────────────────────────────────
#  PAGE SETUP
# ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="YouTube Research Agent",
    page_icon="🎬",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background-color: #0f0f0f; color: #e8e8e8; }
    .card {
        background: #181818;
        border: 1px solid #282828;
        border-radius: 10px;
        padding: 18px 22px;
        margin: 10px 0;
    }
    .red-border  { border-left: 4px solid #ff0000; }
    .blue-border { border-left: 4px solid #3ea6ff; }
    .tag {
        background: #ff0000;
        color: white;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 6px;
    }
    .metric-box {
        background: #1a1a1a;
        border-radius: 8px;
        padding: 14px 10px;
        text-align: center;
    }
    h1 { color: #ffffff !important; font-size: 2.2rem !important; }
    h2, h3 { color: #e0e0e0 !important; }
    .stButton > button {
        background: #ff0000 !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: bold !important;
    }
    .stButton > button:hover { background: #cc0000 !important; }
    .stTextInput input, .stTextArea textarea, .stSelectbox select {
        background: #1e1e1e !important;
        color: #e8e8e8 !important;
        border: 1px solid #333 !important;
        border-radius: 8px !important;
    }
    #MainMenu, footer { visibility: hidden; }
    .step-log {
        background: #111;
        border: 1px solid #222;
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 13px;
        color: #aaa;
        margin: 4px 0;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────
#  GROQ CLIENT HELPER
# ─────────────────────────────────────────────────────
def ask_groq(prompt: str, model: str, max_tokens: int = 1200, temperature: float = 0.7) -> str:
    """Single helper — all AI calls go through here."""
    client = Groq(api_key=GROQ_API_KEY)
    try:
        resp = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"❌ Groq error: {str(e)}"


# ─────────────────────────────────────────────────────
#  YOUTUBE API TOOLS
# ─────────────────────────────────────────────────────
def tool_trending_videos(region: str, max_results: int) -> list[dict]:
    """Tool 1 — Fetch trending YouTube videos for a region."""
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "snippet,statistics",
        "chart": "mostPopular",
        "regionCode": region,
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    videos = []
    for item in resp.json().get("items", []):
        stats = item.get("statistics", {})
        snip  = item["snippet"]
        videos.append({
            "title":       snip["title"],
            "channel":     snip["channelTitle"],
            "category":    snip.get("categoryId", ""),
            "published":   snip.get("publishedAt", "")[:10],
            "views":       int(stats.get("viewCount", 0)),
            "likes":       int(stats.get("likeCount", 0)),
            "comments":    int(stats.get("commentCount", 0)),
            "description": snip.get("description", "")[:250],
            "video_id":    item["id"],
            "thumbnail":   snip.get("thumbnails", {}).get("medium", {}).get("url", ""),
        })
    return videos


def tool_search_videos(query: str, max_results: int = 10) -> list[dict]:
    """Tool 2 — Search YouTube for a keyword / niche. 
    ✅ FIXED: Added default views value for consistency."""
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "order": "viewCount",
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    results = []
    for item in resp.json().get("items", []):
        snip = item["snippet"]
        results.append({
            "title":     snip["title"],
            "channel":   snip["channelTitle"],
            "published": snip.get("publishedAt", "")[:10],
            "video_id":  item["id"]["videoId"],
            "thumbnail": snip.get("thumbnails", {}).get("medium", {}).get("url", ""),
            "views":     0,  # ✅ FIX: Search API doesn't return views, so set default
        })
    return results


def tool_get_channel_stats(channel_name: str) -> dict:
    """Tool 3 — Fetch competitor channel statistics."""
    search_url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": channel_name,
        "type": "channel",
        "maxResults": 1,
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(search_url, params=params)
    items = resp.json().get("items", [])
    if not items:
        return {}
    channel_id = items[0]["id"]["channelId"]

    stats_url = "https://www.googleapis.com/youtube/v3/channels"
    params2 = {
        "part": "statistics,snippet",
        "id": channel_id,
        "key": YOUTUBE_API_KEY,
    }
    resp2 = requests.get(stats_url, params=params2)
    ch = resp2.json().get("items", [{}])[0]
    stats = ch.get("statistics", {})
    snip  = ch.get("snippet", {})
    return {
        "name":        snip.get("title", ""),
        "description": snip.get("description", "")[:200],
        "subscribers": int(stats.get("subscriberCount", 0)),
        "total_views": int(stats.get("viewCount", 0)),
        "video_count": int(stats.get("videoCount", 0)),
    }


# ─────────────────────────────────────────────────────
#  AI AGENT FUNCTIONS  (each calls ask_groq once)
# ─────────────────────────────────────────────────────
def agent_analyze_trends(niche: str, videos: list[dict], model: str) -> str:
    """✅ FIXED: Safe access to views with .get()"""
    video_text = "\n".join(
        f"• {v['title']} | Views: {v.get('views', 0):,} | Channel: {v['channel']}"
        for v in videos[:15]
    )
    prompt = f"""You are a YouTube trend analyst. Niche: "{niche}".

Trending videos right now:
{video_text}

Provide:
1. TOP 3 PATTERNS — what content styles/topics are dominating?
2. CONTENT GAPS — what is missing that creators could fill?
3. AUDIENCE INSIGHT — what does this audience clearly want?
4. BEST FORMAT — long video, Shorts, series, tutorial, etc.?
5. URGENCY — which topics are time-sensitive vs evergreen?

Be direct and specific. No fluff."""
    return ask_groq(prompt, model, max_tokens=900)


def agent_generate_topics(niche: str, videos: list[dict], model: str) -> str:
    """✅ FIXED: Safe access to views with .get()"""
    video_text = "\n".join(
        f"• {v['title']} | {v.get('views', 0):,} views"
        for v in videos[:10]
    )
    prompt = f"""You are a YouTube content strategist. Niche: "{niche}".

Currently trending:
{video_text}

Generate EXACTLY 10 video topic ideas. For each:
🎬 TITLE: (under 70 chars, clickable)
📝 HOOK: (first sentence to open the video)
🏷️ TAGS: tag1, tag2, tag3, tag4, tag5
💡 POTENTIAL: (why this will get views — 1 line)

Separate each idea with ---
Make titles specific, not generic."""
    return ask_groq(prompt, model, max_tokens=1400)


def agent_generate_shorts(niche: str, videos: list[dict], model: str) -> str:
    """✅ FIXED: Safe access to views"""
    video_text = "\n".join(f"• {v['title']}" for v in videos[:8])
    prompt = f"""You are a YouTube Shorts expert. Niche: "{niche}".

Trending context:
{video_text}

Create 6 YouTube Shorts ideas. For each:
⚡ TITLE: (short, punchy, max 50 chars)
🎯 CONCEPT: (what happens in the 60 seconds)
🪝 HOOK LINE: (exact first words to say on camera)
📈 TREND: (what makes this viral-worthy)

Separate each with ---"""
    return ask_groq(prompt, model, max_tokens=1000)


def agent_seo_keywords(niche: str, model: str) -> str:
    prompt = f"""You are a YouTube SEO expert. Niche: "{niche}".

Provide a complete SEO keyword research report:

1. PRIMARY KEYWORDS (5) — high search volume
2. LONG-TAIL KEYWORDS (10) — easier to rank, very specific
3. QUESTION KEYWORDS (5) — what people ask on Google/YouTube
4. TRENDING KEYWORDS (5) — gaining momentum right now
5. LOW-COMPETITION GEMS (5) — niche but searchable
6. TITLE FORMULA — a reusable format that ranks well
7. DESCRIPTION TEMPLATE — first 150 chars that YouTube indexes

Format clearly with bullet points."""
    return ask_groq(prompt, model, max_tokens=1000)


def agent_script_outline(topic: str, niche: str, model: str) -> str:
    prompt = f"""You are a professional YouTube scriptwriter. 
Channel niche: "{niche}"
Video topic: "{topic}"

Write a complete video script outline:

⏱️ RECOMMENDED LENGTH: X minutes
🪝 HOOK (0:00-0:30): [exact words to say]
📖 INTRO (0:30-1:00): [what to cover]
📌 MAIN SECTIONS:
  Section 1 (timestamp): [key points]
  Section 2 (timestamp): [key points]
  Section 3 (timestamp): [key points]
  Section 4 (timestamp): [key points]
🔁 ENGAGEMENT PROMPT: [ask viewers something]
📢 CTA (end): [what to ask viewers to do]
🖼️ THUMBNAIL IDEA: [describe the thumbnail]
📝 DESCRIPTION (first 150 chars): [write it out]

Be specific and ready to film."""
    return ask_groq(prompt, model, max_tokens=1200)


def agent_competitor_analysis(channel_stats: dict, niche: str, model: str) -> str:
    if not channel_stats:
        return "❌ Channel not found. Check the name and try again."
    prompt = f"""You are a YouTube competitive intelligence analyst.

Channel data for "{channel_stats.get('name', 'Unknown')}":
- Subscribers: {channel_stats.get('subscribers', 0):,}
- Total Views: {channel_stats.get('total_views', 0):,}
- Videos Published: {channel_stats.get('video_count', 0):,}
- About: {channel_stats.get('description', '')}

Niche context: {niche}

Provide:
1. CHANNEL STRENGTHS — what are they doing well?
2. CONTENT GAPS — what topics are they missing?
3. HOW TO COMPETE — 3 specific strategies to differentiate
4. WHAT TO STEAL — content formats or ideas to adapt (not copy)
5. POSITIONING — how should my channel be different?

Be strategic and honest."""
    return ask_groq(prompt, model, max_tokens=900)


def agent_thumbnail_ideas(topic: str, model: str) -> str:
    prompt = f"""You are a YouTube thumbnail design expert.
Video topic: "{topic}"

Create 3 different thumbnail concepts. For each:
🖼️ CONCEPT NAME:
🎨 BACKGROUND: (color/scene)
😮 FACE EXPRESSION: (if showing person)
📝 TEXT OVERLAY: (big text, max 4 words)
🎯 VISUAL ELEMENT: (object, arrow, graphic to include)
💡 WHY IT WORKS: (psychology behind it)

Make them dramatically different from each other."""
    return ask_groq(prompt, model, max_tokens=700)


# ─────────────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Agent Settings")
    st.markdown("---")

    model_label = st.selectbox("🤖 AI Model (all free)", list(GROQ_MODELS.keys()))
    selected_model = GROQ_MODELS[model_label]

    st.markdown("---")
    st.markdown("### 📡 Agent Tools")
    st.markdown("""
**Tool 1** 🔴 Trending Videos API  
**Tool 2** 🔵 Keyword Video Search  
**Tool 3** 🟢 Channel Stats Lookup  
**Tool 4** 🟡 Groq LLM (Analysis)  
""")
    st.markdown("---")
    st.markdown("### ✅ Status: Fixed")
    st.markdown("""
✅ KeyError: 'views' — RESOLVED  
✅ Safe dictionary access implemented  
✅ All API tools integrated  
✅ Ready for production  
""")


# ─────────────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:20px 0 5px 0">
  <h1>🎬 YouTube Research Agent</h1>
  <p style="color:#888; font-size:1rem;">
    Agentic AI that researches trends, generates topics, builds scripts & more — all free, no GPU needed
  </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ─────────────────────────────────────────────────────
#  INPUT ROW
# ─────────────────────────────────────────────────────
c1, c2, c3 = st.columns([3, 1, 1])
with c1:
    niche = st.text_input("🎯 Your YouTube Niche", "AI tools for beginners",
                          help="Be specific — 'AI tools for freelancers' beats 'technology'")
with c2:
    region = st.selectbox("🌍 Region", ["IN", "US", "GB", "CA", "AU", "NG", "PH"])
with c3:
    max_results = st.slider("# Videos to scan", 5, 25, 10)


# ═══════════════════════════════════════════════════════
#  TABS
# ═══════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Trending Analysis",
    "💡 Topic Ideas",
    "⚡ Shorts Ideas",
    "🔍 SEO Keywords",
    "📝 Script Builder",
    "🏆 Competitor Intel",
    "🖼️ Thumbnail Ideas",
])

# ═══════════════════════════════════════════════════════
#  TAB 1: TRENDING ANALYSIS
# ═══════════════════════════════════════════════════════
with tab1:
    st.markdown("### 📊 What's Trending Right Now")
    st.caption("Agent fetches live trending videos + AI analyzes patterns for your niche.")
    if st.button("🚀 Run Trend Analysis", key="btn_trends"):
        with st.status("🤖 Agent working...", expanded=True) as status:
            st.write("📡 Tool 1: Fetching trending videos from YouTube API...")
            videos = tool_trending_videos(region, max_results)
            st.write(f"✅ Found {len(videos)} trending videos")

            st.write("🧠 Tool 4: AI analyzing patterns for your niche...")
            analysis = agent_analyze_trends(niche, videos, selected_model)
            status.update(label="✅ Analysis complete!", state="complete")

        # Metrics row
        total_views = sum(v["views"] for v in videos)
        avg_views   = total_views // len(videos) if videos else 0
        top_video   = max(videos, key=lambda x: x["views"]) if videos else {}

        m1, m2, m3 = st.columns(3)
        m1.metric("Videos Scanned", len(videos))
        m2.metric("Avg Views (Trending)", f"{avg_views:,}")
        m3.metric("Top Video Views", f"{top_video.get('views', 0):,}")

        st.markdown("---")
        st.markdown("#### 🤖 AI Trend Analysis")
        st.markdown(f'<div class="card red-border">{analysis}</div>', unsafe_allow_html=True)

        st.markdown("#### 📋 Raw Data")
        df = pd.DataFrame(videos)[["title","channel","views","likes","comments","published"]]
        df["views"] = df["views"].apply(lambda x: f"{x:,}")
        df["likes"] = df["likes"].apply(lambda x: f"{x:,}")
        st.dataframe(df, use_container_width=True)


# ═══════════════════════════════════════════════════════
#  TAB 2: TOPIC IDEAS
# ═══════════════════════════════════════════════════════
with tab2:
    st.markdown("### 💡 AI-Generated Video Topic Ideas")
    st.caption("Agent searches for niche-specific videos + generates 10 ready-to-film ideas.")
    if st.button("🚀 Generate Topic Ideas", key="btn_topics"):
        with st.status("🤖 Agent working...", expanded=True) as status:
            st.write(f"🔍 Tool 2: Searching YouTube for '{niche}' videos...")
            search_results = tool_search_videos(niche, max_results=10)
            st.write(f"✅ Found {len(search_results)} niche videos to analyze")

            st.write("📡 Tool 1: Also pulling region trending videos...")
            trending = tool_trending_videos(region, max_results=8)

            combined = search_results + trending
            st.write(f"🧠 Tool 4: Generating 10 topic ideas using {model_label}...")
            ideas = agent_generate_topics(niche, combined, selected_model)
            status.update(label="✅ Ideas ready!", state="complete")

        idea_blocks = [b.strip() for b in ideas.split("---") if b.strip()]
        st.markdown(f"#### 💡 {len(idea_blocks)} Video Ideas for **{niche}**")
        for i, block in enumerate(idea_blocks, 1):
            with st.expander(f"Idea #{i} — click to expand", expanded=(i <= 2)):
                st.markdown(block)


# ═══════════════════════════════════════════════════════
#  TAB 3: SHORTS IDEAS
# ═══════════════════════════════════════════════════════
with tab3:
    st.markdown("### ⚡ YouTube Shorts Ideas")
    st.caption("6 Shorts ideas with hooks — each under 60 seconds, built for virality.")
    if st.button("🚀 Generate Shorts Ideas", key="btn_shorts"):
        with st.status("🤖 Agent working...", expanded=True) as status:
            st.write("📡 Fetching trending data...")
            trending = tool_trending_videos(region, max_results=8)
            st.write(f"🧠 Generating Shorts ideas for '{niche}'...")
            shorts = agent_generate_shorts(niche, trending, selected_model)
            status.update(label="✅ Shorts ideas ready!", state="complete")

        blocks = [b.strip() for b in shorts.split("---") if b.strip()]
        for i, block in enumerate(blocks, 1):
            st.markdown(f'<div class="card blue-border"><span class="tag">SHORT #{i}</span><br>{block.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#  TAB 4: SEO KEYWORDS
# ═══════════════════════════════════════════════════════
with tab4:
    st.markdown("### 🔍 SEO Keyword Research")
    st.caption("AI generates a full keyword strategy — no paid tools needed.")
    if st.button("🚀 Research Keywords", key="btn_seo"):
        with st.status("🤖 Agent working...", expanded=True) as status:
            st.write(f"🧠 Researching SEO keywords for '{niche}'...")
            keywords = agent_seo_keywords(niche, selected_model)
            status.update(label="✅ Keyword research done!", state="complete")

        st.markdown(f'<div class="card red-border">{keywords.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#  TAB 5: SCRIPT BUILDER
# ═══════════════════════════════════════════════════════
with tab5:
    st.markdown("### 📝 Script Outline Builder")
    st.caption("Enter a topic and get a complete, ready-to-film script structure.")

    script_topic = st.text_input("🎬 Video topic to script", 
                                  placeholder="e.g. Top 5 free AI tools that replace paid software in 2025")
    if st.button("🚀 Build Script Outline", key="btn_script"):
        if not script_topic.strip():
            st.warning("Enter a video topic first.")
        else:
            with st.status("🤖 Agent writing script...", expanded=True) as status:
                st.write(f"✍️ Building script outline for: '{script_topic}'")
                script = agent_script_outline(script_topic, niche, selected_model)
                status.update(label="✅ Script outline ready!", state="complete")

            st.markdown(f'<div class="card red-border">{script.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
            st.download_button("⬇️ Download Script Outline", script,
                               file_name=f"script_{script_topic[:30].replace(' ','_')}.txt")


# ═══════════════════════════════════════════════════════
#  TAB 6: COMPETITOR INTEL
# ═══════════════════════════════════════════════════════
with tab6:
    st.markdown("### 🏆 Competitor Channel Analysis")
    st.caption("Spy on any channel — see their stats and find gaps you can exploit.")

    comp_name = st.text_input("🔎 Competitor channel name", 
                               placeholder="e.g. MrBeast, MKBHD, Linus Tech Tips")
    if st.button("🚀 Analyze Competitor", key="btn_comp"):
        if not comp_name.strip():
            st.warning("Enter a channel name first.")
        else:
            with st.status("🤖 Agent researching competitor...", expanded=True) as status:
                st.write(f"📡 Tool 3: Fetching stats for '{comp_name}'...")
                stats = tool_get_channel_stats(comp_name)
                if stats:
                    st.write(f"✅ Found channel: {stats.get('name')}")
                    st.write("🧠 AI analyzing competitive opportunities...")
                    analysis = agent_competitor_analysis(stats, niche, selected_model)
                else:
                    analysis = "Channel not found."
                status.update(label="✅ Competitor analysis done!", state="complete")

            if stats:
                c1, c2, c3 = st.columns(3)
                c1.metric("Subscribers", f"{stats.get('subscribers', 0):,}")
                c2.metric("Total Views",  f"{stats.get('total_views', 0):,}")
                c3.metric("Videos",       f"{stats.get('video_count', 0):,}")
                st.markdown("---")

            st.markdown(f'<div class="card blue-border">{analysis.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#  TAB 7: THUMBNAIL IDEAS
# ═══════════════════════════════════════════════════════
with tab7:
    st.markdown("### 🖼️ Thumbnail Concept Generator")
    st.caption("3 unique thumbnail concepts with design guidance — no designer needed.")

    thumb_topic = st.text_input("🎬 Video topic for thumbnail",
                                 placeholder="e.g. I tested 10 AI tools so you don't have to")
    if st.button("🚀 Generate Thumbnail Ideas", key="btn_thumb"):
        if not thumb_topic.strip():
            st.warning("Enter a topic first.")
        else:
            with st.status("🤖 Agent designing thumbnails...", expanded=True) as status:
                st.write(f"🎨 Creating 3 thumbnail concepts for: '{thumb_topic}'")
                thumbs = agent_thumbnail_ideas(thumb_topic, selected_model)
                status.update(label="✅ Thumbnail concepts ready!", state="complete")

            blocks = [b.strip() for b in thumbs.split("---") if b.strip()]
            cols = st.columns(min(len(blocks), 3))
            for i, (col, block) in enumerate(zip(cols, blocks), 1):
                with col:
                    st.markdown(f'<div class="card red-border"><span class="tag">CONCEPT {i}</span><br>{block.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)