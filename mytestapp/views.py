from collections import Counter

from django.db.models import Count, Q
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CulturalArchive
from .serializer import ArchiveListSerializer, ArchiveDetailSerializer

TEXT_FIELDS = ["title", "description", "contributor", "community", "subject",
               "location", "people_named", "date", "source"]


class ArchiveListView(ListAPIView):
    """
    GET /api/archives/
      ?search=keyword                  (all text fields)
      ?title= ?contributor= ?subject= ?location= ?date=     (field search, partial match)
      ?community= ?access_status=      (exact filters)
      ?decade=1960  or  ?year_from=1950&year_to=1969
      ?ordering=title | -title | date | -created_at
    """
    serializer_class = ArchiveListSerializer

    def get_queryset(self):
        p = self.request.query_params
        qs = CulturalArchive.objects.all()

        search = p.get("search", "").strip()
        if search:
            q = Q()
            for term in search.split():          # every word must match somewhere
                term_q = Q()
                for f in TEXT_FIELDS:
                    term_q |= Q(**{f"{f}__icontains": term})
                q &= term_q
            qs = qs.filter(q)

        for f in ("title", "contributor", "subject", "location", "date"):
            v = p.get(f, "").strip()
            if v:
                qs = qs.filter(**{f"{f}__icontains": v})

        for f in ("community", "access_status"):
            v = p.get(f, "").strip()
            if v:
                qs = qs.filter(**{f"{f}__iexact": v})

        decade = p.get("decade", "").strip()
        if decade.isdigit():
            d = int(decade)
            qs = qs.filter(year_start__gte=d, year_start__lte=d + 9)

        year_from, year_to = p.get("year_from", ""), p.get("year_to", "")
        if year_from.isdigit():
            qs = qs.filter(year_start__gte=int(year_from))
        if year_to.isdigit():
            qs = qs.filter(year_start__lte=int(year_to))

        ordering = p.get("ordering", "")
        if ordering.lstrip("-") in {"title", "date", "year_start", "created_at"}:
            qs = qs.order_by(ordering)
        return qs


class ArchiveDetailView(RetrieveAPIView):
    queryset = CulturalArchive.objects.all()
    serializer_class = ArchiveDetailSerializer


class BrowseView(APIView):
    """
    GET /api/archives/browse/
    Returns the entry points for browsing: communities, places, subjects, decades
    (each with item counts), plus a few recent items.
    """
    def get(self, request):
        def facet(field):
            return list(
                CulturalArchive.objects.exclude(**{field: ""})
                .values(field).annotate(count=Count("id")).order_by(field)
                .values_list(field, "count")
            )

        decades = Counter(
            (y // 10) * 10
            for y in CulturalArchive.objects.exclude(year_start__isnull=True)
            .values_list("year_start", flat=True)
        )
        recent = CulturalArchive.objects.all()[:8]

        return Response({
            "communities": [{"name": n, "count": c} for n, c in facet("community")],
            "places":      [{"name": n, "count": c} for n, c in facet("location")],
            "subjects":    [{"name": n, "count": c} for n, c in facet("subject")],
            "decades":     [{"decade": d, "label": f"{d}s", "count": c} for d, c in sorted(decades.items())],
            "access_statuses": [
                {"value": v, "label": l, "count": CulturalArchive.objects.filter(access_status=v).count()}
                for v, l in CulturalArchive.ACCESS_CHOICES
            ],
            "recent": ArchiveListSerializer(recent, many=True, context={"request": request}).data,
        })