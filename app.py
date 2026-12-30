from __future__ import annotations

import base64
import hashlib
import html
import re
from typing import Any

import streamlit as st


DEFAULT_SPARK = "tiny rituals"
DEFAULT_FRICTION = "lonely commutes"

VIBES = ("Useful weird", "Quietly delightful", "Bright and bold")
SCOPES = ("Weekend", "2-week sprint", "Big vision")

CONCEPTS: tuple[dict[str, Any], ...] = (
    {
        "name": "Pocket Observatory",
        "tagline": "Find a little wonder in the in-between.",
        "shape": (
            "A pocket-sized field guide for people dealing with {friction}, "
            "with {spark} as its secret ingredient."
        ),
        "features": (
            ("Catch the moment", "Save a tiny note, photo, or place when the day shifts."),
            ("Build your field guide", "Watch small moments become a personal collection."),
            ("Pass it forward", "Send one bright spot to someone who could use it."),
        ),
        "demo": (
            "Start with one familiar moment of {friction}.",
            "Add a small detail borrowed from {spark}.",
            "See the ordinary moment become worth keeping.",
        ),
    },
    {
        "name": "Soft Signal",
        "tagline": "A kinder nudge, right when you need one.",
        "shape": (
            "A gentle reset button that offers a short break inspired by {spark} "
            "when people are dealing with {friction}."
        ),
        "features": (
            ("Name the moment", "Pick the everyday situation that is taking up space."),
            ("Choose a reset", "Get one small, doable action shaped by your interests."),
            ("Notice what helps", "Keep a private trail of the resets that actually land."),
        ),
        "demo": (
            "Tap a moment that tends to feel like {friction}.",
            "Choose a tiny reset with the flavor of {spark}.",
            "Leave with one action small enough to try now.",
        ),
    },
    {
        "name": "Sidequest Club",
        "tagline": "Give the boring bits a better side plot.",
        "shape": (
            "A tiny daily game that turns dealing with {friction} into a side "
            "quest, with {spark} as the unexpected power-up."
        ),
        "features": (
            ("Draw a side quest", "Get one playful challenge matched to the moment."),
            ("Collect tiny wins", "Turn finished quests into a growing badge shelf."),
            ("Bring a friend", "Trade a challenge with someone on the same wavelength."),
        ),
        "demo": (
            "Draw a quest for a moment of {friction}.",
            "Complete it with a twist from {spark}.",
            "Unlock a tiny win and send the next quest to a friend.",
        ),
    },
    {
        "name": "Good Detour",
        "tagline": "Make room for the route you did not plan.",
        "shape": (
            "A community-made map of small detours inspired by {spark}, "
            "for people navigating {friction}."
        ),
        "features": (
            ("Find a nearby detour", "Browse small, human-recommended ways to shift the mood."),
            ("Leave a marker", "Add one useful detail for the next person passing through."),
            ("Follow a feeling", "Filter the map for the kind of moment you need."),
        ),
        "demo": (
            "Open the map near a place connected to {friction}.",
            "Find a nearby marker inspired by {spark}.",
            "Try the detour and leave a note for the next person.",
        ),
    },
    {
        "name": "Tiny Broadcast",
        "tagline": "Send the good part of today a little further.",
        "shape": (
            "A pocket audio postcard maker that captures the mood of {friction} "
            "in a moment layered with {spark}."
        ),
        "features": (
            ("Record a detail", "Capture a short sound, thought, or voice note."),
            ("Add a little color", "Pair the recording with a cue from your favorite thing."),
            ("Send a postcard", "Share a small, human moment without a full social feed."),
        ),
        "demo": (
            "Record ten seconds from a moment of {friction}.",
            "Layer in one cue inspired by {spark}.",
            "Send the tiny audio postcard to one person.",
        ),
    },
)

