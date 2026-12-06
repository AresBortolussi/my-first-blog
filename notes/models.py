from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

class Note(models.Model):
    class State(models.TextChoices):
        DRAFT='draft','Bozza'
        PUBLISHED='published','Pubblicata'
    class BodyFormat(models.TextChoices):
        PLAIN = "plain", "Testo"
        MARKDOWN = "markdown", "Markdown"

    body_format = models.CharField(
        max_length=8, choices=BodyFormat.choices, default=BodyFormat.PLAIN,
        verbose_name="formato del testo",
        help_text="Markdown supporta titoli, elenchi, tabelle, link e blocchi di codice.",
    )
    title=models.CharField(max_length=180)
    slug=models.SlugField(unique=True,max_length=180)
    summary=models.CharField(max_length=350)
    body=models.TextField()
    topic=models.CharField(max_length=60,blank=True,db_index=True)
    state=models.CharField(max_length=12,choices=State.choices,default=State.DRAFT)
    published_at=models.DateTimeField(default=timezone.now)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=['-published_at','-pk']
        indexes=[models.Index(fields=['state','published_at'],name='notes_visibility_idx')]
        constraints=[models.CheckConstraint(condition=models.Q(state__in=['draft','published']),name='valid_note_state')]
    def __str__(self):return self.title
    def get_absolute_url(self):return reverse('detail',args=[self.slug])

def visible_notes():
    return Note.objects.filter(state=Note.State.PUBLISHED,published_at__lte=timezone.now())


class Decision(models.Model):
    note = models.OneToOneField(Note, related_name="decision", on_delete=models.CASCADE)
    conclusion = models.CharField("decisione", max_length=280)
    revisit_when = models.TextField("cosa farebbe cambiare la decisione", max_length=1200)
    review_on = models.DateField("data di riesame", blank=True, null=True)

    def __str__(self):
        return self.conclusion


class DecisionReview(models.Model):
    class Outcome(models.TextChoices):
        CONFIRMED = "confirmed", "Confermata"
        REOPENED = "reopened", "Riaperta"
        SUPERSEDED = "superseded", "Superata"

    decision = models.ForeignKey(Decision, related_name="reviews", on_delete=models.CASCADE)
    reviewed_on = models.DateField("data")
    outcome = models.CharField("esito", max_length=14, choices=Outcome.choices)
    observation = models.TextField("cosa è cambiato", max_length=1600)
    source = models.URLField("fonte", blank=True, validators=[URLValidator(schemes=["http", "https"])])
    successor = models.ForeignKey(
        Note, verbose_name="nota successiva", blank=True, null=True,
        on_delete=models.SET_NULL, related_name="+",
    )

    class Meta:
        ordering = ["-reviewed_on", "-pk"]

    def clean(self):
        super().clean()
        if self.successor_id and self.decision_id and self.successor_id == self.decision.note_id:
            raise ValidationError({"successor": "Scegli una nota diversa da quella attuale."})
        if self.successor_id and self.outcome != self.Outcome.SUPERSEDED:
            raise ValidationError({"successor": "Collega la nuova nota a una decisione superata."})
