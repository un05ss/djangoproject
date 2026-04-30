from rest_framework import permissions, viewsets

from notes.models import Note
from .serializers import NoteSerializer


class IsOwnerOrSharedPermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user or request.user in obj.shared_with.all() or obj.is_public


class NoteViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrSharedPermission]

    def get_queryset(self):
        user = self.request.user
        return Note.objects.filter(owner=user) | Note.objects.filter(shared_with=user)

    def perform_create(self, serializer):
        note = serializer.save(owner=self.request.user)
        note.versions.create(title=note.title, content=note.content, author=self.request.user)