BUILD_PLANS = {
    "Weekend": (
        ("Make the core interaction", "Build one focused screen to try the main idea."),
        ("Add sample content", "Three examples make the first visit feel real."),
        ("Give it a shareable finish", "Let someone show their result to a friend."),
    ),
    "Two-week sprint": (
        ("Build the first complete flow", "Take someone from their first action to a useful result."),
        ("Make results easy to revisit", "Add one simple way to browse or filter."),
        ("Test with five people", "Watch for rough edges, then improve the flow."),
    ),
    "Big vision": (
        ("Design the first-time journey", "Help each person understand where to begin."),
        ("Grow a useful library", "Make community contributions easy to explore."),
        ("Close the feedback loop", "Learn what helps while minimizing personal data."),
    ),
}

VIBE_NOTES = {
    "Useful weird": "Keep one surprising detail; make the rest effortless.",
    "Quietly delightful": "Make the interface feel calm, warm, and easy to return to.",
    "Bright and bold": "Give the idea a clear social hook and a moment worth sharing.",
}


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def make_concept(
    spark: str,
    friction: str,
    vibe: str = VIBES[0],
    scope: str = SCOPES[0],
) -> dict[str, Any]:
    """Create a stable, local-only concept from two user-supplied ingredients."""
    clean_spark = _clean(spark)
    clean_friction = _clean(friction)
    if not clean_spark or not clean_friction:
        raise ValueError("Both ingredients need a little something in them.")
    if len(clean_spark) > 64 or len(clean_friction) > 64:
        raise ValueError("Keep each ingredient to 64 characters or fewer.")
    if vibe not in VIBES or scope not in SCOPES:
        raise ValueError("Choose a vibe and build scope from the available options.")

    seed = "\x1f".join((clean_spark.casefold(), clean_friction.casefold(), vibe, scope))
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    recipe = CONCEPTS[int(digest[:8], 16) % len(CONCEPTS)]

    return {
        "name": recipe["name"],
        "tagline": recipe["tagline"],
        "spark": clean_spark,
        "friction": clean_friction,
        "vibe": vibe,
        "scope": scope,
        "shape": recipe["shape"].format(spark=clean_spark, friction=clean_friction),
        "features": recipe["features"],
        "demo": tuple(
            step.format(spark=clean_spark, friction=clean_friction)
            for step in recipe["demo"]
        ),
        "build": BUILD_PLANS[scope],
        "vibe_note": VIBE_NOTES[vibe],
        "id": digest[:6].upper(),
    }


def blueprint_markdown(concept: dict[str, Any]) -> str:
    feature_lines = "\n".join(
        f"- **{title}:** {description}" for title, description in concept["features"]
    )
    demo_lines = "\n".join(
        f"{index}. {step}" for index, step in enumerate(concept["demo"], start=1)
    )
    build_lines = "\n".join(
        f"- [ ] **{title}:** {description}"
        for title, description in concept["build"]
    )
    return (
        f"# {concept['name']}\n\n"
        f"> {concept['tagline']}\n\n"
        f"**The fusion:** {concept['spark']} × {concept['friction']}\n\n"
        f"## The idea\n\n{concept['shape']}\n\n"
        f"## Three useful moves\n\n{feature_lines}\n\n"
        f"## The 30-second demo\n\n{demo_lines}\n\n"
        f"## First build: {concept['scope']}\n\n{build_lines}\n\n"
        f"**Design note:** {concept['vibe_note']}\n"
    )


def _escape(value: str) -> str:
    return html.escape(value, quote=True)


def _markdown_download_link(markdown: str, filename: str) -> str:
    encoded = base64.b64encode(markdown.encode("utf-8")).decode("ascii")
    safe_filename = _escape(filename)
    return (
        f'<a class="download-card-link" href="data:text/markdown;charset=utf-8;base64,{encoded}" '
        f'download="{safe_filename}" aria-label="Download {safe_filename}">'
        "DOWNLOAD BUILD CARD</a>"
    )


