"""Check static entrypoints and common browser-side risks without loading the site."""

import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.scripts = []
        self.errors = []
        self.inline = None

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        line, _ = self.getpos()
        page_id = attrs.get("id")
        if page_id:
            if page_id in self.ids:
                self.errors.append((line, f"duplicate id: {page_id}"))
            self.ids.add(page_id)
        if (attrs.get("target") or "").lower() == "_blank":
            rel = (attrs.get("rel") or "").lower().split()
            if not {"noopener", "noreferrer"}.intersection(rel) or "opener" in rel:
                self.errors.append((line, 'target="_blank" requires noopener or noreferrer'))
        if any(key.startswith("on") for key, _ in pairs):
            self.errors.append((line, "inline event handlers are not allowed; use addEventListener"))
        for key in ("href", "src", "action", "poster", "formaction"):
            if attrs.get(key):
                self.refs.append((line, tag, key, attrs[key]))
        script_type = (attrs.get("type") or "").lower()
        if tag == "script" and "src" not in attrs:
            if script_type in ("", "text/javascript", "application/javascript", "module"):
                self.inline = (line, script_type, [])

    def handle_data(self, data):
        if self.inline is not None:
            self.inline[2].append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.inline is not None:
            line, kind, lines = self.inline
            self.scripts.append((line, kind, "".join(lines)))
            self.inline = None

    def close(self):
        super().close()
        if self.inline is not None:
            self.errors.append((self.inline[0], "unclosed inline script"))


def check_reference(root, html, page, tag, key, value):
    value = re.sub(r"[\t\n\r]", "", value.strip())
    try:
        ref = urlsplit(value)
    except ValueError:
        return "invalid URL"
    if ref.scheme or ref.netloc:
        if tag == "script" and key == "src":
            return "remote scripts are not allowed; vendor and review the script first"
        if ref.scheme == "https" and ref.netloc:
            return None
        if tag == "a" and key == "href" and ref.scheme in ("mailto", "tel"):
            return None
        return "external links/resources must use explicit HTTPS"
    path = unquote(ref.path)
    target = ((root if path.startswith("/") else html.parent) / path.lstrip("/")).resolve()
    if not path:
        target = html
    if not target.is_relative_to(root):
        return "local reference escapes the repository root"
    if target.is_dir():
        target = target / "index.html"
    if not target.is_relative_to(root) or not target.is_file():
        return "missing local reference"
    if target == html and ref.fragment and unquote(ref.fragment) not in page.ids:
        return "missing same-page anchor"
    return None


def check_javascript(code, module):
    mode = "module" if module else "commonjs"
    result = subprocess.run(
        ["node", f"--input-type={mode}", "--check"],
        input=code, text=True, capture_output=True, check=False,
    )
    if result.returncode:
        return next((line.strip() for line in result.stderr.splitlines()
                     if line.strip().startswith("SyntaxError:")), "JavaScript syntax check failed")
    return None


def main(root):
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    if "index.html" not in files:
        print("index.html: missing tracked portfolio entrypoint")
        return 1
    failed = False
    for name in sorted(p for p in files if p.endswith((".html", ".js", ".mjs"))):
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            print(f"{name}: source must be a regular file inside the repository")
            failed = True
            continue
        code = path.read_text(encoding="utf-8")
        if name.endswith(".html"):
            page = Page()
            page.feed(code)
            page.close()
            issues = list(page.errors)
            for line, tag, key, value in page.refs:
                message = check_reference(root, path, page, tag, key, value)
                if message:
                    issues.append((line, f"{tag}[{key}]: {message}"))
            for line, kind, script in page.scripts:
                message = check_javascript(script, kind == "module")
                if message:
                    issues.append((line, message))
        else:
            message = check_javascript(code, name.endswith(".mjs"))
            issues = [(1, message)] if message else []
        for line, issue in sorted(issues):
            print(f"{name}:{line}: {issue}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main(Path(__file__).resolve().parents[2]))
