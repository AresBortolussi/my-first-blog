from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .decision_view import decision_for
from .models import visible_notes


def index(request):
    query = request.GET.get("q", "")[:200].strip()
    topic = request.GET.get("topic", "")[:60].strip()
    notes = visible_notes()
    topics = list(notes.order_by("topic").exclude(topic="").values_list("topic", flat=True).distinct())
    if query:
        notes = notes.filter(Q(title__icontains=query) | Q(summary__icontains=query) | Q(body__icontains=query))
    if topic:
        notes = notes.filter(topic=topic)
    page = Paginator(notes, 10).get_page(request.GET.get("page"))
    featured = next(iter(page), None) if page.number == 1 and not (query or topic) else None
    return render(request, "notes/index.html", {
        "page": page, "query": query, "topic": topic, "topics": topics,
        "unknown_topic": topic and topic not in topics, "featured": featured,
    })


def detail(request, slug):
    public = visible_notes()
    note = get_object_or_404(public, slug=slug)
    related = public.filter(topic=note.topic).exclude(pk=note.pk)[:3] if note.topic else []
    return render(request, "notes/detail.html", {"note": note, "related": related, "decision": decision_for(note)})
