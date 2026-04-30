from rest_framework import serializers

from notes.models import Comment, Note, NoteShare, NoteVersion, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class NoteVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = NoteVersion
        fields = ['id', 'title', 'content', 'author', 'created_at', 'version_number']


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'content', 'author', 'created_at']


class NoteSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    versions = NoteVersionSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Note
        fields = ['id', 'title', 'content', 'is_markdown', 'category', 'folder', 'tags', 'shared_with', 'is_public', 'created_at', 'updated_at', 'versions', 'comments']
        read_only_fields = ['owner', 'created_at', 'updated_at', 'versions', 'comments']
