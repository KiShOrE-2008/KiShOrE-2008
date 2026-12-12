#!/usr/bin/env python3
"""Writes README.md, assets/hero.svg, assets/chain.svg and chain.json from the resume data below.

Edit ENTRIES (or the other lists) and run:  python3 scripts/build_resume.py
"""
import base64
import hashlib
import json

from theme import ASSETS, EDGE, INK, KRAFT, MANILA, PAPER, ACCENT, ROOT, esc, svg, tag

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


def hero():
    photo = base64.b64encode((ROOT / "scripts" / "photo.jpg").read_bytes()).decode()
    rows = [("Based in", "Chennai, Tamil Nadu, India"),
            ("Studying", "B.Tech IT, Chennai Institute of Technology"),
            ("Building", "e-Thunaivan, live at ethunaivan.in")]
    typed = "".join(
        f'<text x="72" y="{258 + i * 31}" font-size="18.5" opacity=".72">{a}</text>'
        f'<text x="176" y="{258 + i * 31}" font-size="18.5">{esc(b)}</text>'
        f'<path d="M172 {265 + i * 31}H660" stroke="{INK}" stroke-opacity=".3" stroke-dasharray="2 4"/>'
        for i, (a, b) in enumerate(rows))
    body = f"""
<path d="M18 62q0-10 10-10h14l14-38q3-8 12-8h262q9 0 12 8l14 38h586q10 0 10 10v346q0 10-10 10H28q-10 0-10-10Z" fill="{EDGE}"/>
<text x="74" y="40" class="st" font-size="23">File no. KV-2008</text>
<rect x="18" y="60" width="924" height="358" rx="10" fill="{MANILA}" filter="url(#grain)"/>
<g transform="rotate(-.5 480 240)">
<rect x="44" y="82" width="872" height="316" fill="#00000022" transform="translate(3 4)"/>
<rect x="44" y="82" width="872" height="316" fill="{PAPER}" filter="url(#grain)"/>
<text x="70" y="136" font-size="19" opacity=".72">Examiner of record</text>
<text x="68" y="222" class="st" font-size="88" letter-spacing="1">KISHORE K V</text>
{typed}
</g>
<g transform="rotate(3 800 210)">
<rect x="700" y="52" width="208" height="266" fill="#00000030" transform="translate(4 5)"/>
<rect x="700" y="52" width="208" height="266" fill="#FFFDF6"/>
<image x="712" y="64" width="184" height="236" preserveAspectRatio="xMidYMin slice" href="data:image/jpeg;base64,{photo}"/>
</g>
<path d="M758 92V30a13 13 0 0 1 26 0v74a8 8 0 0 1-16 0V40" fill="none" stroke="#68717F" stroke-width="3.5" stroke-linecap="round"/>
<g transform="translate(590 364) rotate(-3) scale(.86)"><g class="stamp">
<rect x="-188" y="-29" width="376" height="58" rx="5" fill="none" stroke="{ACCENT}" stroke-width="4"/>
<rect x="-182" y="-23" width="364" height="46" rx="3" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>
<text class="st" y="11" font-size="31" text-anchor="middle" letter-spacing="1" style="fill:{ACCENT}">OPEN TO INTERNSHIPS</text>
</g></g>"""
    css = """.stamp{transform-box:fill-box;transform-origin:center;opacity:.9;animation:thump .32s cubic-bezier(.3,1.4,.6,1) .5s backwards}
@keyframes thump{from{opacity:0;transform:scale(1.7)}}
@media (prefers-reduced-motion:reduce){.stamp{animation:none}}"""
    label = ("Case-file style header for Kishore K V, B.Tech IT student in Chennai, with a clipped photo "
             "and an orange stamp reading open to internships.")
    return svg(960, 424, body, label, css)


