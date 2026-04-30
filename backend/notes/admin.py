from django.contrib import admin

from .models import Category, Comment, Note, NoteShare, NoteVersion, Notification, Folder, Tag


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'is_public', 'updated_at']
    search_fields = ['title', 'content']
    list_filter = ['is_public', 'category']


@admin.register(NoteShare)
class NoteShareAdmin(admin.ModelAdmin):
    list_display = ['note', 'user', 'permission', 'created_at']


@admin.register(NoteVersion)
class NoteVersionAdmin(admin.ModelAdmin):
    list_display = ['note', 'version_number', 'author', 'created_at']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['note', 'author', 'created_at']
    search_fields = ['content']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'actor', 'note', 'verb', 'read', 'created_at']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner']


@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
