from django.urls import path
from .views import ArchiveListView, ArchiveDetailView, BrowseView

urlpatterns = [
    path("archives/", ArchiveListView.as_view(), name="archive-list"),
    path("archives/browse/", BrowseView.as_view(), name="archive-browse"),   # must come before <int:pk>
    path("archives/<int:pk>/", ArchiveDetailView.as_view(), name="archive-detail"),
]