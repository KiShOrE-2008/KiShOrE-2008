#!/usr/bin/env python3
"""Writes README.md, chain.json and the header, chain and button images from the resume data below.

Edit ENTRIES (or the other lists) and run:  python3 scripts/build_resume.py
"""
import hashlib
import json
import math
import random

from theme import (ACCENT, ACCENT_TEXT, ASSETS, BAND, BAND_CARD, BAND_RULE, GLOW, INK, LIGHT, LIGHT_MUTED,
                   MUTED, PANEL, PAPER, ROOT, RULE, esc, panel, svg)

GITHUB = "KiShOrE-2008"
GENESIS = "0" * 64

ENTRIES = [
    {"kind": "education", "when": "Sep 2025 – Aug 2029", "short": "Sep 2025",
     "title": "B.Tech Information Technology", "tag_title": "B.Tech IT",
     "org": "Chennai Institute of Technology", "tag_org": "Chennai Inst. of Technology",
     "notes": ["CGPA 7.4/10"]},
    {"kind": "experience", "when": "Jan 2026 – Mar 2026", "short": "Jan 2026",
     "title": "Ethical Hacking Intern", "tag_title": "Ethical Hacking Intern",
     "org": "EduSkills Academy (AICTE Virtual Internship), remote", "tag_org": "EduSkills Academy",
     "notes": ["Performed basic vulnerability assessment and web application penetration testing using Kali Linux and security testing tools.",
               "Studied social engineering, malware analysis, network security and common web application vulnerabilities.",
               "Completed a 10-week program and a cybersecurity capstone project."]},
    {"kind": "experience", "when": "Jun 2026", "short": "Jun 2026",
     "title": "Cyber Security Intern", "tag_title": "Cyber Security Intern",
     "org": "Amroha Police Cyber Security Internship Program (APCSIP-2026), Moradabad", "tag_org": "Amroha Police APCSIP-2026",
     "notes": ["Studied OSINT, digital and mobile forensics, Android malware, threat intelligence, MITRE ATT&CK and cyber law in sessions led by law-enforcement and industry experts.",
               "Gained exposure to forensic tools including FTK, Oxygen Forensics, Magnet Axiom and Belkasoft.",
               "Examined cybercrime cases involving UPI fraud, mule accounts and SIM-swap attacks."]},
    {"kind": "project", "when": "Jul 2026 – Sep 2026", "short": "Jul 2026", "repo": "Netscope",
     "title": "NetScope: network discovery and monitoring", "tag_title": "NetScope", "line": "Finds the devices on a network and alerts when one goes quiet",
     "org": "Java 21, Spring Boot, PostgreSQL, React, WebSockets, Docker", "tag_org": "Network monitoring platform",
     "notes": ["Built a monitoring platform with ICMP and TCP subnet discovery, Nmap scanning, SNMP metrics, automated alerts and live WebSocket updates.",
               "Discovered 22 devices on a /24 test network, with 20 online and 12 reporting SNMP data.",
               "Containerized the application with Docker and tested REST APIs with JUnit and Mockito."]},
    {"kind": "project", "when": "Aug 2026", "short": "Aug 2026", "repo": "Tracex",
     "title": "Tracex: digital forensics workspace (hackathon, team of 3)", "tag_title": "Tracex", "line": "Links suspects, numbers, accounts and places for investigators (hackathon, team of 3)",
     "org": "React, TypeScript, Leaflet", "tag_org": "Digital forensics workspace",
     "notes": ["Built a prototype that links suspects, phone numbers, accounts and locations using entity graphs, geospatial mapping and timelines.",
               "Added SHA-256 evidence hashing and a hash-chained audit log to support chain of custody."]},
    {"kind": "project", "when": "Sep 2026 – Oct 2026", "short": "Sep 2026", "repo": "iDAM",
     "title": "iDAM: parking marketplace (web and Android)", "tag_title": "iDAM", "line": "Book parking in someone's unused driveway, on the web and Android",
     "org": "React, TypeScript, Capacitor, Supabase, PostgreSQL, Razorpay", "tag_org": "Parking marketplace",
     "notes": ["Built a two-sided parking marketplace with map search, time-slot booking, online payments and QR passes, shipped as a website and an Android app from one React codebase.",
               "Secured bookings, payments and payouts with row-level security and server-side functions, giving clients no write access to those tables.",
               "Implemented owner payouts through Razorpay Route, held for 24 hours after each booking ends."]},
    {"kind": "project", "when": "Oct 2026", "short": "Oct 2026", "repo": "Netguard-NOC",
     "title": "Netguard NOC: network failure prediction", "tag_title": "Netguard NOC", "line": "Predicts which router or switch will fail in the next 12 hours",
     "org": "Python, scikit-learn, SQLite, REST APIs", "tag_org": "Failure prediction pipeline",
     "notes": ["Developed a machine learning pipeline that predicts router and switch failures 12 hours ahead using telemetry and traffic metrics.",
               "Prevented target leakage with per-device 60/20/20 time-based splits and a 12-step purge at each boundary."]},
    {"kind": "project", "when": "Nov 2026 – present", "short": "Nov 2026", "url": "https://ethunaivan.in",
     "title": "e-Thunaivan: application tracking for e-service shops", "tag_title": "e-Thunaivan", "line": "Helps e-service shops track their customers' government applications. Live, source on request",
     "org": "React, Node.js, PostgreSQL, AWS, Android", "tag_org": "Live at ethunaivan.in",
     "notes": ["Built a live web platform and Android app, in Tamil and English, that helps e-service shops track the government applications they file for customers.",
               "Checks application status on TNeDistrict, reads updates from the shop's mailbox over IMAP and sends WhatsApp and SMS reminders.",
               "Encrypts Aadhaar numbers and backups, keeps each shop's data separate and reads uploaded files in the browser.",
               "Live since December 2026, in a trial with 5 shops. Source code available on request."]},
]

