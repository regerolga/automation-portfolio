#!/usr/bin/env python3
"""Static pre-launch QA for a single-file local service landing page.

Usage:  python3 qa_landing.py path/to/index.html [--strict]

Prints FAIL / WARN / OK lines and exits 1 if any FAIL (or any WARN with --strict).
Checks what can be checked from the file alone; the manual checks (phone dials,
tags fire, screenshots) are in references/06-hosting-and-launch.md.
"""
import os
import re
import sys
from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []            # (tag, attrs dict)
        self.text_by_tag = {}     # tag -> list of texts
        self._stack = []
        self.inline_scripts = []
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag in ("h1", "h2", "h3", "summary", "title", "button", "label", "option"):
            self._stack.append([tag, ""])
        if tag == "script" and "src" not in a:
            self._in_script = True
            self.inline_scripts.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                t, txt = self._stack.pop(i)
                self.text_by_tag.setdefault(t, []).append(" ".join(txt.split()))
                break

    def handle_data(self, data):
        if self._in_script:
            self.inline_scripts[-1] += data
        for item in self._stack:
            item[1] += data


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = sys.argv[1]
    strict = "--strict" in sys.argv
    raw = open(path, encoding="utf-8").read()
    p = Page()
    p.feed(raw)
    tags = p.tags
    fails, warns, oks = [], [], []

    def check(cond, ok_msg, fail_msg, level="FAIL"):
        if cond:
            oks.append(ok_msg)
        else:
            (fails if level == "FAIL" else warns).append(fail_msg)

    # --- placeholders and leftovers
    ph = sorted(set(re.findall(r"\{\{[^}]{1,80}\}\}", raw)))
    check(not ph, "no template placeholders left",
          f"{len(ph)} placeholders left, e.g. {', '.join(ph[:5])}")
    check(not re.search(r"AW-X{4,}|G-X{4,}", raw), "tag IDs filled in", "tag IDs still XXXX")

    # --- basics
    check(any(t == "meta" and a.get("name") == "viewport" for t, a in tags),
          "viewport meta present", "viewport meta missing")
    h1s = p.text_by_tag.get("h1", [])
    check(len(h1s) == 1, "exactly one H1", f"{len(h1s)} H1 elements (need exactly 1)")
    if h1s:
        check(len(h1s[0]) <= 70, f"H1 length {len(h1s[0])}", f"H1 is {len(h1s[0])} chars (> 70)", "WARN")
    title = (p.text_by_tag.get("title") or [""])[0]
    check(0 < len(title) <= 65, f"title length {len(title)}", f"title length {len(title)} (aim 30-65)", "WARN")
    desc = next((a.get("content", "") for t, a in tags if t == "meta" and a.get("name") == "description"), "")
    check(50 <= len(desc) <= 160, f"meta description {len(desc)} chars",
          f"meta description {len(desc)} chars (aim 50-160)", "WARN")

    # --- contact paths
    tels = [a.get("href", "") for t, a in tags if t == "a" and a.get("href", "").startswith("tel:")]
    check(len(tels) >= 3, f"{len(tels)} tel: links", f"only {len(tels)} tel: links (header, hero, mobile bar expected)")
    nums = {re.sub(r"[^\d+]", "", h[4:]) for h in tels}
    check(len(nums) <= 1, "all tel: links use one number", f"tel: links use {len(nums)} different numbers: {nums}", "WARN")
    check(all(n.startswith("+") for n in nums), "tel: links in international format",
          "tel: link not in +E.164 format", "WARN")
    check(any(t == "form" for t, a in tags), "form present", "no form")
    req = [a for t, a in tags if t in ("input", "textarea", "select") and "required" in a]
    check(len(req) <= 3, f"{len(req)} required fields", f"{len(req)} required fields (keep to 2-3)", "WARN")
    check(any(t == "input" and a.get("type") == "tel" for t, a in tags), "phone field type=tel",
          "no input type=tel", "WARN")
    check(any(t == "div" and "mobile-bar" in a.get("class", "") for t, a in tags),
          "sticky mobile call bar present", "no mobile call bar", "WARN")

    # --- legal and consent
    hrefs = " ".join(a.get("href", "") for t, a in tags if t == "a").lower()
    check(re.search(r"impressum|imprint|legal|mentions", hrefs), "imprint link present", "no imprint link")
    check(re.search(r"datenschutz|privacy|privacidad|confidential", hrefs), "privacy link present", "no privacy link")
    ext_scripts = [a.get("src", "") for t, a in tags if t == "script" and a.get("src")]
    gtm_static = [s for s in ext_scripts if re.search(r"googletagmanager|google-analytics|googleadservices", s)]
    check(not gtm_static, "no Google script loaded before consent",
          f"Google script in static HTML (loads before consent): {gtm_static[0] if gtm_static else ''}")
    js = "\n".join(p.inline_scripts)
    has_reject = bool(re.search(r"ablehnen|reject|decline|refuser|rechazar", raw, re.I))
    check(has_reject, "reject option in consent banner", "no reject option in consent banner")
    check("fonts.googleapis.com" not in raw and "fonts.gstatic.com" not in raw,
          "no fonts from Google CDN", "fonts loaded from Google CDN (self-host them)")
    check(not re.search(r"(src|href)=\"http://", raw), "no http:// resources", "http:// resource (mixed content)")

    # --- tracking wiring
    check("generate_lead" in js, "generate_lead event wired", "generate_lead not in page script")
    check(re.search(r"send_to:\s*LEAD|send_to:'AW-", js), "Ads lead conversion wired", "Ads lead conversion not wired")
    check("user_data" in js, "enhanced conversions user_data set", "no user_data for enhanced conversions", "WARN")
    url_with_query = "location.href" in js and "split('?')" not in js
    check("gclid" in js or url_with_query, "click ID captured for the lead (field or full page URL)",
          "gclid not captured for the lead log", "WARN")

    # --- house style: no full stop at the end of headings and short lines
    dotted = [s for tag in ("h1", "h2", "h3", "summary", "button", "label")
              for s in p.text_by_tag.get(tag, []) if s.endswith(".") and not s.endswith("...")]
    check(not dotted, "headings without trailing full stop",
          f"{len(dotted)} headings/labels end with '.', e.g. {dotted[:3]}", "WARN")

    # --- images and weight
    imgs = [a for t, a in tags if t == "img"]
    no_alt = [a.get("src", "") for a in imgs if not a.get("alt")]
    check(not no_alt, "all images have alt", f"{len(no_alt)} images without alt", "WARN")
    no_dim = [a.get("src", "") for a in imgs if not (a.get("width") and a.get("height"))]
    check(not no_dim, "all images have width/height", f"{len(no_dim)} images without width/height (CLS)", "WARN")
    size_kb = os.path.getsize(path) / 1024
    check(size_kb <= 120, f"HTML {size_kb:.0f} KB", f"HTML is {size_kb:.0f} KB (inline assets? aim < 120 KB)", "WARN")
    if any(t == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", "") for t, a in tags):
        oks.append("noindex set (intended for ad-only pages)")

    for m in fails:
        print("FAIL ", m)
    for m in warns:
        print("WARN ", m)
    for m in oks:
        print("OK   ", m)
    print(f"\n{len(fails)} fail, {len(warns)} warn, {len(oks)} ok")
    sys.exit(1 if fails or (strict and warns) else 0)


if __name__ == "__main__":
    main()
