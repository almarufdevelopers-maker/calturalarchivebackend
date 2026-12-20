import os
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image


class CulturalArchive(models.Model):
    TYPE_CHOICES = [
        ("photograph", "Photograph"),
        ("document", "Document"),
        ("artwork", "Artwork"),
        ("audio", "Audio"),
        ("video", "Video"),
        ("other", "Other"),
    ]

    ACCESS_PUBLIC = "public"
    ACCESS_VIEW_ONLY = "view_only"
    ACCESS_RESTRICTED = "restricted"
    ACCESS_CHOICES = [
        (ACCESS_PUBLIC, "Public - free to reuse"),
        (ACCESS_VIEW_ONLY, "Viewable online only"),
        (ACCESS_RESTRICTED, "Restricted at the contributor's request"),
    ]

    # --- Image files ---
    image = models.ImageField(upload_to="cultural_archives/images/")
    thumbnail = models.ImageField(
        upload_to="cultural_archives/thumbnails/",
        blank=True,
        editable=False,
        help_text="Generated automatically (low-bandwidth version).",
    )
    alt_text = models.TextField(
        default="",
        help_text="Describe what the photograph shows, for people using screen readers. "
                  "Example: 'Six women in headscarves selling vegetables at a market stall, 1965.'",
    )

    # --- Descriptive metadata ---
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    contributor = models.CharField(max_length=255, help_text="Family or organisation who contributed this item")
    community = models.CharField(max_length=255, blank=True, db_index=True)
    location = models.CharField(max_length=255, blank=True, db_index=True, help_text="Place shown or depicted")
    subject = models.CharField(max_length=255, blank=True, db_index=True)
    people_named = models.TextField(blank=True, help_text="People identified in the photograph")

    # --- Dating ---
    date = models.CharField(max_length=100, help_text="Original date or date range, as known (e.g. 'c. 1965')")
    year_start = models.PositiveIntegerField(null=True, blank=True, db_index=True,
                                             help_text="Earliest possible year (used for browsing by decade)")
    year_end = models.PositiveIntegerField(null=True, blank=True)
    date_is_estimated = models.BooleanField(default=False)

    # --- Technical / provenance ---
    type = models.CharField(max_length=50, choices=TYPE_CHOICES, default="photograph")
    format = models.CharField(max_length=100, blank=True)
    source = models.CharField(max_length=255, blank=True)
    digitisation_notes = models.TextField(blank=True, help_text="How and when the item was digitised")
    language = models.CharField(max_length=50, blank=True)

    # --- Rights and access ---
    access_status = models.CharField(max_length=20, choices=ACCESS_CHOICES, default=ACCESS_VIEW_ONLY, db_index=True)
    rights = models.CharField(max_length=255, blank=True, help_text="Rights holder / statement")
    license = models.CharField(max_length=255, blank=True, default="")
    rights_contact = models.CharField(max_length=255, blank=True,
                                      help_text="Who to contact about reuse or removal requests")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Cultural Archive"
        verbose_name_plural = "Cultural Archives"

    def __str__(self):
        return self.title or f"Archive #{self.pk}"

    # ---------- Validation ----------
    def clean(self):
        if self.year_start and self.year_end and self.year_end < self.year_start:
            raise ValidationError({"year_end": "End year cannot be earlier than start year."})
        if not self.alt_text.strip():
            raise ValidationError({"alt_text": "Alt text is required for every image."})

    # ---------- Derived values ----------
    @property
    def decade(self):
        if self.year_start:
            return (self.year_start // 10) * 10
        return None

    # ---------- Thumbnail generation ----------
    def _build_thumbnail(self):
        try:
            self.image.open()
            self.image.seek(0)
            img = Image.open(self.image)
            img = img.convert("RGB")
            img.thumbnail((400, 300))
            buffer = BytesIO()
            img.save(buffer, format="JPEG", quality=70, optimize=True)
            base = os.path.splitext(os.path.basename(self.image.name))[0]
            self.thumbnail.save(f"{base}_thumb.jpg", ContentFile(buffer.getvalue()), save=False)
            self.image.seek(0)
        except Exception:
            # A failed thumbnail must never block saving the record
            pass

    def save(self, *args, **kwargs):
        old = type(self).objects.filter(pk=self.pk).first() if self.pk else None
        image_changed = old is None or old.image.name != self.image.name
        if self.image and (image_changed or not self.thumbnail):
            self._build_thumbnail()
        super().save(*args, **kwargs)