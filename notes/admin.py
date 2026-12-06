from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render
from django.urls import path, reverse
from django.utils.html import format_html

from .models import Note


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "state", "published_at", "updated_at"]
    list_filter = ["state", "topic"]
    search_fields = ["title", "summary", "body"]
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ["updated_at", "preview_link"]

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

    def preview(self, request, object_id):
        note = self.get_object(request, object_id)
        if note is None:
            raise Http404
        if not self.has_view_or_change_permission(request, note):
            raise PermissionDenied
        return render(request, "notes/detail.html", {"note": note, "preview": True})


admin.site.site_header = "Technical Journal · Redazione"
admin.site.site_title = "Technical Journal"
