from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api.views import NoteViewSet
from .views import (
    ExportMarkdownView,
    ExportPDFView,
    NoteAutoSaveView,
    NoteCommentView,
    NoteCompareView,
    NoteCreateView,
    NoteDeleteView,
    NoteDetailView,
    NoteListView,
    NoteRestoreView,
    NoteSearchView,
    NoteShareView,
    NoteUpdateView,
    NoteVersionListView,
)

router = DefaultRouter()
router.register(r'notes', NoteViewSet, basename='api-notes')

app_name = 'notes'

urlpatterns = [
    path('', NoteListView.as_view(), name='note_list'),
    path('create/', NoteCreateView.as_view(), name='note_create'),
    path('<int:pk>/', NoteDetailView.as_view(), name='note_detail'),
    path('<int:pk>/edit/', NoteUpdateView.as_view(), name='note_edit'),
    path('<int:pk>/delete/', NoteDeleteView.as_view(), name='note_delete'),
    path('<int:pk>/share/', NoteShareView.as_view(), name='note_share'),
    path('<int:pk>/comment/', NoteCommentView.as_view(), name='note_comment'),
    path('<int:pk>/versions/', NoteVersionListView.as_view(), name='note_versions'),
    path('<int:pk>/restore/', NoteRestoreView.as_view(), name='note_restore'),
    path('<int:pk>/compare/', NoteCompareView.as_view(), name='note_compare'),
    path('<int:pk>/autosave/', NoteAutoSaveView.as_view(), name='note_autosave'),
    path('<int:pk>/export/markdown/', ExportMarkdownView.as_view(), name='export_markdown'),
    path('<int:pk>/export/pdf/', ExportPDFView.as_view(), name='export_pdf'),
    path('api/', include(router.urls)),
]
