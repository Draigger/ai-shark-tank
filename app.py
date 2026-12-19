"""Streamlit UI for Pitch to the AI Sharks.

Run:  streamlit run app.py
Needs GROQ_API_KEY in the environment / .env (free Groq key).
"""
import glob
import os

import streamlit as st

from panel import run_panel
from sharks import FOCUS_MAX, NAME_MAX, SHARKS, STYLE_MAX, TITLE_MAX, make_custom_shark
from tts import speak_button

HERE = os.path.dirname(os.path.abspath(__file__))
WRITE_OWN = "✍️ Write my own pitch"


def load_samples() -> dict:
    """{label: pitch text}. The label is each file's first line, e.g. 'FleetShift — AI dispatch…'."""
    paths = [os.path.join(HERE, "sample_pitch.txt")] + sorted(
        glob.glob(os.path.join(HERE, "sample_pitches", "*.txt")))
    samples = {}
    for path in paths:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        samples[text.strip().splitlines()[0].strip()] = text
    return samples


SAMPLES = load_samples()
SAMPLE = next(iter(SAMPLES.values()))      # TiffinAI, the default

MAX_CUSTOM = 3      # custom sharks a user can create
MAX_PANEL = 6       # sharks per run: each one adds 2 Groq calls on the free tier

st.set_page_config(page_title="Pitch to the AI Sharks", page_icon="🦈", layout="centered")

# --- session state -----------------------------------------------------------
ss = st.session_state
ss.setdefault("custom_sharks", [])
ss.setdefault("panel", [s.name for s in SHARKS])
ss.setdefault("pitch", SAMPLE)


def load_sample():
    ss.pitch = "" if ss.sample == WRITE_OWN else SAMPLES[ss.sample]
    ss.pop("outcome", None)          # results belonged to the previous pitch


def all_sharks():
    return SHARKS + ss.custom_sharks


def add_custom_shark():
    ss.form_error = None
    try:
        shark = make_custom_shark(ss.cs_name, ss.cs_title, ss.cs_focus, ss.cs_style)
    except ValueError as e:
        ss.form_error = str(e)
        return
    if len(ss.custom_sharks) >= MAX_CUSTOM:
        ss.form_error = f"You can create up to {MAX_CUSTOM} custom sharks. Remove one first."
        return
    if shark.name.lower() in {s.name.lower() for s in all_sharks()}:
        ss.form_error = f"There's already a shark called {shark.name}. Pick another name."
        return
    ss.custom_sharks.append(shark)
    if len(ss.panel) < MAX_PANEL:
        ss.panel = ss.panel + [shark.name]
    for key in ("cs_name", "cs_title", "cs_focus", "cs_style"):
        ss[key] = ""


def remove_custom_shark(name):
    ss.custom_sharks = [s for s in ss.custom_sharks if s.name != name]
    ss.panel = [n for n in ss.panel if n != name]


# --- sidebar: choose the panel, add custom sharks -----------------------------
with st.sidebar:
    st.subheader("The panel")
    by_name = {s.name: s for s in all_sharks()}
    st.multiselect(
        "Sharks facing your pitch", options=list(by_name), key="panel",
        format_func=lambda n: f"{n} — {by_name[n].title}" + (" ✨" if by_name[n].custom else ""),
        max_selections=MAX_PANEL,
        help=f"Pick 1–{MAX_PANEL}. More sharks means a longer wait on the free Groq tier.",
    )

    with st.expander("➕ Add a custom shark", expanded=not ss.custom_sharks):
        st.text_input("Name", key="cs_name", max_chars=NAME_MAX, placeholder="e.g. Kavya")
        st.text_input("Title", key="cs_title", max_chars=TITLE_MAX,
                      placeholder="e.g. The Climate Investor")
        st.text_area("What does this shark judge a pitch on?", key="cs_focus",
                     max_chars=FOCUS_MAX, height=100,
                     placeholder="e.g. Carbon impact, sustainability of the supply chain, "
                                 "and whether the business still works without subsidies.")
        st.text_input("Personality / speaking style (optional)", key="cs_style",
                      max_chars=STYLE_MAX, placeholder="e.g. Calm, data-driven, asks hard "
                                                       "questions about impact.")
        st.button("Add to the panel", key="add_shark", on_click=add_custom_shark, width="stretch")
        if ss.get("form_error"):
            st.error(ss.form_error)

    if ss.custom_sharks:
        st.caption("Your custom sharks")
        for s in ss.custom_sharks:
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"✨ **{s.name}** — {s.title}")
            col2.button("✕", key=f"rm_{s.name}", help=f"Remove {s.name}",
                        on_click=remove_custom_shark, args=(s.name,))