MORE = [
    ("RiskGuard AI", "RiskGuard", "Payment-fraud scoring with XGBoost, Isolation Forest and a device and IP graph (Razorpay hackathon)"),
    ("GitQuest", "GitQuest", "Learn Git through story missions with a live commit graph"),
    ("Password Checker", "Password_Checker", "Entropy, pattern detection and crack-time estimates in Python"),
]

SKILLS = [
    ("Build", "Java, Spring Boot, Python, FastAPI, TypeScript, React, Node.js, PostgreSQL, Supabase, Android (Capacitor)"),
    ("Security and networking", "Kali Linux, Burp Suite, Wireshark, Nmap, SNMP, TCP/IP, JWT, RBAC, OSINT, FTK, Magnet Axiom"),
    ("Tools", "Git, Docker, Linux, Maven, Vercel"),
]

HIGHLIGHTS = [
    "255 LeetCode problems solved, contest rating 1551",
    "Top 20 in the CyberStrike’26 CTF, Top 60 in Into The Void",
    "Cisco Python Essentials 1 and 2, Introduction to Cybersecurity",
]


def canonical(e):
    return "\n".join([e["when"], e["title"], e["org"], *e["notes"]])


def seal(entries):
    prev, chain = GENESIS, []
    for e in entries:
        text = canonical(e)
        digest = hashlib.sha256(f"{prev}\n{text}".encode()).hexdigest()
        chain.append({"text": text, "prev": prev, "hash": digest})
        prev = digest
    return chain


# ---------- Header: an oscilloscope with one moving trace per area ----------

def _noise():
    rng = random.Random(8)  # Fixed, so rebuilding gives the same picture.
    return [rng.uniform(-1, 1) for _ in range(400)]


NOISE = _noise()


def _bursts(p):
    gate = 1 if p < .55 else .06
    return gate * math.tanh(9 * math.sin(p * 20 * math.pi))


def _anomaly(p):
    spike = math.exp(-((p - .5) ** 2) / .0007) * math.sin(p * 230)
    return .17 * NOISE[int(p * 400) % 400] + .95 * spike


