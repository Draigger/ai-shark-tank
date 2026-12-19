# Pitch to the AI Sharks 🦈

Pitch your startup to a panel of AI investors. Each shark judges the pitch through its own
lens, they argue with each other, and then each one decides whether to put money in, with a
real offer if they're in. A host wraps up with where they agreed, where they clashed, and one
thing to fix next.

Built with **Streamlit**, **LangGraph** and **Groq** (runs on Groq's free tier).

## Features

- **A panel of five investors**, each a separate AI agent with its own way of judging a pitch
- **A debate round**: every shark sees the others' calls and can change its mind or its offer
- **Your own sharks**: add up to three custom investors from the sidebar (name, title, what
  they judge on, speaking style) and choose who sits on the panel, up to six at a time
- **Guardrails**: gibberish, very short or repeated text, non-pitches and attempts to give the
  AI instructions are turned away before the panel runs
- **Read aloud**: 🔊 buttons read the pitch, any verdict, the host, or everything, using the
  browser's built-in speech (free, no extra API calls), with Indian amounts read naturally
  ("Rs 50L" is read as "50 lakh rupees")
- **Sample pitches** to try it in one click
- **A scoreboard**: the bench of nameplates lights up green for each shark that's in, with its
  offer

## The panel

| Shark | What they judge |
|------|------|
| **Nikhil**, the Numbers Shark | Margins, CAC vs LTV, burn and valuation |
| **Veena**, the Visionary | Market size, mission and founder ambition |
| **Sameer**, the Skeptic | Competition, moat and what could kill it |
| **Priya**, the Customer Champion | Customer pain, retention and distribution |
| **Arjun**, the Operator | Team, operations and use of funds |
| **Your own** | Whatever you tell them to look at |
| **The host** | Sums up the verdicts and gives the founder one takeaway |

## How it works

Each run is a LangGraph graph with four stages:

```
guard  →  panel  →  debate  →  host
```

1. **Guard** checks the input is a real pitch: free rule checks first (length, keyboard mash,
   repeated words), then one LLM check. If it fails, the run stops here with the reason and
   what to add.
2. **Panel**: every shark judges the pitch on its own.
3. **Debate**: every shark sees the other sharks' takes and gives its final verdict.
4. **Host** writes the wrap-up.

Each shark returns a typed `Verdict` (stance, offer, reasoning) through Groq's native
structured output (`method="json_schema", strict=True`). Strict mode is constrained decoding,
so a verdict can't come back malformed, which matters when a single run makes a dozen calls.

## Run it locally

Needs Python 3.12 and a free Groq API key from https://console.groq.com/keys.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then paste your Groq key into .env
```

```bash
streamlit run app.py             # the web app
python run.py                    # judge the sample pitch in the terminal
python run.py mypitch.txt        # judge your own pitch file
python test_offline.py           # tests that need no API key
```

## Deploy on Streamlit Community Cloud

1. Fork or push this repo to GitHub.
2. On https://share.streamlit.io, create an app from the repo with `app.py` as the main file
   and Python 3.12.
3. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_your_key_here"
   ```

The free Groq tier is rate-limited per minute. A full panel of five makes 12 calls, so a run
can take a little while; the app waits out the limit instead of failing.

## Files

| File | What it does |
|------|------|
| `app.py` | The Streamlit app |
| `ui.py` | The app's custom design pieces: title, the bench and scoreboard, verdict blocks |
| `.streamlit/config.toml` | Theme: colours, typeface, sidebar |
| `panel.py` | The LangGraph graph and `run_panel` |
| `sharks.py` | The investor personas, the host and custom sharks |
| `guardrails.py` | Decides whether the input is a real pitch |
| `schema.py` | The `Verdict` and `PitchCheck` structured-output schemas |
| `tts.py` | The read-aloud buttons |
| `run.py` | Command-line runner |
| `test_offline.py` | Tests that need no API key |
| `sample_pitch.txt`, `sample_pitches/` | Four sample pitches with different likely outcomes |
