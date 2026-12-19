"""FIN04: Guided Golden-Hour Fraud Reporting Assistant (Hackday 2.0)."""

import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import streamlit as st

from content import LANGUAGES, SPEECH_CODES, TEXT, sample
from fraud import (
    build_report,
    by_bank,
    cross_check,
    now_ist,
    read_screenshot,
    read_sms,
    read_story,
    rupees,
    total_loss,
    when_text,
)
from helpers import VOICES, MissingKey, speak, transcribe

EMPTY_STORY = {
    "payments": [], "stated_total": None, "scam_type": "other",
    "remote_app": False, "events": [], "summary": "",
}

st.set_page_config(page_title="Golden Hour", page_icon="⏱️")
state = st.session_state
state.setdefault("story", "")
state.setdefault("sms", "")
state.setdefault("sample_shot", None)
state.setdefault("run", 0)
state.setdefault("uploader", 0)


def plain(text):
    """Stop AI or user text from being read as formatting."""
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~$:])", r"\\\1", str(text))


def load_sample(name):
    case = sample(name, now_ist())
    state["story"], state["sms"], state["sample_shot"] = case["story"], case["sms"], case["shot"]
    state["uploader"] += 1  # a new key empties the uploader
    state.pop("result", None)


def remove_sample_shot():
    state["sample_shot"] = None


def error_text(error):
    """Show our own messages only. Service errors can contain account details."""
    return str(error) if isinstance(error, MissingKey) else t["busy"]


def add_recording():
    """Turn a new recording into text and add it to the story."""
    recording = state.get("mic")
    if not recording:
        return
    try:
        heard = transcribe(recording.getvalue(), SPEECH_CODES[language])
    except Exception as e:
        state["notice"] = ("error", error_text(e))
        return
    if heard:
        state["story"] = f"{state['story']}\n{heard}".strip()
        state["notice"] = ("success", t["heard"])
    else:
        state["notice"] = ("warning", t["no_speech"])


def listen_button(label, text, key):
    if st.button(label, key=key, icon=":material/volume_up:"):
        try:
            with st.spinner(t["making"]):
                # Spaced digits make the voice say "one nine three zero".
                audio = speak(text.replace("1930", "1 9 3 0"), VOICES[language])
            st.audio(audio, format="audio/mp3", autoplay=True)
        except Exception:
            st.error(t["tts_fail"])


# ---------- Top: language and urgent steps (these work without AI) ----------

choice = st.segmented_control(
    "Language", list(LANGUAGES), default="English", key="language", label_visibility="collapsed"
)
# Tapping the selected language again clears it, so remember the last choice.
state["last_language"] = choice or state.get("last_language", "English")
language = LANGUAGES[state["last_language"]]
t = TEXT[language]

st.title("Golden Hour")
st.write(t["tagline"])
st.warning(t["badge"], icon=":material/science:")

st.html(f"""
<style>
.gh {{background:#8f1d1d;color:#fff;border-radius:10px;padding:16px 18px}}
.gh h2 {{margin:0 0 10px;font-size:1.1rem;color:#fff;padding:0}}
.gh div {{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}}
.gh a,.gh span {{display:block;background:#fff;color:#5f1212;border-radius:8px;padding:12px 14px;text-decoration:none;font-size:.9rem}}
.gh a:focus-visible {{outline:3px solid #ffd166;outline-offset:2px}}
.gh b {{display:block;font-size:1.05rem}}
</style>
<section class="gh"><h2>{t["urgent"]}</h2><div>
<a href="tel:1930"><b>{t["u1"]}</b>{t["u1d"]}</a>
<span><b>{t["u2"]}</b>{t["u2d"]}</span>
<a href="https://cybercrime.gov.in" target="_blank" rel="noopener"><b>{t["u3"]}</b>{t["u3d"]}</a>
</div></section>
""")

# ---------- Step 1: collect ----------

st.header(t["step1"])
st.caption(t["samples"])
for column, name in zip(st.columns(3), ("kyc", "qr", "job")):
    column.button(
        t[f"s_{name}"], key=f"sample_{name}", on_click=load_sample, args=(name,), width="stretch"
    )

st.text_area(t["story"], key="story", height=150, placeholder=t["story_ph"])
st.audio_input(t["mic"], key="mic", on_change=add_recording)
if "notice" in state:
    kind, message = state.pop("notice")
    getattr(st, kind)(message)
