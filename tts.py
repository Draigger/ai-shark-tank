"""Read-aloud buttons, using the browser's built-in speech synthesis.

Speech happens entirely in the visitor's browser (the Web Speech API), so it is
free, needs no API key, adds no Groq calls, and works on Streamlit Community Cloud.
The button is a small inline Custom Component v2: it runs in the page itself, which
is what gives it access to `window.speechSynthesis`.
"""
from __future__ import annotations

import re

import streamlit as st

_UNITS = {"l": "lakh", "lakh": "lakh", "lakhs": "lakh", "lac": "lakh",
          "cr": "crore", "crore": "crore", "crores": "crore", "k": "thousand"}
_MONEY = re.compile(
    r"(?:Rs\.?|INR|₹)\s?(\d[\d,.]*(?:\s?[-–]\s?\d[\d,.]*)?)"
    r"(?:\s?(crores?|cr|lakhs?|lac|l|k)\b)?", re.IGNORECASE)


def speakable(text: str) -> str:
    """Turn on-screen text into something that sounds right read aloud.

    Drops Markdown symbols and reads Indian money the way people say it:
    'Rs 50L' -> '50 lakh rupees', 'Rs 2-3 lakh' -> '2 to 3 lakh rupees'.
    """
    def money(m: re.Match) -> str:
        amount = re.sub(r"\s?[-–]\s?", " to ", m.group(1)).replace(",", "")
        unit = _UNITS.get((m.group(2) or "").lower())
        return f"{amount} {unit} rupees" if unit else f"{amount} rupees"

    text = _MONEY.sub(money, text or "")
    text = re.sub(r"[*_`#>|]+", " ", text)            # Markdown emphasis, headings, tables
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # [link](url) -> link
    return " ".join(text.split())


_HTML = """
<button type="button" class="tts" aria-pressed="false"></button>
"""

_CSS = """
.tts {
  font: inherit;
  font-size: 0.875rem;
  color: var(--st-text-color);
  background: transparent;
  border: 1px solid var(--st-border-color, rgba(128, 128, 128, 0.4));
  border-radius: var(--st-base-radius, 0.5rem);
  padding: 0.25rem 0.9rem;
  min-height: 2.5rem;
  cursor: pointer;
}
.tts:hover:not(:disabled) { border-color: var(--st-primary-color); color: var(--st-primary-color); }
.tts:focus-visible { outline: 2px solid var(--st-primary-color); outline-offset: 2px; }
.tts[aria-pressed="true"] { border-color: var(--st-primary-color); color: var(--st-primary-color); }
.tts:disabled { opacity: 0.5; cursor: not-allowed; }
"""

_JS = """
export default function (component) {
  const { data, parentElement } = component
  const btn = parentElement.querySelector("button.tts")
  if (!btn) return
  const synth = window.speechSynthesis
  const id = data.id
  const label = data.label

  const idle = () => { btn.textContent = label; btn.setAttribute("aria-pressed", "false") }
  const playing = () => { btn.textContent = "⏹ Stop"; btn.setAttribute("aria-pressed", "true") }

  if (!synth || !window.SpeechSynthesisUtterance) {
    idle()
    btn.disabled = true
    btn.title = "Your browser can't read text aloud"
    return
  }

  // Re-render: drop the previous run's listener before adding a new one.
  if (parentElement.__ttsOff) parentElement.__ttsOff()
  const onOther = (e) => { if (e.detail !== id) idle() }
  window.addEventListener("shark-tts", onOther)
  parentElement.__ttsOff = () => window.removeEventListener("shark-tts", onOther)

  if (window.__sharkTTS === id && synth.speaking) playing(); else idle()

  const pickVoice = () => {
    const voices = synth.getVoices()
    return voices.find(v => v.lang === "en-IN")
        || voices.find(v => v.lang && v.lang.startsWith("en") && v.localService)
        || voices.find(v => v.lang && v.lang.startsWith("en"))
        || null
  }

  btn.onclick = () => {
    if (window.__sharkTTS === id && synth.speaking) {   // pressing Stop
      window.__sharkTTS = null
      synth.cancel()
      idle()
      return
    }
    synth.cancel()                                        // one voice at a time
    window.__sharkTTS = id
    window.dispatchEvent(new CustomEvent("shark-tts", { detail: id }))

    // Speak sentence by sentence: Chrome silently stops very long utterances.
    const chunks = (data.text.match(/[^.!?\\n]+[.!?]*/g) || [data.text])
      .map(s => s.trim()).filter(Boolean)
    const voice = pickVoice()
    const done = () => { if (window.__sharkTTS === id) { window.__sharkTTS = null; idle() } }
    chunks.forEach((chunk, i) => {
      const u = new SpeechSynthesisUtterance(chunk)
      if (voice) { u.voice = voice; u.lang = voice.lang } else { u.lang = "en-IN" }
      u.rate = data.rate || 1
      if (i === chunks.length - 1) { u.onend = done; u.onerror = done }
      synth.speak(u)
    })
    playing()
  }

  return () => { if (parentElement.__ttsOff) parentElement.__ttsOff() }
}
"""

_SPEAK = st.components.v2.component("shark_speak_button", html=_HTML, css=_CSS, js=_JS)


def speak_button(text: str, *, key: str, label: str = "🔊 Listen", rate: float = 1.0) -> None:
    """Show a button that reads `text` aloud; pressing it again stops."""
    text = speakable(text)
    if not text:
        return
    _SPEAK(data={"id": key, "text": text, "label": label, "rate": rate},
           key=key, width="content")
