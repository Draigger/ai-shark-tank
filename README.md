# Pitch to the AI Sharks 🦈

Pitch your startup to a panel of AI investors. Each shark judges the pitch through its own
lens, they argue with each other, and then each one decides whether to put money in, with a
real offer if they're in. A host wraps up with where they agreed, where they clashed, and one
thing to fix next.

**Try it live: https://ai-shark-tank-investor.streamlit.app/**

Built with **Streamlit**, **LangGraph** and **Groq** (runs on Groq's free tier).

![The app with a pitch ready and five sharks on the bench](docs/screenshots/home.png)

## Features

### A panel of AI investors
Five sharks sit on the bench, each a separate AI agent with its own way of judging a pitch:
the numbers, the vision, the risks, the customer and the operations. Pick who faces your pitch
from the sidebar, up to six at a time.

### Verdicts with real offers
Every shark decides **In** or **Out**. A shark that's in names an offer (amount and equity,
sometimes shared with another shark). The bench turns into a scoreboard: green nameplates for
the sharks that are in, each with its offer, and a count at the top ("4 of 6 sharks are in").

![A real run of the TiffinAI sample pitch: the scoreboard, the host's wrap-up and the start of each shark's reasoning](docs/screenshots/verdict.png)

### A debate round
After the first take, every shark sees the others' calls and can change its mind or its
offer before the final verdict, so the sharks react to each other's arguments.

### The host's wrap-up
A host sums up where the sharks agreed, where they clashed, and the one thing the founder
should fix next.

### What each shark said
Each shark's reasoning, stance and offer, side by side.

![Each shark's reasoning with its stance, offer and a Listen button](docs/screenshots/each-shark.png)

### Your own sharks
Add up to three custom investors from the sidebar: a name, a title, what they judge a pitch on,
and an optional speaking style. They join the bench marked "Your shark" and can be removed at
any time. Inputs are length-capped, and custom shark prompts are built so a shark's
description can't take over the panel.

![A custom climate investor added to the panel from the sidebar](docs/screenshots/custom-shark.png)

### Guardrails
Gibberish, text that's too short or repeats itself, things that aren't a business pitch, and
attempts to give the AI instructions are turned away before any shark sees them. You get the
reason and a list of what a pitch should include. Cheap rule checks run first, so obvious junk
costs no API calls.

![A chai recipe turned away: "The text is a recipe, not a startup pitch"](docs/screenshots/guardrail.png)

### Read aloud
🔊 buttons read the pitch, any shark's verdict, the host, or the whole result, using the
browser's built-in speech: free, no extra API calls, with an Indian English voice when there
is one. Amounts are read the way you'd say them ("Rs 50L" becomes "50 lakh rupees").

### Sample pitches
Four ready-made pitches with different likely outcomes, a food-tech subscription, AI dispatch for
trucking fleets, rooftop solar and a social app, to try the panel in one click. Or choose
"Write my own pitch" and start from a blank box.

### Works on a phone
The layout stacks to one column on small screens.

<img src="docs/screenshots/mobile.png" alt="The results on a phone" width="300">

## Tech stack

| Layer | What's used |
|------|------|
| Language | Python 3.12 |
| Web app | [Streamlit](https://streamlit.io) 1.63: session state, a custom theme (`.streamlit/config.toml`), custom HTML and CSS for the bench and scoreboard, and a Streamlit custom component (v2) for the read-aloud buttons |
| Agent orchestration | [LangGraph](https://langchain-ai.github.io/langgraph/) 1.2: a `StateGraph` of guard → panel → debate → host, with a conditional edge that stops after the guard |
| LLM framework | [LangChain](https://python.langchain.com) core 1.6 with `langchain-groq` |
| Model | `openai/gpt-oss-120b` on [Groq](https://groq.com) (free tier), changeable with `GROQ_MODEL` |
| Structured output | [Pydantic](https://docs.pydantic.dev) 2 models (`Verdict`, `PitchCheck`) through Groq's strict JSON schema mode |
| Text to speech | The browser's Web Speech API (`speechSynthesis`) |
| Font | Archivo (Google Fonts) |
| Config | `python-dotenv` locally, Streamlit secrets in the cloud |
| Hosting | Streamlit Community Cloud, deployed from GitHub |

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
| `docs/screenshots/` | The screenshots in this README |
| `run.py` | Command-line runner |
| `test_offline.py` | Tests that need no API key |
| `sample_pitch.txt`, `sample_pitches/` | Four sample pitches with different likely outcomes |