st.text_area(t["sms"], key="sms", height=110, placeholder=t["sms_ph"])
uploads = st.file_uploader(
    t["shots"], type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True,
    key=f"shots_{state['uploader']}",
)
images = list({u.getvalue(): u.type for u in uploads or []}.items())  # skips exact copies
if state["sample_shot"]:
    images.append((state["sample_shot"], "image/png"))
    st.image(state["sample_shot"], caption=t["sample_shot"], width=220)
    st.button(t["remove_sample"], on_click=remove_sample_shot)
st.caption(t["privacy"])

story_text, sms_text = state["story"].strip(), state["sms"].strip()
fingerprint = hashlib.sha256(
    "\0".join([story_text, sms_text]).encode() + b"".join(data for data, _ in images)
).hexdigest()

if st.button(t["check"], key="check", type="primary", width="stretch"):
    previous = state.get("result")
    if not (story_text or sms_text or images):
        st.info(t["need_input"])
    elif previous and previous["fingerprint"] == fingerprint and not previous["errors"]:
        pass  # nothing changed, so don't use up AI requests
    else:
        now = now_ist()
        # (label for errors, reading function, its inputs)
        inputs = []
        if story_text:
            inputs.append((t["story"], read_story, (story_text, now)))
        if sms_text:
            inputs.append((t["sms"], read_sms, (sms_text, now)))
        for data, mime in images:
            inputs.append((t["shots"], read_screenshot, (data, mime, now)))

        story, evidence, errors = None, [], []
        # Read everything at the same time, then collect the results in order.
        with st.spinner(t["checking"]), ThreadPoolExecutor(max_workers=4) as pool:
            replies = [(label, read, pool.submit(read, *args)) for label, read, args in inputs]
            for label, read, reply in replies:
                try:
                    if read is read_story:
                        story = reply.result()
                    else:
                        evidence += reply.result()
                except Exception as e:
                    errors.append(f"{label}: {error_text(e)}")
        has_story = story is not None
        story = story or EMPTY_STORY
        state["run"] += 1
        state["result"] = {
            "story": story,
            "has_story": has_story,
            "payments": cross_check(story["payments"], evidence, story["stated_total"]),
            "errors": errors,
            "fingerprint": fingerprint,
        }

if "result" not in state:
    st.stop()

result = state["result"]
for error in result["errors"]:
    st.error(t["ai_fail"].format(e=error))
if result["fingerprint"] != fingerprint:
    st.warning(t["changed"])
if not result["payments"]:
    if not result["errors"]:
        st.info(t["none"])
    st.stop()

# ---------- Step 2: check each payment ----------

st.header(t["step2"])
summary_area = st.container()
STATUS_COLOURS = {
    "match": "green", "evidence": "blue", "amount_differs": "orange",
    "not_in_story": "orange", "story_only": "blue",
}
payments, questions = [], []


def source_names(sources):
    return ", ".join(t[f"{s}_s"] for s in sources)


for number, found in enumerate(result["payments"], 1):
    p = {**found, "is_fraud": True}
    status = p["status"]
    if status == "not_in_story" and not result["has_story"]:
        status = "evidence"
    key = f"{state['run']}_{number}"
    asks = []  # questions still open for this payment
    with st.container(border=True):
        heading = st.empty()
        st.caption(f"{t['from']}: {source_names(p['sources'])}")
        proof = source_names(s for s in p["sources"] if s != "story")

        if found["amount"] is None:
            question = t["q_missing"].format(n=number)
            p["amount"] = st.number_input(question, min_value=1.0, value=None, step=1.0, key=f"missing_{key}")
            if p["amount"] is None:
                p["is_fraud"] = None
                asks.append(question)
        elif status == "amount_differs":
            question = t["q_amount"].format(a=rupees(p["story_amount"]), b=rupees(p["amount"]), src=proof)
            options = [found["amount"], found["story_amount"]]
            answer = st.radio(
                question, options, index=None, format_func=rupees, key=f"amt_{key}", horizontal=True
            )
            if answer is None:
                p["is_fraud"] = None
                asks.append(question)
            else:
                p["amount"] = answer

        if status in ("not_in_story", "evidence"):
            wording = t["q_fraud"] if status == "not_in_story" else t["q_evidence"]
            question = wording.format(a=rupees(p["amount"]), src=proof)
            answer = st.radio(
                question, ["yes", "no"], index=None, format_func=t.get, key=f"fraud_{key}", horizontal=True
            )
            if answer is None:
                p["is_fraud"] = None
                asks.append(question)
            elif answer == "no":
                p["is_fraud"] = False

        if not found["txn_id"] and p["is_fraud"] is not False:
            typed = st.text_input(t["q_id"], key=f"id_{key}", placeholder=t["q_id_help"])
            p["txn_id"] = typed.strip() or None
            if not p["txn_id"]:
                asks.append(t["q_id_say"].format(n=number))

        with st.expander(t["edit"]):
            left, right = st.columns(2)
            if found["amount"] is not None:
                # An edited amount wins over the answer above.
                edited = left.number_input(
                    t["amount"], min_value=1.0, value=found["amount"], step=1.0, key=f"edit_{key}"
                )
                if edited != found["amount"]:
                    p["amount"] = edited
                    if status == "amount_differs" and p["is_fraud"] is None:
                        p["is_fraud"] = True
                        asks.pop(0)
            p["bank"] = right.text_input(t["bank"], value=found["bank"] or "", key=f"bank_{key}").strip() or None
            when = found["when"]
            p["date"] = left.date_input(t["date"], value=found["date"], key=f"day_{key}")
            clock = right.time_input(t["time"], value=when.time() if when else None, step=60, key=f"clock_{key}")
            p["when"] = datetime.combine(p["date"], clock) if p["date"] and clock else None
            p["payee"] = st.text_input(t["payee"], value=found["payee"] or "", key=f"payee_{key}").strip() or None
            if status in ("match", "story_only", "amount_differs"):
                if st.checkbox(t["no"], key=f"reject_{key}"):
                    p["is_fraud"] = False

        moment = when_text(p, "%d %b", unknown="")
        heading.markdown(
            f"**{t['payment'].format(n=number)} · {plain(rupees(p['amount']))}** {plain(moment)} "
            f":{STATUS_COLOURS[status]}-badge[{t[status]}]"
        )
    payments.append(p)
    if p["is_fraud"] is not False:
        questions += asks

