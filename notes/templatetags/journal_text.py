from django import template
from django.utils.html import linebreaks
from django.utils.safestring import mark_safe
from markdown_it import MarkdownIt

from notes.models import Note

register = template.Library()
markdown = MarkdownIt("js-default").disable("image")


@register.simple_tag
def note_body(note):
    if note.body_format == Note.BodyFormat.MARKDOWN:
        return mark_safe(markdown.render(note.body))
    return mark_safe(linebreaks(note.body, autoescape=True))