def _styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --paper: #f5f3ed;
            --ink: #171916;
            --muted: #656960;
            --line: #d9d8cf;
            --acid: #c9f36a;
            --violet: #a998ff;
            --orange: #ff765e;
        }
        .stApp { background: var(--paper); color: var(--ink); }
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stMainBlockContainer"] {
            max-width: 1220px;
            padding: 2.15rem 2.1rem 5rem;
        }
        #MainMenu, footer { visibility: hidden; }
        .brand-row {
            display: flex; align-items: center; justify-content: space-between;
            padding-bottom: 1.35rem; border-bottom: 1px solid var(--line);
        }
        .brand-lockup { display: flex; align-items: center; gap: .75rem; }
        .brand-mark {
            display: grid; place-items: center; width: 2.3rem; height: 2.3rem;
            border-radius: 50%; background: var(--ink); color: var(--acid);
            font: 800 1rem/1 Arial, sans-serif; transform: rotate(-8deg);
        }
        .brand-name {
            color: var(--ink); font: 900 1.12rem/1 Arial, sans-serif;
            letter-spacing: -.055em;
        }
        .brand-sub {
            color: var(--muted); font: 600 .58rem/1.3 monospace;
            letter-spacing: .12em; text-transform: uppercase; margin-top: .22rem;
        }
        .top-stamp {
            color: var(--muted); font: 600 .66rem/1.2 monospace;
            letter-spacing: .12em; text-align: right; text-transform: uppercase;
        }
        .hero-copy { padding: 2.3rem 0 1.4rem; }
        .eyebrow, .section-kicker {
            color: #5d6753; font: 700 .68rem/1.35 monospace;
            letter-spacing: .13em; text-transform: uppercase;
        }
        .hero-title {
            margin: .9rem 0 .75rem; color: var(--ink);
            font: 900 clamp(2.6rem, 5.2vw, 4.65rem)/.97 Arial, Helvetica, sans-serif;
            letter-spacing: -.075em;
        }
        .hero-title em {
            font-family: Georgia, serif; font-weight: 500;
            letter-spacing: -.07em; color: #667e35;
        }
        .hero-description {
            max-width: 31rem; color: #565b52;
            font: 400 1rem/1.65 Arial, Helvetica, sans-serif;
        }
        .hero-art {
            position: relative; min-height: 270px; margin: 2.6rem 0 1.8rem;
            overflow: hidden; border-radius: 12px; background: var(--acid);
            isolation: isolate;
        }
        .hero-art::before {
            content: ""; position: absolute; inset: 0; z-index: -1;
            background-image: linear-gradient(rgba(23,25,22,.08) 1px, transparent 1px),
                linear-gradient(90deg, rgba(23,25,22,.08) 1px, transparent 1px);
            background-size: 30px 30px;
        }
        .art-ring {
            position: absolute; width: 210px; height: 210px; border: 1px solid rgba(23,25,22,.35);
            border-radius: 50%; left: 50%; top: 52%; transform: translate(-50%,-50%);
        }
        .art-ring.inner { width: 150px; height: 150px; border-style: dashed; }
        .art-orb {
            position: absolute; display: grid; place-items: center; width: 88px; height: 88px;
            border: 1px solid var(--ink); border-radius: 50%; color: var(--ink);
            font: 800 .63rem/1.2 monospace; letter-spacing: .08em; text-align: center;
        }
        .art-orb.one { left: calc(50% - 104px); top: 38px; background: var(--violet); }
        .art-orb.two { left: calc(50% + 15px); bottom: 31px; background: var(--orange); }
        .art-plus {
            position: absolute; left: 50%; top: 50%; transform: translate(-50%,-50%) rotate(9deg);
            color: var(--ink); font: 400 2.6rem/1 Georgia, serif;
        }
        .art-caption, .art-index {
            position: absolute; color: var(--ink); font: 700 .58rem/1.2 monospace;
            letter-spacing: .12em; text-transform: uppercase;
        }
        .art-caption { left: 1rem; top: 1rem; max-width: 8rem; }
        .art-index { right: 1rem; bottom: 1rem; }
        .art-note {
            position: absolute; right: 1rem; top: 1rem; color: rgba(23,25,22,.72);
            font: 600 .56rem/1.5 monospace; letter-spacing: .06em; text-align: right;
        }
        .divider { height: 1px; margin: 1.2rem 0 1.6rem; background: var(--line); }
        .section-heading {
            display: flex; align-items: baseline; justify-content: space-between;
            gap: 1rem; margin-bottom: .15rem;
        }
        .section-title {
            margin: .15rem 0 .5rem; color: var(--ink);
            font: 800 1.6rem/1.1 Arial, sans-serif; letter-spacing: -.055em;
        }
        .section-aside {
            color: var(--muted); font: 500 .67rem/1.5 monospace; text-align: right;
        }
        [data-testid="stTextInput"] label, [data-testid="stSelectbox"] label {
            color: #41463d !important; font: 700 .66rem/1.3 monospace !important;
            letter-spacing: .1em; text-transform: uppercase;
        }
        [data-testid="stTextInput"] input {
            min-height: 3rem; border: 1px solid #c9c9bd; border-radius: 7px;
            background: #fffefa; color: var(--ink); font-size: .96rem;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: #687e36; box-shadow: 0 0 0 1px #687e36;
        }
        [data-testid="stCaptionContainer"] p {
            margin-top: -.15rem; color: #707469;
            font: 400 .72rem/1.45 Arial, sans-serif;
        }
        [data-testid="stSelectbox"] [data-baseweb="select"] > div {
            min-height: 2.85rem; border-color: #c9c9bd; border-radius: 7px;
            background: #fffefa;
        }
        [data-testid="stButton"] button {
            min-height: 2.8rem; border: 1px solid var(--ink); border-radius: 7px;
            background: transparent; color: var(--ink); font: 700 .68rem/1.2 monospace;
            letter-spacing: .08em; transition: transform .16s ease, box-shadow .16s ease;
        }
        [data-testid="stButton"] button:hover {
            border-color: var(--ink); background: #fffefa; color: var(--ink);
            box-shadow: 3px 3px 0 var(--ink); transform: translate(-2px,-2px);
        }
        [data-testid="stButton"] button[data-testid="stBaseButton-primary"] {
            min-height: 3rem; border: 1px solid var(--ink); border-radius: 7px;
            background: var(--ink); color: var(--acid);
            font: 800 .72rem/1.2 monospace; letter-spacing: .1em;
            transition: transform .16s ease, box-shadow .16s ease;
        }
        [data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover {
            border-color: var(--ink); background: #292d26; color: var(--acid);
            box-shadow: 4px 4px 0 var(--violet); transform: translate(-2px,-2px);
        }
        .download-card-link {
            display: flex; align-items: center; justify-content: center;
            min-height: 3rem; padding: .75rem; border: 1px solid var(--ink); border-radius: 7px;
            background: var(--ink); color: var(--acid);
            font: 800 .72rem/1.2 monospace; letter-spacing: .08em; text-align: center;
            text-decoration: none; transition: transform .16s ease, box-shadow .16s ease;
        }
        .download-card-link:hover, .download-card-link:focus-visible {
            background: #292d26; color: var(--acid); text-decoration: none;
            box-shadow: 4px 4px 0 var(--violet); transform: translate(-2px,-2px);
        }
        .download-card-link:focus-visible { outline: 2px solid #687e36; outline-offset: 3px; }
        .concept-card {
            position: relative; display: grid;
            grid-template-columns: minmax(0, 1.45fr) minmax(220px, .8fr);
            gap: clamp(1.25rem, 3vw, 2rem); overflow: hidden; margin: .65rem 0 1rem;
            padding: clamp(1.35rem, 3vw, 2.2rem); border: 1px solid var(--ink);
            border-radius: 12px;
            background: radial-gradient(ellipse at 100% 0, rgba(169,152,255,.15), transparent 36%), #fffefa;
        }
        .concept-card::after {
            content: ""; position: absolute; z-index: 0; width: 190px; height: 190px; right: -100px; top: -110px;
            border: 1px solid rgba(23,25,22,.12); border-radius: 50%;
            box-shadow: 0 0 0 18px rgba(23,25,22,.025), 0 0 0 38px rgba(23,25,22,.02);
        }
        .concept-main, .concept-panel { position: relative; z-index: 1; min-width: 0; }
        .concept-meta {
            display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
            gap: .5rem; color: #667e35; font: 700 .64rem/1.2 monospace;
            letter-spacing: .12em; text-transform: uppercase;
        }
        .concept-meta span:first-child { display: inline-flex; align-items: center; gap: .45rem; }
        .concept-meta span:first-child::before {
            content: ""; width: .45rem; height: .45rem; border: 1px solid var(--ink);
            border-radius: 50%; background: var(--acid);
        }
        .scope-badge {
            padding: .35rem .58rem; border: 1px solid #d5d6cb; border-radius: 99px;
            background: #fffefa; color: #42473e; font-size: .58rem;
        }
        .concept-title {
            position: relative; z-index: 1; margin: 1rem 0 .15rem; color: var(--ink);
            font: 900 clamp(2rem, 4.5vw, 3.55rem)/.98 Arial, sans-serif;
            letter-spacing: -.075em;
        }
        .concept-tagline {
            margin: .55rem 0 1.5rem; color: #5c6258;
            font: italic 1.1rem/1.4 Georgia, serif;
        }
        .concept-copy {
            max-width: 38rem; margin: 0; color: #343830;
            font: 400 .96rem/1.65 Arial, sans-serif;
        }
        .concept-panel {
            align-self: stretch; padding: 1rem; border: 1px solid #e0dfd6;
            border-radius: 9px; background: #f0efe7;
        }
        .concept-panel-kicker {
            margin-bottom: .75rem; color: #62675e;
            font: 700 .6rem/1.2 monospace; letter-spacing: .11em; text-transform: uppercase;
        }
        .recipe-ingredient {
            padding: .72rem .78rem; border: 1px solid #deded4;
            border-radius: 7px; background: #fffefa;
        }
        .recipe-label {
            display: block; color: #6b7f3b;
            font: 700 .58rem/1.2 monospace; letter-spacing: .1em; text-transform: uppercase;
        }
        .recipe-value {
            display: block; margin-top: .3rem; color: var(--ink);
            font: 700 .83rem/1.35 Arial, sans-serif; overflow-wrap: anywhere;
        }
        .recipe-plus {
            display: grid; place-items: center; width: 1.45rem; height: 1.45rem;
            margin: -.18rem auto; border: 1px solid var(--ink); border-radius: 50%;
            background: var(--acid); color: var(--ink); font: 700 .8rem/1 monospace;
        }
        .recipe-vibe {
            display: flex; align-items: center; justify-content: space-between; gap: .5rem;
            margin-top: .75rem; padding-top: .75rem; border-top: 1px solid #d6d5ca;
        }
        .recipe-vibe span:first-child {
            color: #62675e; font: 700 .58rem/1.2 monospace;
            letter-spacing: .1em; text-transform: uppercase;
        }
        .recipe-vibe span:last-child {
            color: var(--ink); font: 700 .7rem/1.2 Arial, sans-serif; text-align: right;
        }
        .mini-card {
            min-height: 158px; padding: 1rem 1.05rem;
            border: 1px solid var(--line); border-radius: 9px; background: #fffefa;
            transition: transform .16s ease, border-color .16s ease, box-shadow .16s ease;
        }
        .mini-card-top {
            display: flex; align-items: center; justify-content: space-between; gap: .6rem;
        }
        .mini-number {
            display: grid; place-items: center; width: 2rem; height: 2rem;
            border-radius: 50%; background: #edf2df; color: #617736;
            font: 800 .7rem/1 monospace;
        }
        .mini-kind {
            color: #6b7f3b; font: 700 .58rem/1.2 monospace;
            letter-spacing: .1em; text-transform: uppercase;
        }
        .mini-title {
            margin: 1rem 0 .42rem; color: var(--ink);
            font: 800 1.05rem/1.2 Arial, sans-serif; letter-spacing: -.035em;
        }
        .mini-copy { color: #5d6259; font: 400 .82rem/1.55 Arial, sans-serif; }
        @media (hover: hover) {
            .mini-card:hover {
                transform: translateY(-3px); border-color: #9db95c;
                box-shadow: 0 10px 24px rgba(23,25,22,.07);
            }
        }
        .feature-grid, .plan-grid, .demo-board {
            display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .7rem;
        }
        .plan-card {
            min-height: 170px; padding: 1rem 1.05rem;
            border: 1px solid var(--line); border-radius: 9px; background: #fffefa;
        }
        .plan-card-top, .demo-step-top {
            display: flex; align-items: center; justify-content: space-between; gap: .6rem;
        }
        .plan-number, .demo-index {
            display: grid; place-items: center; width: 2rem; height: 2rem;
            border-radius: 50%; background: var(--acid); color: var(--ink);
            font: 800 .7rem/1 monospace;
        }
        .plan-stage, .demo-stage {
            color: #6b7f3b; font: 700 .6rem/1.2 monospace;
            letter-spacing: .1em; text-transform: uppercase;
        }
        .plan-title {
            margin: 1rem 0 .35rem; color: var(--ink);
            font: 800 1rem/1.2 Arial, sans-serif; letter-spacing: -.03em;
        }
        .plan-copy { color: #62675e; font: 400 .8rem/1.5 Arial, sans-serif; }
        .demo-board {
            padding: 1rem; border-radius: 10px; background: var(--ink);
        }
        .demo-step {
            min-height: 132px; padding: .9rem;
            border: 1px solid rgba(255,255,255,.18); border-radius: 8px;
            background: rgba(255,255,255,.045);
        }
        .demo-stage { color: var(--acid); }
        .demo-copy {
            margin: .8rem 0 0; color: #f5f3ed;
            font: 400 .82rem/1.5 Arial, sans-serif;
        }
        .callout {
            padding: 1rem 1.15rem; border: 1px dashed #b6b7aa; border-radius: 8px;
            background: rgba(255,254,250,.45); color: #4a5045;
            font: 400 .8rem/1.55 Arial, sans-serif;
        }
        .callout strong {
            color: var(--ink); font: 700 .64rem/1.4 monospace;
            letter-spacing: .1em; text-transform: uppercase;
        }
        .footer-note {
            display: flex; justify-content: space-between; gap: 1rem;
            padding-top: 1.1rem; border-top: 1px solid var(--line);
            color: #6a6e65; font: 500 .62rem/1.5 monospace;
        }
        @media (max-width: 700px) {
            [data-testid="stMainBlockContainer"] { padding: 1.2rem 1rem 3rem; }
            .hero-copy { padding-top: 1.5rem; }
            .hero-art { min-height: 230px; margin-top: .3rem; }
            .top-stamp { font-size: .56rem; }
            .section-heading { align-items: flex-start; }
            .section-aside { max-width: 8rem; }
            .feature-grid, .plan-grid, .demo-board { grid-template-columns: 1fr; }
            .concept-card { grid-template-columns: 1fr; gap: 1.1rem; }
            .concept-panel { display: grid; grid-template-columns: minmax(0, 1fr) 1.45rem minmax(0, 1fr); gap: .45rem; }
            .concept-panel-kicker, .recipe-vibe { grid-column: 1 / -1; }
            .recipe-plus { align-self: center; margin: 0 auto; }
            .mini-card { min-height: 0; }
            .plan-card, .demo-step { min-height: 0; }
            .demo-board { padding: .7rem; }
            .footer-note { flex-direction: column; gap: .2rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_concept(concept: dict[str, Any]) -> None:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="section-heading">
            <div>
                <div class="section-kicker">THE COLLISION REPORT</div>
                <div class="section-title">Meet your new what-if.</div>
            </div>
            <div class="section-aside">A concept, a demo, a way in.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    features_html = "".join(
        f'<article class="mini-card"><div class="mini-card-top">'
        f'<span class="mini-number">{index:02d}</span><span class="mini-kind">CORE MOVE</span></div>'
        f'<h3 class="mini-title">{_escape(title)}</h3>'
        f'<p class="mini-copy">{_escape(description)}</p></article>'
        for index, (title, description) in enumerate(concept["features"], start=1)
    )
    plan_stages = ("FIRST SLICE", "ADD NEXT", "TEST IT")
    build_html = "".join(
        f'<article class="plan-card"><div class="plan-card-top">'
        f'<span class="plan-number">{index:02d}</span>'
        f'<span class="plan-stage">{plan_stages[index - 1]}</span></div>'
        f'<h3 class="plan-title">{_escape(title)}</h3>'
        f'<div class="plan-copy">{_escape(description)}</div></article>'
        for index, (title, description) in enumerate(concept["build"], start=1)
    )
    demo_stages = ("START", "TRY", "RESULT")
    demo_html = "".join(
        f'<article class="demo-step"><div class="demo-step-top">'
        f'<span class="demo-index">{index:02d}</span>'
        f'<span class="demo-stage">{demo_stages[index - 1]}</span></div>'
        f'<div class="demo-copy">{_escape(step)}</div></article>'
        for index, step in enumerate(concept["demo"], start=1)
    )

    st.markdown(
        f"""
        <article class="concept-card">
            <div class="concept-main">
                <div class="concept-meta">
                    <span>FUSION / {concept["id"]}</span>
                    <span class="scope-badge">{_escape(concept["scope"])}</span>
                </div>
                <h2 class="concept-title">{_escape(concept["name"])}</h2>
                <p class="concept-tagline">{_escape(concept["tagline"])}</p>
                <p class="concept-copy">{_escape(concept["shape"])}</p>
            </div>
            <aside class="concept-panel" aria-label="Idea ingredients">
                <div class="concept-panel-kicker">Your ingredients</div>
                <div class="recipe-ingredient">
                    <span class="recipe-label">Your spark</span>
                    <span class="recipe-value">{_escape(concept["spark"])}</span>
                </div>
                <div class="recipe-plus" aria-hidden="true">+</div>
                <div class="recipe-ingredient">
                    <span class="recipe-label">Everyday friction</span>
                    <span class="recipe-value">{_escape(concept["friction"])}</span>
                </div>
                <div class="recipe-vibe">
                    <span>Design vibe</span>
                    <span>{_escape(concept["vibe"])}</span>
                </div>
            </div>
        </article>
        <div class="section-kicker" style="margin:1.55rem 0 .7rem">THREE USEFUL MOVES</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="feature-grid">{features_html}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="section-heading" style="margin-top:2rem">
            <div>
                <div class="section-kicker">FIRST BUILD / {_escape(concept["scope"])}</div>
                <h2 class="section-title">Your first build, in three steps.</h2>
            </div>
            <div class="section-aside">A small version<br>you can test.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="plan-grid">{build_html}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="section-heading" style="margin-top:2rem">
            <div>
                <div class="section-kicker">SHOW THE IDEA</div>
                <h2 class="section-title">A 30-second walkthrough.</h2>
            </div>
            <div class="section-aside">START&nbsp; → &nbsp;TRY&nbsp; → &nbsp;RESULT</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="demo-board">{demo_html}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="callout" style="margin-top:1rem"><strong>Design instinct /</strong> &nbsp;{_escape(concept["vibe_note"])}</div>',
        unsafe_allow_html=True,
    )
    blueprint = blueprint_markdown(concept)
    col_copy, col_download = st.columns([1.7, 1], vertical_alignment="center")
    with col_copy:
        st.markdown(
            '<div class="section-aside" style="text-align:left">Take the idea out of the studio and into your next build.</div>',
            unsafe_allow_html=True,
        )
    with col_download:
        safe_name = re.sub(r"[^a-z0-9]+", "-", concept["name"].lower()).strip("-")
        st.markdown(
            _markdown_download_link(
                blueprint,
                f"{safe_name or 'fusion'}-build-card.md",
            ),
            unsafe_allow_html=True,
        )
    with st.expander("Preview or copy the Markdown card"):
        st.code(blueprint, language="markdown")


def run() -> None:
    st.set_page_config(
        page_title="Mixlab — Idea Collision Studio",
        page_icon="✳",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    _styles()

    st.markdown(
        """
        <div class="brand-row">
            <div class="brand-lockup">
                <div class="brand-mark">+</div>
                <div>
                    <div class="brand-name">MIXLAB</div>
                    <div class="brand-sub">Idea collision studio</div>
                </div>
            </div>
            <div class="top-stamp">OPEN STUDIO&nbsp; / &nbsp;NO. 001<br>MAKE A GOOD WHAT-IF</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    hero_left, hero_right = st.columns([1.15, 0.85], gap="large", vertical_alignment="center")
    with hero_left:
        st.markdown(
            """
            <div class="hero-copy">
                <div class="eyebrow">A LITTLE CREATIVE FRICTION, PLEASE</div>
                <h1 class="hero-title">Two things.<br>One <em>new thing.</em></h1>
                <div class="hero-description">
                    Bring one thing you love and one everyday snag.
                    Mix them into a small, strange, surprisingly buildable idea.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hero_right:
        st.markdown(
            """
            <div class="hero-art">
                <div class="art-caption">The good stuff<br>happens between.</div>
                <div class="art-note">NO BAD IDEAS.<br>JUST UNEXPECTED<br>PAIRINGS.</div>
                <div class="art-ring"></div><div class="art-ring inner"></div>
                <div class="art-orb one">A THING<br>YOU LOVE</div>
                <div class="art-orb two">A THING<br>TO FIX</div>
                <div class="art-plus">+</div>
                <div class="art-index">MIX / 001</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="divider"></div>
        <div class="section-heading">
            <div>
                <div class="section-kicker">STEP 01 / BRING YOUR INGREDIENTS</div>
                <div class="section-title">Start with a good mismatch.</div>
            </div>
            <div class="section-aside">No perfect answers.<br>That is the whole point.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ingredient_left, ingredient_right = st.columns(2, gap="large")
    with ingredient_left:
        spark = st.text_input(
            "01 / YOUR SPARK",
            value=DEFAULT_SPARK,
            placeholder="e.g. tiny rituals",
            key="spark_input",
        )
        st.caption("A hobby, tiny joy, or thing you keep coming back to.")
    with ingredient_right:
        friction = st.text_input(
            "02 / YOUR EVERYDAY SNAG",
            value=DEFAULT_FRICTION,
            placeholder="e.g. lonely commutes",
            key="friction_input",
        )
        st.caption("A small everyday problem you'd like to make easier.")

    option_left, option_middle, option_right = st.columns([1, 1, 1.15], gap="large")
    with option_left:
        vibe = st.selectbox("THE VIBE", VIBES, index=0, key="vibe_input")
    with option_middle:
        scope = st.selectbox("BUILD APPETITE", SCOPES, index=0, key="scope_input")
    with option_right:
        st.markdown("<div style='height:1.65rem'></div>", unsafe_allow_html=True)
        submitted = st.button(
            "MIX THE IDEAS  ↗",
            type="primary",
            use_container_width=True,
            key="mix_ideas",
        )

    if submitted:
        try:
            st.session_state["concept"] = make_concept(spark, friction, vibe, scope)
        except ValueError as error:
            st.error(str(error))

    concept = st.session_state.get("concept")
    if concept is None:
        concept = make_concept(DEFAULT_SPARK, DEFAULT_FRICTION)
    _render_concept(concept)

    st.markdown(
        """
        <div class="divider" style="margin-top:2rem"></div>
        <div class="footer-note">
            <span>MADE FOR PEOPLE WHO LIKE A GOOD MISMATCH.</span>
            <span>LOCAL RECIPE ENGINE &nbsp;·&nbsp; NO ACCOUNT OR API KEY</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    run()