# (label, wave shape over one repeat 0-1, repeat length in px, seconds per repeat). Same shapes as the site.
CHANNELS = [
    ("Full-stack web", lambda p: math.tanh(7 * math.sin(2 * math.pi * p)), 190, 7),
    ("App development", lambda p: 2 / math.pi * math.asin(math.sin(2 * math.pi * p)), 150, 9),
    ("Networking", _bursts, 420, 11),
    ("Cybersecurity", _anomaly, 900, 16),
]
SWEEP = 12  # Seconds for the highlight to walk through every channel.


def scope(x, y, w, h, font):
    """The screen: a grid, and one trace per channel sliding sideways by exactly one repeat, so it loops."""
    lane = h / len(CHANNELS)
    grid = "".join(f"M{x + w * i / 12:.1f} {y}v{h}" for i in range(1, 12)) + "".join(f"M{x} {y + h * i / 8:.1f}h{w}" for i in range(1, 8))
    out = [f'<clipPath id="screen"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PANEL}"/>',
           f'<path d="{grid}" stroke="{INK}" stroke-opacity=".07"/>', '<g clip-path="url(#screen)" fill="none" stroke-linejoin="round">']
    # The shared rule comes first: its `animation` shorthand would reset each trace's own delay.
    tags, css = [], f""".t{{stroke:{INK};stroke-opacity:.34;stroke-width:1.6;animation:lit {SWEEP}s linear infinite}}
@keyframes lit{{0%,24%{{stroke:{ACCENT};stroke-opacity:1;stroke-width:2.4}}25%,99.9%{{stroke:{INK};stroke-opacity:.34;stroke-width:1.6}}}}
"""
    for i, (name, fn, period, seconds) in enumerate(CHANNELS):
        mid, amp = y + lane * (i + .5), lane * .3
        step, n = 3, int((w + period) / 3) + 2
        pts = " ".join(f"{x - period + k * step},{mid - amp * fn((k * step / period) % 1):.1f}" for k in range(n))
        out.append(f'<g class="w w{i}"><polyline points="{pts}" class="t t{i}"/></g>')
        css += (f".w{i}{{animation:s{i} {seconds}s linear infinite}}@keyframes s{i}{{to{{transform:translateX({period}px)}}}}\n"
                f".t{i}{{animation-delay:{i * SWEEP / len(CHANNELS) - SWEEP}s}}\n")
        label = f"CH{i + 1} {name}"
        tw = len(label) * font * .6 + 16
        tags.append(f'<rect x="{x + 8}" y="{mid - lane * .5 + 6:.1f}" width="{tw:.0f}" height="{font + 10}" fill="{PANEL}" fill-opacity=".9"/>'
                    f'<text x="{x + 16}" y="{mid - lane * .5 + font + 7:.1f}" font-size="{font}"><tspan class="m">CH{i + 1}</tspan>'
                    f'<tspan style="fill:{MUTED}"> {name}</tspan></text>')
    out.append("</g>" + "".join(tags) + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}"/>')
    css += f""".dot{{animation:blink 1.6s steps(1) infinite}}@keyframes blink{{50%{{opacity:.25}}}}
@media (prefers-reduced-motion:reduce){{.w,.t,.dot{{animation:none}}.t3{{stroke:{ACCENT};stroke-opacity:1;stroke-width:2.4}}}}
"""
    return "".join(out), css


HERO_LABEL = ("Kishore K V, B.Tech IT student in Chennai, open to internships. An oscilloscope screen shows four moving traces: "
              + ", ".join(c[0] for c in CHANNELS) + ".")


