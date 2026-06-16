# 🎬 YouTube Research Agent - Complete Setup Guide

An **agentic AI** that researches trending topics for YouTube creators. 100% FREE - no GPU needed, no credit card required.

---

## 🎯 What This Does

- ✅ Researches trending video topics in ANY niche
- ✅ Provides keyword recommendations
- ✅ Suggests upload timing & hashtags
- ✅ Analyzes competition levels
- ✅ Recommends content series ideas
- ✅ Learns from your feedback (refinement mode)

---

## 📋 Prerequisites

**Minimum Requirements:**
- Python 3.8+ (any laptop, no GPU needed)
- Internet connection
- 5 minutes for setup

**Check your Python version:**
```bash
python --version
```

---

## 🚀 Quick Start (3 Steps)

### Step 1: Get FREE Gemini API Key (1 minute)

1. Go to: **https://aistudio.google.com**
2. Click **"Get API Key"** (blue button, top-right)
3. Click **"Create API key in new project"**
4. ✅ Copy your API key (no credit card needed!)

**Keep this key safe!** Don't share it.

---

### Step 2: Install Dependencies (1 minute)

```bash
# Navigate to project folder
cd youtube_agent

# Install required packages
pip install -r requirements.txt
```

---

### Step 3: Set API Key & Run (2 minutes)

#### **Option A: Local CLI (Simplest)**

**On Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY='your-api-key-here'
python youtube_agent.py
```

**On Mac/Linux (Terminal):**
```bash
export GEMINI_API_KEY='your-api-key-here'
python youtube_agent.py
```

#### **Option B: Web UI (Prettier Interface)**

**On Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY='your-api-key-here'
python app.py
```

**On Mac/Linux (Terminal):**
```bash
export GEMINI_API_KEY='your-api-key-here'
python app.py
```

Then open: **http://localhost:5000** in your browser

---

## 📖 How to Use

### CLI Version (youtube_agent.py)

```
1. Enter your YouTube niche (e.g., "Tech", "Gaming", "Education")
2. Type what you want researched:
   "What are trending AI video topics right now?"
   "Find underexploited gaming niches"
   "Best educational content ideas for beginners"
3. Agent provides detailed recommendations
4. Refine results with feedback
5. Save report to JSON file
```

### Web UI Version (app.py)

1. Enter your niche in the left panel
2. Type your research query
3. Click "🚀 Research"
4. See results instantly
5. Refine with feedback
6. Export as JSON

---

## 🤖 Understanding the Agentic Loop

```
┌─────────────────────────────────────────┐
│  Your Research Query                    │
│  "Find trending AI topics"              │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Agent Thinks (Claude AI)               │
│  - What's trending in AI?               │
│  - What keywords are popular?           │
│  - What would get views?                │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Agent Analyzes & Ranks Topics          │
│  - Competition level                    │
│  - Keyword potential                    │
│  - Upload timing                        │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  5-7 Specific Topic Recommendations     │
│  With keywords, hashtags, timing        │
└─────────────────────────────────────────┘
```

---

## 🎓 Example Queries

### Tech Niche
```
"Find trending AI and Machine Learning video topics"
"What's the most demanded tech skill right now?"
"Best coding tutorial ideas for beginners"
```

### Gaming Niche
```
"What gaming genres are trending in 2024?"
"Find underexploited gaming communities"
"Best indie game topics to cover"
```

### Education Niche
```
"What online learning topics are getting interest?"
"Find skill courses with low competition"
"Best educational content formats"
```

### Lifestyle Niche
```
"What lifestyle content is trending on TikTok?"
"Find morning routine ideas with high engagement"
"Best self-improvement topics to cover"
```

---

## 📊 Understanding the Output

The agent returns:

```json
{
  "top_topics": [
    {
      "topic": "AI Tools No One Talks About",
      "why_trending": "Emerging tools getting buzz on Twitter",
      "potential": "high",
      "keywords": ["AI tools 2024", "productivity", "automation"]
    }
  ],
  "best_upload_time": "Tuesday/Wednesday 2-4 PM EST",
  "hashtags": ["#AI", "#ProductivityTools", "#Tech2024"],
  "series_idea": "Weekly 'AI Tool Review' series",
  "competition": "medium"
}
```

