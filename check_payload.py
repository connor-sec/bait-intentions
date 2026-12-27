"""Checks the links in payload.txt before you generate inject.bin.

    python check_payload.py [payload.txt]
    python check_payload.py --placeholders    also require the example.com
                                              addresses (for this repository)
"""
import re
import sys

LIMIT = 250  # the Windows Run box cuts off longer text


def check(text, placeholders=False):
    problems = []
    links = {}
    for name in ("#SIGNUP_URL", "#REPORT_MAIL"):
        found = re.findall(r"^DEFINE " + name + r" (.*)$", text, re.M)
        if len(found) != 1:
            problems.append(f"{name}: expected one DEFINE line, found {len(found)}")
            continue
        link = links[name] = found[0]
        if len(link) >= LIMIT:
            problems.append(f"{name}: {len(link)} characters, must be under {LIMIT}")
        if re.search(r"\s", link):
            problems.append(f"{name}: contains a space, write it as %20 (check the end of the line too)")
        if re.search(r"[^\x20-\x7e\s]", link):
            problems.append(f"{name}: contains a character the Ducky cannot type")
        if re.search(r"%(?![0-9A-Fa-f]{2})", link):
            problems.append(f"{name}: a % must be followed by two hex digits, such as %20")

    if not re.match(r"https?://[^/\s]+", links.get("#SIGNUP_URL", "https://x")):
        problems.append("#SIGNUP_URL: must start with https:// or http://")
    if not re.match(r"mailto:[^@?\s]+@[^@?\s]+", links.get("#REPORT_MAIL", "mailto:x@x")):
        problems.append("#REPORT_MAIL: must start with mailto: and an address")

    if placeholders:
        if not re.match(r"https://([a-z0-9-]+\.)*example\.com(/|$)", links.get("#SIGNUP_URL", "")):
            problems.append("#SIGNUP_URL: this repository must keep an example.com address")
        if not re.match(r"mailto:[^@?\s,]+@example\.com(\?(?!.*(to|cc|bcc)=)|$)", links.get("#REPORT_MAIL", ""), re.I):
            problems.append("#REPORT_MAIL: this repository must keep an example.com address")
        if "END_EXTENSION" in text:
            problems.append("The Hak5 extension body is in the file. Keep only its name (see NOTICE)")
    return problems, links


def main():
    args = sys.argv[1:]
    placeholders = "--placeholders" in args
    paths = [a for a in args if a != "--placeholders"] or ["payload.txt"]
    with open(paths[0], encoding="utf-8") as f:
        problems, links = check(f.read(), placeholders)
    for name, link in links.items():
        print(f"{name}: {len(link)} characters")
    for p in problems:
        print("PROBLEM " + p)
    if not placeholders and any("example.com" in link for link in links.values()):
        print("Note: still has an example.com placeholder. Change it before a real test.")
    print("Not ready." if problems else "Links OK.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
