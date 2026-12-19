"""Custom pieces of the "studio floor" design: the show title, the bench, verdict blocks.

Colours and fonts for Streamlit's own widgets live in .streamlit/config.toml. This
file only draws the elements Streamlit has no widget for. Every piece of text that
comes from a user (custom shark names) or the model (offers, reasoning) goes through
`esc` before it reaches the page.
"""
from __future__ import annotations

from html import escape

import streamlit as st

INK, CHEQUE, RED_LIGHT, PETROL = "#0E2A36", "#17734A", "#B2392B", "#0F5C73"

_CSS = f"""
<style>
.show-title {{
  font-family: Archivo, sans-serif;
  font-stretch: 125%;
  font-weight: 900;
  font-size: clamp(2.25rem, 5vw, 4rem);
  line-height: 0.95;
  letter-spacing: -0.01em;
  color: {INK};
  margin: 0 0 0.75rem;
}}
.show-sub {{
  font-size: 1.125rem;
  line-height: 1.5;
  max-width: 34em;
  color: #3D5560;
  margin: 0;
}}

/* The bench: one seat per shark. Waiting = nameplate on a desk; in = lit cheque green;
   out = an empty outlined chair. */
.bench {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(10.5rem, 1fr));
  gap: 0.75rem;
  margin: 0.25rem 0 0.5rem;
}}
.seat {{
  position: relative;
  border-radius: 6px;
  padding: 1rem 1rem 1.1rem;
  min-height: 8.5rem;
  display: flex;
  flex-direction: column;
  background: #FFFFFF;
  border: 1.5px solid {INK};
  color: {INK};
}}
.seat-name {{
  font-stretch: 75%;
  font-weight: 700;
  font-size: 1.6rem;
  line-height: 1;
}}
.seat-lens {{ font-size: 0.875rem; line-height: 1.3; margin-top: 0.3rem; opacity: 0.8; }}
.seat-looks {{ margin-top: auto; padding-top: 0.75rem; font-size: 0.85rem; line-height: 1.35; opacity: 0.75; }}
.seat-mine {{ font-size: 0.8rem; margin-top: 0.15rem; opacity: 0.7; font-style: italic; }}
.seat-call {{
  margin-top: auto;
  padding-top: 0.75rem;
  font-stretch: 125%;
  font-weight: 800;
  font-size: 1.5rem;
  line-height: 1;
}}
.seat-offer {{ font-weight: 600; font-size: 0.95rem; margin-top: 0.3rem; }}
.seat.is-out .seat-offer {{ font-weight: 400; }}
.seat.is-in {{ background: {CHEQUE}; border-color: {CHEQUE}; color: #FFFFFF; }}
.seat.is-in .seat-lens {{ opacity: 0.95; }}
.seat.is-out {{ background: transparent; border: 1.5px dashed #8FA3A9; color: #5B7079; }}
.seat.is-out .seat-call {{ color: {RED_LIGHT}; }}

/* The one orchestrated moment: when verdicts arrive, the seats light up in turn. */
@media (prefers-reduced-motion: no-preference) {{
  .bench.is-verdict .seat {{ animation: seat-on 420ms ease-out both; }}
  .bench.is-verdict .seat:nth-child(2) {{ animation-delay: 140ms; }}
  .bench.is-verdict .seat:nth-child(3) {{ animation-delay: 280ms; }}
  .bench.is-verdict .seat:nth-child(4) {{ animation-delay: 420ms; }}
  .bench.is-verdict .seat:nth-child(5) {{ animation-delay: 560ms; }}
  .bench.is-verdict .seat:nth-child(6) {{ animation-delay: 700ms; }}
}}
@keyframes seat-on {{
  from {{ background: #FFFFFF; color: {INK}; border-color: {INK}; border-style: solid; }}
}}

.tally {{
  font-stretch: 112%;
  font-weight: 800;
  font-size: clamp(1.5rem, 3vw, 2rem);
  line-height: 1.1;
  color: {INK};
  margin: 1.5rem 0 0;
}}

/* How a round works: a real sequence, so it is numbered. */
.steps {{ list-style: none; counter-reset: step; padding: 0; margin: 0; }}
.steps li {{
  counter-increment: step;
  display: grid;
  grid-template-columns: 2rem 1fr;
  gap: 0.25rem 0.75rem;
  padding: 0.7rem 0;
  border-top: 1px solid #C9D6D3;
  line-height: 1.45;
}}
.steps li::before {{
  content: counter(step);
  font-stretch: 125%;
  font-weight: 800;
  font-size: 1.25rem;
  color: {PETROL};
  grid-row: span 2;
}}
.steps b {{ font-weight: 700; }}
.steps span {{ color: #3D5560; font-size: 0.95rem; }}

/* A shark's reasoning. */
.said-head {{ display: flex; align-items: baseline; gap: 0.6rem; flex-wrap: wrap; }}
.said-name {{ font-stretch: 75%; font-weight: 700; font-size: 1.35rem; color: {INK}; }}
.said-lens {{ font-size: 0.875rem; color: #5B7079; }}
.said-call {{ font-weight: 800; font-stretch: 112%; font-size: 1rem; margin-left: auto; }}
.said-call.is-in {{ color: {CHEQUE}; }}
.said-call.is-out {{ color: {RED_LIGHT}; }}
.said-offer {{
  display: inline-block;
  margin: 0.5rem 0 0;
  padding: 0.2rem 0.55rem;
  border-radius: 4px;
  background: #E3F1EA;
  color: #0F5535;
  font-weight: 600;
}}
.said-text {{ margin: 0.6rem 0 0; line-height: 1.55; max-width: 38em; }}

/* The host's wrap-up. */
.host {{
  border-left: 4px solid {PETROL};
  padding: 0.25rem 0 0.25rem 1.1rem;
  margin: 0;
}}
.host-who {{ font-weight: 700; font-size: 0.95rem; color: {PETROL}; margin: 0 0 0.35rem; }}
.host-text {{ font-size: 1.2rem; line-height: 1.55; margin: 0; max-width: 40em; color: {INK}; }}
</style>
"""


