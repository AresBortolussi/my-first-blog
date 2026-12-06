from django import template
from django.utils.html import linebreaks
from django.utils.safestring import mark_safe
from django.utils.text import slugify
from markdown_it import MarkdownIt

from notes.models import Note

register = template.Library()
markdown = MarkdownIt("js-default").disable("image")


@register.simple_tag
def render_note(note):
    minutes = max(1, (len(note.body.split()) + 219) // 220)
    if note.body_format != Note.BodyFormat.MARKDOWN:
        return {"html": mark_safe(linebreaks(note.body, autoescape=True)), "sections": [], "minutes": minutes}

    environment = {}
    tokens = markdown.parse(note.body, environment)
    sections = []
    used_ids = set()
    for index, token in enumerate(tokens):
        if token.type != "heading_open" or token.tag not in {"h1", "h2", "h3"}:
            continue
        label = "".join(
            part.content for part in tokens[index + 1].children
            if part.type in {"text", "code_inline", "softbreak"}
        ).strip()
        if not label:
            continue
        base = f"sezione-{slugify(label, allow_unicode=True) or 'nota'}"
        anchor = base
        suffix = 2
        while anchor in used_ids:
            anchor = f"{base}-{suffix}"
            suffix += 1
        used_ids.add(anchor)
        token.attrSet("id", anchor)
        if token.tag == "h1":
            token.tag = tokens[index + 2].tag = "h2"
        sections.append({"id": anchor, "label": label, "nested": token.tag == "h3"})

    html = markdown.renderer.render(tokens, markdown.options, environment)
    return {"html": mark_safe(html), "sections": sections, "minutes": minutes}