def hero():
    screen, css = scope(40, 226, 880, 214, 16)
    body = f"""{panel(960, 484)}
<text x="40" y="48" font-size="17" style="fill:{MUTED}">CHENNAI, INDIA</text>
<text x="218" y="48" font-size="17" style="fill:{MUTED}">B.TECH IT · CHENNAI INSTITUTE OF TECHNOLOGY</text>
<circle class="dot" cx="703" cy="42.5" r="5.5" fill="{ACCENT}"/>
<text x="920" y="48" font-size="17" class="m" text-anchor="end" style="fill:{ACCENT_TEXT}">OPEN TO INTERNSHIPS</text>
<text x="35" y="184" class="c" font-size="152" letter-spacing="-4">KISHORE</text>
<text x="918" y="184" class="c" font-size="152" letter-spacing="-4" text-anchor="end">K <tspan style="fill:{ACCENT}">V</tspan></text>
<text x="40" y="214" font-size="13" style="fill:{MUTED}">KKV · {len(CHANNELS)} CH</text>
<text x="920" y="214" font-size="13" text-anchor="end" style="fill:{MUTED}">TRIG AUTO</text>
{screen}
<text x="40" y="465" font-size="16" style="fill:{MUTED}">NOW BUILDING <tspan class="m" style="fill:{INK}">e-Thunaivan</tspan></text>
<text x="920" y="465" font-size="16" text-anchor="end" style="fill:{MUTED}">ethunaivan.in</text>"""
    return svg(960, 484, body, HERO_LABEL, css)


def hero_phone():
    screen, css = scope(22, 246, 436, 248, 17)
    body = f"""{panel(480, 548)}
<text x="22" y="42" font-size="18" style="fill:{MUTED}">B.TECH IT · CHENNAI, INDIA</text>
<circle class="dot" cx="28" cy="66" r="5.5" fill="{ACCENT}"/>
<text x="42" y="72" font-size="18" class="m" style="fill:{ACCENT_TEXT}">OPEN TO INTERNSHIPS</text>
<text x="19" y="160" class="c" font-size="100" letter-spacing="-3">KISHORE</text>
<text x="457" y="234" class="c" font-size="100" letter-spacing="-3" text-anchor="end">K <tspan style="fill:{ACCENT}">V</tspan></text>
{screen}
<text x="22" y="526" font-size="18" style="fill:{MUTED}">NOW BUILDING <tspan class="m" style="fill:{INK}">e-Thunaivan</tspan></text>"""
    return svg(480, 548, body, HERO_LABEL, css)


# ---------- Hash chain: entries as nodes on one signal path ----------

def _pulse(seconds):
    return f""".pulse{{stroke-dasharray:3 97;animation:run {seconds}s linear infinite}}@keyframes run{{from{{stroke-dashoffset:3}}to{{stroke-dashoffset:-97}}}}
@media (prefers-reduced-motion:reduce){{.pulse{{animation:none;stroke:none}}}}
"""


def _path(points):
    d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in points)
    return (f'<path d="{d}" fill="none" stroke="{BAND_RULE}" stroke-width="3"/>'
            f'<path class="pulse" pathLength="100" d="{d}" fill="none" stroke="{GLOW}" stroke-width="4" stroke-linecap="round"/>')