def esc(text) -> str:
    return escape(str(text or ""), quote=True)


def is_in(stance: str) -> bool:
    return (stance or "").upper().startswith("INVEST")


def inject_css() -> None:
    st.html(_CSS)


def show_title(subtitle: str) -> None:
    st.html(f'<h1 class="show-title">Pitch to the AI Sharks</h1>'
            f'<p class="show-sub">{esc(subtitle)}</p>')


def bench(sharks, verdicts=None) -> None:
    """The row of seats. With `verdicts`, each seat shows that shark's call and offer."""
    by_name = {v.shark: v for v in (verdicts or [])}
    seats = []
    for s in sharks:
        v = by_name.get(s.name)
        cls, call = "seat", ""
        if v is not None:
            got_in = is_in(v.stance)
            cls += " is-in" if got_in else " is-out"
            offer = esc(v.offer) if got_in and v.offer else ("Offer to follow" if got_in else "No offer")
            call = (f'<div class="seat-call">{"In" if got_in else "Out"}</div>'
                    f'<div class="seat-offer">{offer}</div>')
        else:
            call = f'<div class="seat-looks">{esc(getattr(s, "looks_at", ""))}</div>'
        mine = '<div class="seat-mine">Your shark</div>' if getattr(s, "custom", False) else ""
        seats.append(f'<div role="listitem" class="{cls}"><div class="seat-name">{esc(s.name)}</div>'
                     f'<div class="seat-lens">{esc(s.title)}</div>{mine}{call}</div>')
    state = " is-verdict" if verdicts else ""
    st.html(f'<div class="bench{state}" role="list">' + "".join(seats) + "</div>")


def tally(verdicts) -> None:
    n_in = sum(is_in(v.stance) for v in verdicts)
    total = len(verdicts)
    if n_in == 0:
        text = "Every shark is out"
    elif n_in == total:
        text = f"All {total} sharks are in" if total > 1 else "The shark is in"
    else:
        text = f"{n_in} of {total} sharks are in"
    st.html(f'<p class="tally">{esc(text)}</p>')


def steps() -> None:
    st.html("""
<ol class="steps">
  <li><b>The pitch is checked</b><span>Gibberish or anything that isn't a business pitch is turned away before the panel sees it.</span></li>
  <li><b>Each shark judges alone</b><span>Every shark reads the pitch through their own lens and decides in or out.</span></li>
  <li><b>They argue</b><span>Each shark sees the others' calls and can change their mind or their offer.</span></li>
  <li><b>The host sums up</b><span>Where they agreed, where they clashed, and one thing to fix next.</span></li>
</ol>""")


def said(v, title: str) -> None:
    got_in = is_in(v.stance)
    st.html(
        f'<div class="said-head"><span class="said-name">{esc(v.shark)}</span>'
        f'<span class="said-lens">{esc(title)}</span>'
        f'<span class="said-call {"is-in" if got_in else "is-out"}">{"In" if got_in else "Out"}</span></div>'
        + (f'<p class="said-offer">Offer: {esc(v.offer)}</p>' if got_in and v.offer else "")
        + f'<p class="said-text">{esc(v.reasoning)}</p>')


def host(summary: str) -> None:
    st.html(f'<figure class="host"><p class="host-who">The host</p>'
            f'<p class="host-text">{esc(summary)}</p></figure>')
