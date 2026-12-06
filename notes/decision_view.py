from django.db.models import Prefetch
from django.utils import timezone

from .models import Decision, DecisionReview, visible_notes


def decision_for(note, *, preview=False):
    reviews = DecisionReview.objects.select_related("successor")
    if not preview:
        reviews = reviews.filter(reviewed_on__lte=timezone.localdate())
    decision = Decision.objects.filter(note=note).prefetch_related(
        Prefetch("reviews", queryset=reviews, to_attr="timeline")
    ).first()
    if not decision:
        return None
    successors = {review.successor_id for review in decision.timeline if review.successor_id}
    public = set(visible_notes().filter(pk__in=successors).values_list("pk", flat=True))
    for review in decision.timeline:
        review.public_successor = review.successor if review.successor_id in public else None
    decision.current = decision.timeline[0] if decision.timeline else None
    decision.next_review = decision.review_on if decision.review_on and (
        not decision.current or (
            decision.current.reviewed_on < decision.review_on
            and decision.current.outcome != DecisionReview.Outcome.SUPERSEDED
        )
    ) else None
    decision.review_due = bool(decision.next_review and decision.next_review <= timezone.localdate())
    return decision
