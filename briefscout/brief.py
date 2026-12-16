"""Brief data model and Markdown rendering."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Source:
    url: str
    title: str = ""
    summary: str = ""
    status: str = "read"  # read | unread (fetch failed) | empty
    error: str = ""


@dataclass
class Brief:
    question: str
    body: str = ""
    sources: list[Source] = field(default_factory=list)

    @property
    def read_sources(self) -> list[Source]:
        return [s for s in self.sources if s.status == "read"]

    def render_markdown(self) -> str:
        # Lone surrogates (e.g. from a model JSON "\ud800") crash
        # UTF-8 printing; replace them wherever untrusted text lands.
        def clean(text: object) -> str:
            return str(text).encode("utf-8", "replace").decode("utf-8")

        q = " ".join(clean(self.question).split())  # no heading breakout
        q = q.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
        lines = [f"# Brief: {q}", "",
                 clean(self.body).strip() or "_No brief was produced._", ""]
        lines.append("## Sources")
        if not self.sources:
            lines.append("- (no sources found)")
        for s in self.sources:
            if s.status == "read":
                # Titles/URLs are untrusted web data: escape markdown so a
                # crafted title cannot break out of the link.
                title = clean(s.title or s.url).replace("\\", "\\\\") \
                    .replace("[", "\\[").replace("]", "\\]")
                title = " ".join(title.split())  # no newline breakout
                url = clean(s.url)
                # Backslash would escape the closing paren; brackets
                # unbalance the link destination. Encode both.
                for ch, enc in ((" ", "%20"), ("\t", "%09"), ("\n", "%0A"),
                                ("\r", "%0D"), ("(", "%28"), (")", "%29"),
                                ("<", "%3C"), (">", "%3E"), ('"', "%22"),
                                ("`", "%60"), ("\\", "%5C"),
                                ("[", "%5B"), ("]", "%5D")):
                    url = url.replace(ch, enc)
                if not url.lower().startswith(("http://", "https://")):
                    lines.append(f"- {title} ({url})")
                    continue
                lines.append(f"- [{title}]({url})")
            else:
                # Never pretend an unread page informed the brief.
                u = " ".join(clean(s.url).split()).replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
                e = " ".join(clean(s.error or s.status).split()).replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
                lines.append(f"- {u} — could not be read ({e})")
        return "\n".join(lines) + "\n"
