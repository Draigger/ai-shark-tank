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
import ui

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
        # The files are hard-wrapped at ~80 characters; rejoin each paragraph's lines
        # so the text reflows in the (wider) pitch box instead of breaking mid-sentence.
        paras = [" ".join(line.strip() for line in para.splitlines())
                 for para in text.strip().split("\n\n")]
        text = "\n\n".join(paras)
        samples[paras[0]] = text
    return samples


SAMPLES = load_samples()
SAMPLE = next(iter(SAMPLES.values()))      # TiffinAI, the default

MAX_CUSTOM = 3      # custom sharks a user can create
MAX_PANEL = 6       # sharks per run: each one adds 2 Groq calls on the free tier

st.set_page_config(page_title="Pitch to the AI Sharks", page_icon="🦈", layout="wide")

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
    st.subheader("Set up the panel")
    by_name = {s.name: s for s in all_sharks()}
    st.multiselect(
        "Sharks facing your pitch", options=list(by_name), key="panel",
        format_func=lambda n: n + (" (yours)" if by_name[n].custom else ""),
        max_selections=MAX_PANEL,
        help=f"Pick 1–{MAX_PANEL}. More sharks means a longer wait on the free Groq tier.",
    )

    with st.expander("Add your own shark", icon=":material/person_add:",
                     expanded=not ss.custom_sharks):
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
        st.caption("Your sharks")
        for s in ss.custom_sharks:
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"**{s.name}**  \n{s.title}")
            col2.button(":material/close:", key=f"rm_{s.name}", help=f"Remove {s.name}",
                        on_click=remove_custom_shark, args=(s.name,))

# --- main ---------------------------------------------------------------------
ui.inject_css()
ui.show_title("A panel of AI investors reads your pitch, argues it out, "
              "and decides whether to put their money in.")

if not os.getenv("GROQ_API_KEY"):
    st.error(
        "GROQ_API_KEY is not set. Locally, put it in a `.env` file. On Streamlit "
        "Community Cloud, add `GROQ_API_KEY = \"gsk_...\"` under App settings → Secrets."
    )
    st.stop()

panel = [by_name[n] for n in ss.panel if n in by_name]
outcome = ss.get("outcome")
result = outcome["result"] if outcome else None
judged = bool(result and result["guard"].is_pitch)


def spoken_verdict(v, titles) -> str:
    return (f"{v.shark}, {titles.get(v.shark, '')}. {'Invests' if ui.is_in(v.stance) else 'Passes'}. "
            + (f"Offer: {v.offer}. " if v.offer else "") + v.reasoning)


# --- the bench: who is on the panel, or how they voted ---------------------------
if judged:
    titles = outcome["titles"]
    head, listen = st.columns([3, 1], vertical_alignment="bottom")
    with head:
        ui.tally(result["final"])
    with listen.container(horizontal_alignment="right"):
        speak_button(" ".join([spoken_verdict(v, titles) for v in result["final"]]
                              + ["The host. " + result["summary"]]),
                     key="speak_all", label="🔊 Listen to everything")
    ui.bench(outcome["sharks"], result["final"])

    st.space("small")
    ui.host(result["summary"])
    speak_button(result["summary"], key="speak_host", label="🔊 Listen to the host")

    st.space("small")
    st.subheader("What each shark said")
    cols = st.columns(2, gap="medium")
    for i, v in enumerate(result["final"]):
        with cols[i % 2].container(border=True):
            ui.said(v, titles.get(v.shark, ""))
            speak_button(spoken_verdict(v, titles), key=f"speak_shark_{i}")
    st.space("medium")
elif panel:
    ui.bench(panel)
else:
    st.info("The bench is empty. Pick at least one shark in the sidebar.")

# --- the pitch -------------------------------------------------------------------
st.space("small")
left, right = st.columns([3, 2], gap="large")
with left:
    st.subheader("Pitch again" if judged else "Your pitch")
    if result and not result["guard"].is_pitch:
        guard = result["guard"]
        st.warning(f"**The sharks won't hear this one.** {guard.reason}")
        if guard.tips:
            st.markdown("A pitch should include:\n" + "\n".join(f"- {t}" for t in guard.tips))
        speak_button(" ".join(["The sharks won't hear this one.", guard.reason,
                               "A pitch should include:", *[t + "." for t in guard.tips]]),
                     key="speak_guard")
    st.selectbox("Start from a sample pitch", [*SAMPLES, WRITE_OWN], key="sample",
                 on_change=load_sample,
                 help="Load one of the bundled pitches, or clear the box to write your own.")
    st.text_area("Your pitch", height=230, key="pitch", label_visibility="collapsed",
                 placeholder="What do you build, who is it for, how do you make money, "
                             "what traction do you have, and what's your ask?")
    go, hear = st.columns([1, 1], vertical_alignment="center")
    with go:
        face = st.button("Face the sharks", type="primary", disabled=not panel,
                         icon=":material/gavel:", width="stretch")
    with hear:
        speak_button(ss.pitch, key="speak_pitch", label="🔊 Listen to the pitch")

with right:
    st.subheader("How a round works")
    ui.steps()

if face:
    try:
        with left, st.spinner(f"Checking your pitch, then {len(panel)} sharks deliberate…"):
            result = run_panel(ss.pitch, panel)
    except Exception as e:  # network, rate limit, bad key…
        left.error(f"The panel couldn't run: {e}")
        st.stop()
    # Kept in session state so the outcome stays on screen across reruns (sidebar
    # clicks and so on), then rerun so it renders at the top under the bench.
    ss.outcome = {"result": result, "titles": {s.name: s.title for s in panel},
                  "sharks": panel}
    st.rerun()