# --- main ---------------------------------------------------------------------
st.title("🦈 Pitch to the AI Sharks")
st.caption("Pitch your startup to a panel of AI investors. They judge it, argue, and make offers.")

if not os.getenv("GROQ_API_KEY"):
    st.error(
        "GROQ_API_KEY is not set. Locally, put it in a `.env` file. On Streamlit "
        "Community Cloud, add `GROQ_API_KEY = \"gsk_...\"` under App settings → Secrets."
    )
    st.stop()

st.selectbox("Start from a sample pitch", [*SAMPLES, WRITE_OWN], key="sample",
             on_change=load_sample,
             help="Load one of the bundled pitches, or clear the box to write your own.")
st.text_area("Your pitch", height=240, key="pitch",
             placeholder="What do you build, who is it for, how do you make money, "
                         "what traction do you have, and what's your ask?")
speak_button(ss.pitch, key="speak_pitch", label="🔊 Listen to the pitch")

panel = [by_name[n] for n in ss.panel if n in by_name]
if not panel:
    st.info("Pick at least one shark in the sidebar.")

if st.button("Face the Sharks 🦈", type="primary", disabled=not panel):
    try:
        with st.spinner(f"Checking your pitch, then {len(panel)} sharks deliberate…"):
            result = run_panel(ss.pitch, panel)
    except Exception as e:  # network, rate limit, bad key…
        st.error(f"The panel couldn't run: {e}")
        st.stop()
    # Keep the outcome in session state so it stays on screen when the user clicks
    # anything else (a listen button, the sidebar…), which reruns the script.
    ss.outcome = {"result": result, "titles": {s.name: s.title for s in panel}}

outcome = ss.get("outcome")
if outcome:
    result, titles = outcome["result"], outcome["titles"]
    guard = result["guard"]
    if not guard.is_pitch:
        st.warning(f"**The sharks won't hear this one.** {guard.reason}")
        if guard.tips:
            st.markdown("A pitch should include:\n" + "\n".join(f"- {t}" for t in guard.tips))
        speak_button(" ".join(["The sharks won't hear this one.", guard.reason,
                               "A pitch should include:", *[t + "." for t in guard.tips]]),
                     key="speak_guard")
        st.stop()

    def spoken_verdict(v) -> str:
        invest = v.stance.upper().startswith("INVEST")
        return (f"{v.shark}, {titles.get(v.shark, '')}. {'Invests' if invest else 'Passes'}. "
                + (f"Offer: {v.offer}. " if v.offer else "") + v.reasoning)

    st.subheader("The verdicts")
    speak_button(" ".join([spoken_verdict(v) for v in result["final"]]
                          + ["The host. " + result["summary"]]),
                 key="speak_all", label="🔊 Listen to everything")
    for i, v in enumerate(result["final"]):
        invest = v.stance.upper().startswith("INVEST")
        with st.container(border=True):
            st.markdown(f"### {'💰' if invest else '🚫'} {v.shark} — {'INVEST' if invest else 'PASS'}")
            st.caption(titles.get(v.shark, ""))
            if v.offer:
                st.markdown(f"**Offer:** {v.offer}")
            st.write(v.reasoning)
            speak_button(spoken_verdict(v), key=f"speak_shark_{i}")

    st.divider()
    st.markdown("### 🎤 The Host")
    st.info(result["summary"])
    speak_button(result["summary"], key="speak_host", label="🔊 Listen to the host")