def chain_svg(chain):
    tw, th, gap = 280, 176, 34
    xs = [24, 24 + tw + gap, 24 + 2 * (tw + gap)]
    pos = [(xs[2 - i % 3 if (i // 3) % 2 else i % 3], 66 + (i // 3) * (th + gap)) for i in range(len(ENTRIES))]
    rows = (len(ENTRIES) + 2) // 3
    height = 66 + rows * th + (rows - 1) * gap + 24
    out = [f'<rect width="960" height="{height}" rx="10" fill="{KRAFT}" filter="url(#grain)"/>',
           f'<text x="26" y="44" class="st" font-size="27" style="fill:{PAPER}">Chain of custody</text>',
           f'<text x="934" y="43" font-size="17" text-anchor="end" style="fill:{PAPER}">Each entry seals the hash of the one before it</text>']

    def link(cx, cy, vertical=False):
        r = 90 if vertical else 0
        return (f'<g transform="translate({cx} {cy}) rotate({r})" fill="none" stroke-width="4">'
                f'<rect x="-17" y="-7" width="21" height="14" rx="7" stroke="{PAPER}"/>'
                f'<rect x="-4" y="-7" width="21" height="14" rx="7" stroke="{ACCENT}"/></g>')

    for i, ((x, y), e, c) in enumerate(zip(pos, ENTRIES, chain)):
        t = x + 50
        out.append(tag(x, y, tw, th))
        out.append(f'<text x="{t}" y="{y+30}" font-size="16">Entry {i+1}, {esc(e["short"])}</text>'
                   f'<text x="{t}" y="{y+66}" class="st" font-size="{25 if len(e["tag_title"])<19 else 19.5}">{esc(e["tag_title"])}</text>'
                   f'<text x="{t}" y="{y+92}" font-size="{15 if len(e["tag_org"])<24 else 13.5}">{esc(e["tag_org"])}</text>'
                   f'<path d="M{t} {y+106}H{x+tw-14}" stroke="{INK}" stroke-opacity=".35" stroke-dasharray="2 4"/>'
                   f'<text x="{t}" y="{y+130}" font-size="16" opacity=".78">prev {c["prev"][:12]}</text>'
                   f'<text x="{t}" y="{y+154}" font-size="16" style="fill:{ACCENT}">hash {c["hash"][:12]}</text>')
    for i in range(len(ENTRIES) - 1):
        (ax, ay), (bx, by) = pos[i], pos[i + 1]
        if ay == by:
            out.append(link((max(ax, bx) + min(ax, bx) + tw) / 2, ay + th / 2))
        else:
            out.append(link(ax + tw / 2, ay + th + (by - ay - th) / 2, True))

    label = f'{len(ENTRIES)} career entries from {ENTRIES[0]["short"]} to {ENTRIES[-1]["short"]} linked as a SHA-256 hash chain.'
    return svg(960, height, "".join(out), label)


def badge(text, logo, url):
    return (f'<a href="{url}"><img alt="{text}" '
            f'src="https://img.shields.io/badge/{text.replace(" ", "_")}-15140F?style=for-the-badge&logo={logo}&logoColor=D9431A"/></a>')


def readme(chain):
    projects = [e for e in reversed(ENTRIES) if e["kind"] == "project"]
    jobs = [e for e in ENTRIES if e["kind"] == "experience"]

    def link(e):
        url = e.get("url") or f'https://github.com/{GITHUB}/{e["repo"]}'
        return f'[{e["tag_title"]}]({url})'

    md = [
        f'<p align="center"><img src="assets/hero.svg" width="100%" alt="Kishore K V: B.Tech IT student in Chennai, building e-Thunaivan. Open to internships."/></p>',
        "",
        '<p align="center">',
        badge("Portfolio", "vercel", "https://kishore-kv-portfolio.vercel.app"),
        badge("LinkedIn", "linkedin", "https://www.linkedin.com/in/kishore-k-v-090491349/"),
        badge("LeetCode", "leetcode", "https://leetcode.com/u/Kishore2008/"),
        badge("Email", "gmail", "mailto:kv.kishorevijay@gmail.com"),
        "</p>",
        "",
        "I build full-stack web and Android apps, network monitoring tools and security software, "
        "and I'm looking for software, networking or cybersecurity internships.",
        "",
        "## Projects",
        "",
        "| | What it does | Built with |",
        "|---|---|---|",
    ]
    md += [f'| **{link(e)}** | {e["line"]} | {e["org"]} |' for e in projects]
    md += ["", "Also: " + " · ".join(f"[{name}](https://github.com/{GITHUB}/{repo})" for name, repo, _ in MORE), ""]
    md += ["## Experience", ""]
    md += [f'- **{e["title"]}**, {e["tag_org"]}, {e["when"]}' for e in reversed(jobs)]
    md += [
        "",
        "## Career, as a hash chain",
        "",
        f'<img src="assets/chain.svg" width="100%" alt="{len(ENTRIES)} career entries linked as a SHA-256 hash chain, from {ENTRIES[0]["tag_title"]} in {ENTRIES[0]["short"]} to {ENTRIES[-1]["tag_title"]} in {ENTRIES[-1]["short"]}."/>',
        "",
        "Like Tracex's audit log, each entry seals the hash of the one before it. Check it with `python3 scripts/verify_chain.py`.",
        "",
        "## GitHub",
        "",
        "<table><tr>",
        '<td width="50%"><img src="assets/stats/streak.svg" width="100%" alt="Contribution streaks"/></td>',
        '<td width="50%"><img src="assets/stats/languages.svg" width="100%" alt="Most used languages"/></td>',
        "</tr></table>",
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
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "hero.svg").write_text(hero())
    (ASSETS / "chain.svg").write_text(chain_svg(chain))
    (ROOT / "chain.json").write_text(json.dumps(chain, indent=2, ensure_ascii=False) + "\n")
    (ROOT / "README.md").write_text(readme(chain))


if __name__ == "__main__":
    main()
