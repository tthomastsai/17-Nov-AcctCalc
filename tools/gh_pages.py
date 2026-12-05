#!/usr/bin/env python3
"""Make the GitHub Pages copy of the web version from the feature branch's index.html.

The Pages copy differs only in two places: the CSP allows the service worker, and a small script
registers sw.js. The script goes right after the licence block (a <script type="text/plain">), never
inside it: a </script> there would end the licence early.

    git show feature/html-standalone:index.html > /tmp/feat.html
    python3 tools/gh_pages.py /tmp/feat.html /tmp/pages.html    # then copy to index.html on gh-pages
"""
import sys

src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
csp = "font-src data:; img-src 'self' data:\">"
assert s.count(csp) == 1, "CSP line not found"
s = s.replace(csp, "font-src data:; img-src 'self' data:; worker-src 'self'\">")
start = s.index('<script type="text/plain" id="licence-text">')
end = s.index("</script>", start) + len("</script>")
s = s[:end] + '''
<script>
/* GitHub Pages only: offline support (see sw.js) */
if ("serviceWorker" in navigator && location.protocol === "https:") {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}
</script>''' + s[end:]
open(out, "w", encoding="utf-8").write(s)
