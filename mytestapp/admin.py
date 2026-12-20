from django.contrib import admin
from django.utils.html import format_html
from .models import CulturalArchive


@admin.register(CulturalArchive)
class CulturalArchiveAdmin(admin.ModelAdmin):
    list_display = ("preview", "title", "community", "location", "date", "access_status", "has_alt_text")
    list_filter = ("access_status", "community", "type", "location")
    search_fields = ("title", "description", "contributor", "community", "subject", "location", "people_named")
    readonly_fields = ("thumbnail", "created_at", "updated_at")

    fieldsets = (
        ("Image", {"fields": ("image", "thumbnail", "alt_text")}),
        ("Description", {"fields": ("title", "description", "contributor", "community",
                                    "location", "subject", "people_named")}),
        ("Date", {"fields": ("date", "date_is_estimated", "year_start", "year_end")}),
        ("Provenance", {"fields": ("type", "format", "source", "digitisation_notes", "language")}),
        ("Rights and access", {"fields": ("access_status", "rights", "license", "rights_contact")}),
        ("System", {"fields": ("created_at", "updated_at")}),
    )

    def preview(self, obj):
        f = obj.thumbnail or obj.image
        return format_html('<img src="{}" alt="" style="height:50px">', f.url) if f else "-"

    @admin.display(boolean=True, description="Alt text")
    def has_alt_text(self, obj):
        return bool(obj.alt_text.strip())