fraud = [p for p in payments if p["is_fraud"]]
undecided = any(p["is_fraud"] is None for p in payments)


@st.fragment(run_every=30)
def show_summary():
    times = [p["when"] for p in payments if p["when"] and p["is_fraud"] is not False]
    minutes = int((now_ist() - min(times)).total_seconds() // 60) if times else -1
    if minutes < 0:
        since = t["time_unknown"]
    elif minutes < 60:
        since = t["min"].format(m=minutes)
    elif minutes < 48 * 60:
        since = t["hr"].format(h=minutes // 60, m=minutes % 60)
    else:
        since = t["day"].format(d=minutes // 1440)
    facts = [
        (t["since"], since),
        (t["total"], rupees(total_loss(payments))),
        (t["count"], len(fraud)),
        (t["open"], len(questions)),
    ]
    cells = "".join(f"<div><span>{name}</span><b>{value}</b></div>" for name, value in facts)
    st.html(f"""
<style>
.facts {{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0}}
.facts > div {{border:1px solid #d5dee1;border-radius:8px;padding:10px 14px}}
.facts span {{display:block;font-size:.85rem;color:#4a5c62}}
.facts b {{display:block;margin-top:2px;font-size:1.5rem;font-weight:600}}
</style>
<div class="facts">{cells}</div>
""")
    st.info(t["hurry"], icon=":material/call:")


with summary_area:
    show_summary()
listen_button(t["listen_q"], " ".join(questions) or t["no_q"], "listen_questions")

# ---------- Step 3: report, call script and next steps ----------

st.header(t["step3"])
if undecided:
    st.warning(t["pending"])
if not fraud:
    if not undecided:
        st.info(t["no_fraud"])
    st.stop()

st.warning(t["not_filed"])
report = build_report(result["story"], payments)
st.code(report, language=None, wrap_lines=True)
st.caption(t["copy"])
st.download_button(t["download"], report, file_name="fraud_report.txt", icon=":material/download:")

st.subheader(t["call"])
items = [
    t["script_item"].format(
        a=rupees(p["amount"]),
        t=when_text(p, "%d-%m-%Y", unknown=t["unknown"]),
        b=p["bank"] or t["your_bank"],
        i=p["txn_id"] or t["unknown"],
    )
    for p in fraud
]
script = t["script"].format(total=rupees(total_loss(payments)), n=len(fraud), list=" ".join(items))
st.code(script, language=None, wrap_lines=True)
st.caption(t["write_ack"])

st.subheader(t["next"])
story = result["story"]
steps = list(t["steps"])
extra = [t["remote"]] if story["remote_app"] else []
extra.append(t["scam"][story["scam_type"]])
calls = [
    t["bank_call"].format(b=bank or t["your_bank2"], p=", ".join(map(str, numbers)))
    for bank, numbers in by_bank(payments).items()
]
steps = steps[:2] + calls + extra + steps[2:]
st.markdown("\n".join(f"{i}. {plain(step)}" for i, step in enumerate(steps, 1)))
listen_button(t["listen"], " ".join(steps), "listen_steps")