---

## 🔧 Troubleshooting

### "API key not configured"
**Solution:** Make sure you set the environment variable BEFORE running the script

```bash
# Windows (PowerShell)
$env:GEMINI_API_KEY='your-key'
python youtube_agent.py

# Mac/Linux
export GEMINI_API_KEY='your-key'
python youtube_agent.py
```

### "Flask not found" error
**Solution:** Install Flask first
```bash
pip install flask
```

### "Port 5000 already in use"
**Solution:** Change the port in `app.py` line:
```python
app.run(debug=True, port=5001)  # Change 5000 to 5001
```

### "Connection timeout"
**Solution:** Check your internet connection. Gemini API needs internet.

---

## 💡 Advanced Tips

### 1. Save Reports Regularly
```
In CLI: Type 'save' to create JSON report
In Web: Click '💾 Export Results' button
```

### 2. Refine for Better Results
Give the agent feedback:
- "Focus on low-competition topics"
- "Prioritize short-form video ideas"
- "Include trending hashtags"

### 3. Try Different Prompts
Instead of:
```
"Find trending topics"
```

Try:
```
"Find 5 untapped niches in [your field] that have high search volume but low competition"
```

### 4. Create Multiple Agents
Run with different niches:
```python
agent1 = YouTubeResearchAgent(niche="tech")
agent2 = YouTubeResearchAgent(niche="gaming")
```

---

## 🎯 Next Steps - Extending Your Agent

### Add YouTube Data API Integration
```python
# In future versions, integrate:
from youtube_research import YouTubeAPI

# Get real trending data from YouTube
api = YouTubeAPI(api_key="YOUR_KEY")
trends = api.get_trending(category="28", region="US")
```

### Add Google Trends Integration
```python
from pytrends.request import TrendReq

pytrends = TrendReq(hl='en-US', tz=360)
data = pytrends.trending_searches(pn='united_states')
```

### Create Automation
```python
# Run research daily and email results
import schedule
import smtplib

schedule.every().day.at("09:00").do(agent.research, 
    query="Find today's trending topics")
```

---

## 🚀 Free Resources to Learn Agentic AI

1. **Anthropic Docs** (what you're building with):
   - https://docs.anthropic.com

2. **Google Gemini Docs**:
   - https://ai.google.dev

3. **LangChain Tutorials** (advanced agentic patterns):
   - https://python.langchain.com

4. **YouTube Tutorials**:
   - Search: "LLM Agents Python"
   - Search: "Tool Use with Claude"

---

## 📝 Project Structure

```
youtube_agent/
├── youtube_agent.py      # CLI version (main agent)
├── app.py               # Web UI Flask app
├── templates/
│   └── index.html       # Web interface
├── requirements.txt     # Dependencies
└── README.md           # This file

# After running, you'll see:
├── youtube_research_*.json  # Saved reports
```

---

## ❓ FAQ

**Q: Is this really free?**
A: Yes! Google Gemini API has a free tier: 60 requests/minute. More than enough for research.

**Q: Do I need a credit card?**
A: No credit card needed for the free tier.

**Q: Will this work offline?**
A: No, it needs internet for the AI API.

**Q: Can I use this commercially?**
A: Yes, for your YouTube channel - absolutely!

**Q: What if I hit the rate limit?**
A: Wait 1 minute. It resets automatically.

**Q: Can I deploy this online?**
A: Yes! Use services like Replit, Render, or Railway (free tier).

---

## 🎬 Good Luck!

You now have an agentic AI that works for you 24/7. Keep refining the queries to get better results.

**Pro tip:** Save your best research reports and patterns. Over time, you'll learn what questions get the best recommendations.

---

## 🤝 Need Help?

1. Check troubleshooting section above
2. Make sure API key is set correctly
3. Try restarting Python
4. Clear browser cache (for web version)

---

**Happy Creating! 🚀**

Your AI is ready to help you build the best YouTube channel.
