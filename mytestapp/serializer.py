from rest_framework import serializers
from .models import CulturalArchive


class _AbsoluteUrlMixin:
    def _abs(self, f):
        if not f:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(f.url) if request else f.url


class ArchiveListSerializer(_AbsoluteUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()
    access_status_display = serializers.CharField(source="get_access_status_display", read_only=True)

    class Meta:
        model = CulturalArchive
        fields = [
            "id", "title", "date", "date_is_estimated", "location", "community",
            "contributor", "subject", "alt_text",
            "access_status", "access_status_display",
            "image_url", "thumbnail_url",
        ]

    def get_image_url(self, obj):
        return self._abs(obj.image)

    def get_thumbnail_url(self, obj):
        return self._abs(obj.thumbnail) or self._abs(obj.image)


class ArchiveDetailSerializer(ArchiveListSerializer):
    type_display = serializers.CharField(source="get_type_display", read_only=True)
    decade = serializers.IntegerField(read_only=True)
    related = serializers.SerializerMethodField()

    class Meta(ArchiveListSerializer.Meta):
        fields = ArchiveListSerializer.Meta.fields + [
            "description", "people_named", "year_start", "year_end", "decade",
            "type", "type_display", "format", "source", "digitisation_notes", "language",
            "rights", "license", "rights_contact",
            "created_at", "updated_at", "related",
        ]

    def get_related(self, obj):
        from django.db.models import Q
        q = Q()
        if obj.community:
            q |= Q(community=obj.community)
        if obj.location:
            q |= Q(location=obj.location)
        if obj.subject:
            q |= Q(subject=obj.subject)
        if not q:
            return []
        qs = CulturalArchive.objects.filter(q).exclude(pk=obj.pk)[:6]
        return ArchiveListSerializer(qs, many=True, context=self.context).data