def chain_svg(chain):
    tw, th, gx, gy = 272, 148, 32, 34
    slots = len(ENTRIES) + (1 if len(ENTRIES) % 3 else 0)  # A free cell on the last row becomes "what's next".
    xs = [40 + k * (tw + gx) for k in range(3)]
    pos = [(xs[2 - i % 3 if (i // 3) % 2 else i % 3], 82 + (i // 3) * (th + gy)) for i in range(slots)]
    height = pos[-1][1] + th + 34
    out = [panel(960, height, BAND, BAND_RULE),
           f'<text x="40" y="50" class="c" font-size="28" style="fill:{LIGHT}">Career log</text>',
           f'<text x="920" y="49" font-size="15" text-anchor="end" style="fill:{LIGHT_MUTED}">SHA-256 · {len(ENTRIES)} entries</text>',
           _path([(x + tw / 2, y + th / 2) for x, y in pos])]
    for i, ((x, y), e, c) in enumerate(zip(pos, ENTRIES, chain)):
        title = e["tag_title"]
        out.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="4" fill="{BAND_CARD}" stroke="{BAND_RULE}"/>'
                   f'<text x="{x+18}" y="{y+30}" font-size="14" class="m" style="fill:{GLOW}">{i+1:02}</text>'
                   f'<text x="{x+tw-18}" y="{y+30}" font-size="14" text-anchor="end" style="fill:{LIGHT_MUTED}">{esc(e["short"])}</text>'
                   f'<text x="{x+18}" y="{y+64}" class="c" font-size="23" style="fill:{LIGHT}">{esc(title)}</text>'
                   f'<text x="{x+18}" y="{y+88}" font-size="14" style="fill:{LIGHT_MUTED}">{esc(e["tag_org"])}</text>'
                   f'<path d="M{x+18} {y+104}h{tw-36}" stroke="{BAND_RULE}"/>'
                   f'<text x="{x+18}" y="{y+128}" font-size="14" style="fill:{LIGHT_MUTED}">hash <tspan style="fill:{GLOW}">{c["hash"][:12]}</tspan></text>')
    if slots > len(ENTRIES):
        x, y = pos[-1]
        out.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="4" fill="{BAND}" stroke="{GLOW}" stroke-dasharray="6 5"/>'
                   f'<text x="{x+18}" y="{y+30}" font-size="14" class="m" style="fill:{GLOW}">{slots:02}</text>'
                   f'<text x="{x+tw-18}" y="{y+30}" font-size="14" text-anchor="end" style="fill:{LIGHT_MUTED}">Next</text>'
                   f'<text x="{x+18}" y="{y+64}" class="c" font-size="23" style="fill:{LIGHT}">Your team?</text>'
                   f'<text x="{x+18}" y="{y+88}" font-size="14" style="fill:{LIGHT_MUTED}">Open to internships</text>')
    return svg(960, height, "".join(out), _chain_label(), _pulse(14))


def chain_phone(chain):
    row, top = 96, 74
    height = top + row * len(ENTRIES) + 14
    out = [panel(480, height, BAND, BAND_RULE),
           f'<text x="22" y="46" class="c" font-size="30" style="fill:{LIGHT}">Career log</text>',
           f'<text x="458" y="45" font-size="17" text-anchor="end" style="fill:{LIGHT_MUTED}">SHA-256</text>',
           _path([(34, top + 22), (34, top + row * (len(ENTRIES) - 1) + 22)])]
    for i, (e, c) in enumerate(zip(ENTRIES, chain)):
        y = top + i * row
        out.append(f'<circle cx="34" cy="{y+22}" r="7" fill="{BAND}" stroke="{GLOW}" stroke-width="3"/>'
                   f'<text x="62" y="{y+30}" class="c" font-size="26" style="fill:{LIGHT}">{esc(e["tag_title"])}</text>'
                   f'<text x="458" y="{y+29}" font-size="17" text-anchor="end" style="fill:{LIGHT_MUTED}">{esc(e["short"])}</text>'
                   f'<text x="62" y="{y+54}" font-size="17" style="fill:{LIGHT_MUTED}">{esc(e["tag_org"])}</text>'
                   f'<text x="62" y="{y+77}" font-size="17" style="fill:{GLOW}">{c["hash"][:12]}</text>')
    return svg(480, height, "".join(out), _chain_label(), _pulse(10))


def _chain_label():
    return f'{len(ENTRIES)} career entries from {ENTRIES[0]["short"]} to {ENTRIES[-1]["short"]} linked as a SHA-256 hash chain.'


# ---------- Buttons ----------

BUTTONS = [
    ("Portfolio", "https://kishore-kv-portfolio.vercel.app"),
    ("LinkedIn", "https://www.linkedin.com/in/kishore-k-v-090491349/"),
    ("LeetCode", "https://leetcode.com/u/Kishore2008/"),
    ("Email", "mailto:kv.kishorevijay@gmail.com"),
]


def button(text, solid):
    w = round(len(text) * 9.3 + 56)
    fill, ink, edge = (ACCENT_TEXT, "#FFFFFF", ACCENT_TEXT) if solid else (PAPER, INK, INK)
    body = (f'<rect x=".75" y=".75" width="{w-1.5}" height="36.5" rx="2" fill="{fill}" stroke="{edge}" stroke-width="1.5"/>'
            f'<text x="16" y="24.5" font-size="14" letter-spacing=".9" class="m" style="fill:{ink}">{text.upper()}</text>'
            f'<text x="{w-14}" y="24.5" font-size="14" text-anchor="end" class="m" style="fill:{"#FFFFFF" if solid else ACCENT}">↗</text>')
    return svg(w, 38, body, text, fonts=["MonoM"])


def picture(name, alt):
    """The wide image on computers, and a taller one with bigger text on phones.

    The wide one is the <source>, so if GitHub ever ignores `media`, everyone gets the wide image.
    """
    return (f'<picture><source media="(min-width: 601px)" srcset="assets/{name}.svg"/>'
            f'<img src="assets/{name}-phone.svg" width="100%" alt="{alt}"/></picture>')


def readme(chain):
    projects = [e for e in reversed(ENTRIES) if e["kind"] == "project"]
    jobs = [e for e in ENTRIES if e["kind"] == "experience"]

    def link(e):
        url = e.get("url") or f'https://github.com/{GITHUB}/{e["repo"]}'
        return f'[{e["tag_title"]}]({url})'

    md = [
        picture("hero", "Kishore K V: B.Tech IT student in Chennai, building e-Thunaivan. Open to internships."),
        "",
        '<p align="center">',
        *(f'<a href="{url}"><img src="assets/buttons/{name.lower()}.svg" height="38" alt="{name}"/></a>' for name, url in BUTTONS),
        "</p>",
        "",
        "I build full-stack web and Android apps, network monitoring tools and security software, "
        "and I'm looking for software, networking or cybersecurity internships.",
        "",
        "## Projects",
        "",
    ]
    for e in projects:
        md += [f'**{link(e)}**: {e["line"]}  ', " ".join(f"`{t}`" for t in e["org"].split(", ")), ""]
    md += ["Also: " + " · ".join(f"[{name}](https://github.com/{GITHUB}/{repo})" for name, repo, _ in MORE), ""]
    md += ["## Experience", ""]
    md += [f'- **{e["title"]}**, {e["tag_org"]}, {e["when"]}' for e in reversed(jobs)]
    md += [
        "",
        "## Career, as a hash chain",
        "",
        picture("chain", f'{len(ENTRIES)} career entries linked as a SHA-256 hash chain, from {ENTRIES[0]["tag_title"]} in {ENTRIES[0]["short"]} to {ENTRIES[-1]["tag_title"]} in {ENTRIES[-1]["short"]}.'),
        "",
        "Like Tracex's audit log, each entry seals the hash of the one before it. Check it with `python3 scripts/verify_chain.py`.",
        "",
        "## GitHub",
        "",
        # Fixed widths: side by side on a computer, one above the other on a phone.
        '<p align="center">',
        '<img src="assets/stats/streak.svg" width="415" alt="Contribution streaks"/>',
        '<img src="assets/stats/languages.svg" width="415" alt="Most used languages"/>',
        "</p>",
        "",
        '<img src="assets/stats/heatmap.svg" width="100%" alt="Contribution heatmap for the last year"/>',
        "",
        "## Skills",
        "",
    ]
    md += [f"**{a}:** {b}  " for a, b in SKILLS]
    md += ["", "## Highlights", ""] + [f"- {h}" for h in HIGHLIGHTS] + [""]
    return "\n".join(md)


def main():
    chain = seal(ENTRIES)
    (ASSETS / "buttons").mkdir(parents=True, exist_ok=True)
    images = {"hero": hero(), "hero-phone": hero_phone(), "chain": chain_svg(chain), "chain-phone": chain_phone(chain)}
    images |= {f"buttons/{name.lower()}": button(name, i == 0) for i, (name, _) in enumerate(BUTTONS)}
    for name, content in images.items():
        (ASSETS / f"{name}.svg").write_text(content)
    (ROOT / "chain.json").write_text(json.dumps(chain, indent=2, ensure_ascii=False) + "\n")
    (ROOT / "README.md").write_text(readme(chain))


if __name__ == "__main__":
    main()
