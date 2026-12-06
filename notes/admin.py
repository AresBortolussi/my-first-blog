from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render
from django.urls import path, reverse
from django.utils.html import format_html

from .decision_view import decision_for
from .models import Decision, DecisionReview, Note


class DecisionReviewInline(admin.StackedInline):
    model = DecisionReview
    extra = 0


@admin.register(Decision)
class DecisionAdmin(admin.ModelAdmin):
    list_display = ["note", "conclusion", "review_on"]
    search_fields = ["note__title", "conclusion"]
    autocomplete_fields = ["note"]
    inlines = [DecisionReviewInline]


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "state", "published_at", "updated_at"]
    list_filter = ["state", "topic"]
    search_fields = ["title", "summary", "body"]
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ["updated_at", "preview_link", "decision_link"]

    def get_urls(self):
        return [
            path(
                "<path:object_id>/preview/",
                self.admin_site.admin_view(self.preview),
                name="notes_note_preview",
            ),
            *super().get_urls(),
        ]

    @admin.display(description="Anteprima")
    def preview_link(self, note):
        if not note or not note.pk:
            return "Salva la nota per aprire l’anteprima."
        url = reverse("admin:notes_note_preview", args=[note.pk])
        return format_html('<a href="{}">Apri anteprima della nota salvata</a>', url)

    @admin.display(description="Registro decisioni")
    def decision_link(self, note):
        if not note or not note.pk:
            return "Salva la nota per registrare una decisione."
        decision = Decision.objects.filter(note=note).first()
        if decision:
            url = reverse("admin:notes_decision_change", args=[decision.pk])
            return format_html('<a href="{}">Apri decisione e riesami</a>', url)
        url = reverse("admin:notes_decision_add")
        return format_html('<a href="{}?note={}">Registra la decisione</a>', url, note.pk)

    def preview(self, request, object_id):
        note = self.get_object(request, object_id)
        if note is None:
            raise Http404
        if not self.has_view_or_change_permission(request, note):
            raise PermissionDenied
        return render(request, "notes/detail.html", {"note": note, "preview": True, "decision": decision_for(note, preview=True)})


admin.site.site_header = "Technical Journal · Redazione"
admin.site.site_title = "Technical Journal"
