from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from .models import Note

class JournalTest(TestCase):
    def make(self,slug,**extra):
        return Note.objects.create(title='Nota '+slug,slug=slug,summary='Sintesi tecnica',body='Contenuto originale',**extra)
    def test_drafts_and_future_notes_are_private_everywhere(self):
        self.make('draft')
        self.make('future',state='published',published_at=timezone.now()+timedelta(days=1))
        for slug in ['draft','future']:
            self.assertEqual(self.client.get('/notes/'+slug+'/').status_code,404)
            self.assertNotContains(self.client.get('/'), 'Nota '+slug)
            self.assertNotContains(self.client.get('/feed/'), 'Nota '+slug)
    def test_public_search_and_topic(self):
        self.make('one',state='published',topic='AI')
        self.make('two',state='published',topic='Hardware')
        response=self.client.get('/?q=tecnica&topic=AI')
        self.assertContains(response,'Nota one');self.assertNotContains(response,'Nota two')
    def test_content_is_escaped(self):
        note=self.make('safe',state='published');note.body='<script>alert(1)</script>';note.save()
        response=self.client.get(note.get_absolute_url())
        self.assertNotContains(response,'<script>');self.assertContains(response,'&lt;script&gt;')
    def test_admin_requires_auth_and_csrf(self):
        response=self.client.get('/admin/')
        self.assertEqual(response.status_code,302)
        from django.test import Client
        self.assertEqual(Client(enforce_csrf_checks=True).post('/admin/login/',{}).status_code,403)
    def test_pagination_and_rss(self):
        for i in range(12):self.make('note-'+str(i),state='published')
        self.assertEqual(len(self.client.get('/').context['page']),10)
        self.assertEqual(len(self.client.get('/?page=2').context['page']),2)
        response=self.client.get('/feed/');self.assertEqual(response.status_code,200)
        self.assertContains(response,'<rss')

    def test_preview_requires_note_permission_and_is_private(self):
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Permission
        from django.urls import reverse

        staff = get_user_model().objects.create_user(username="editor", is_staff=True)
        note = self.make("preview", topic="Sistemi")
        url = reverse("admin:notes_note_preview", args=[note.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(url).status_code, 403)
        staff.user_permissions.add(Permission.objects.get(codename="view_note"))
        response = self.client.get(url)
        self.assertContains(response, "Anteprima redazionale")
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertEqual(self.client.get(note.get_absolute_url()).status_code, 404)

    def test_markdown_and_plain_notes_keep_their_own_format(self):
        body = "## Decisione\n\n```sql\nSELECT 1;\n```\n\n<script></script>\n\n[link](javascript:alert)"
        markdown = self.make("markdown", state="published", body_format="markdown")
        plain = self.make("plain", state="published")
        for note in (markdown, plain):
            note.body = body
            note.save()
        response = self.client.get(markdown.get_absolute_url())
        self.assertContains(response, '<h2 id="sezione-decisione">Decisione</h2>')
        self.assertContains(response, 'href="#sezione-decisione"')
        self.assertContains(response, '<code class="language-sql">')
        self.assertNotContains(response, "<script>")
        self.assertNotContains(response, 'href="javascript:')
        response = self.client.get(plain.get_absolute_url())
        self.assertContains(response, "## Decisione")
        self.assertNotContains(response, 'id="sezione-decisione"')

    def test_related_and_featured_keep_unpublished_notes_private(self):
        self.make("hidden", topic="Sistemi")
        public = self.make("public", state="published", topic="Sistemi")
        other = self.make("other", state="published", topic="Sistemi")
        self.assertEqual(self.client.get("/").context["featured"], other)
        self.assertIsNone(self.client.get("/?q=hidden").context["featured"])
        response = self.client.get(public.get_absolute_url())
        self.assertContains(response, "Nota other")
        self.assertNotContains(response, "Nota hidden")

    def test_index_links_are_unique_and_escape_inline_content(self):
        note = self.make("index", state="published", body_format="markdown")
        note.body = "# Dati & API\n\n## Dati & API\n\n### Esempio con `SELECT`\n\n## Dati API 2"
        note.save()
        response = self.client.get(note.get_absolute_url())
        for anchor in ("dati-api", "dati-api-2", "esempio-con-select", "dati-api-2-2"):
            self.assertContains(response, f'id="sezione-{anchor}"', count=1)
            self.assertContains(response, f'href="#sezione-{anchor}"', count=1)
        self.assertContains(response, "Dati &amp; API")

    def test_decision_timeline_links_only_to_visible_notes(self):
        from django.utils.timezone import localdate
        from .models import Decision, DecisionReview

        note = self.make("original", state="published")
        successor = self.make("next")
        today = localdate()
        decision = Decision.objects.create(note=note, conclusion="Usiamo SQLite",
                                           revisit_when="Riesamina se serve scrittura concorrente",
                                           review_on=today - timedelta(days=1))
        DecisionReview.objects.create(decision=decision, reviewed_on=today, outcome="superseded",
                                      observation="È cambiato il carico", successor=successor)
        DecisionReview.objects.create(decision=decision, reviewed_on=today + timedelta(days=1),
                                      outcome="confirmed", observation="Riesame futuro")
        response = self.client.get(note.get_absolute_url())
        self.assertContains(response, "Riesamina se serve scrittura concorrente")
        self.assertContains(response, "È cambiato il carico")
        self.assertNotContains(response, "Riesame futuro")
        self.assertNotContains(response, "Nota next")
        successor.state = "published"
        successor.published_at = timezone.now()
        successor.save()
        self.assertContains(self.client.get(note.get_absolute_url()), "Nota next")
