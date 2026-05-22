from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=120)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='note_categories')

    class Meta:
        ordering = ['name']
        unique_together = ('name', 'owner')

    def __str__(self):
        return self.name


class Folder(models.Model):
    name = models.CharField(max_length=120)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='note_folders')

    class Meta:
        unique_together = ('name', 'owner')
        ordering = ['name']

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Note(models.Model):
    PERMISSION_CHOICES = [
        ('read', 'Lecture'),
        ('comment', 'Commentaire'),
        ('edit', 'Édition'),
    ]

    title = models.CharField(max_length=255)
    content = models.TextField()
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notes')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, blank=True, null=True, related_name='notes')
    folder = models.ForeignKey(Folder, on_delete=models.SET_NULL, blank=True, null=True, related_name='notes')
    tags = models.ManyToManyField(Tag, blank=True, related_name='notes')
    media_urls = models.TextField(blank=True, default='')
    media_file = models.FileField(upload_to='note_uploads/', blank=True, null=True)
    shared_with = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='NoteShare',
        through_fields=('note', 'user'),
        related_name='shared_notes',
        blank=True,
    )
    is_markdown = models.BooleanField(default=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('notes:note_detail', args=[self.pk])

    def can_edit(self, user):
        if user == self.owner:
            return True
        return self.noteshare_set.filter(user=user, permission='edit').exists()

    def can_comment(self, user):
        if user == self.owner:
            return True
        return self.noteshare_set.filter(user=user, permission__in=['comment', 'edit']).exists()

    def can_read(self, user):
        if self.is_public or user == self.owner:
            return True
        return self.noteshare_set.filter(user=user).exists()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)


class NoteShare(models.Model):
    PERMISSION_CHOICES = [
        ('read', 'Lecture'),
        ('comment', 'Commentaire'),
        ('edit', 'Édition'),
    ]

    note = models.ForeignKey(Note, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    permission = models.CharField(max_length=10, choices=PERMISSION_CHOICES, default='read')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('note', 'user')

    def __str__(self):
        return f"{self.user} - {self.note.title} ({self.permission})"


class NoteVersion(models.Model):
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='versions')
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    version_number = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.version_number:
            latest = NoteVersion.objects.filter(note=self.note).order_by('-version_number').first()
            self.version_number = latest.version_number + 1 if latest else 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Version {self.version_number} — {self.note.title}"


class Comment(models.Model):
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Commentaire de {self.author} sur {self.note.title}"


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications_from')
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='notifications')
    verb = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.actor} {self.verb} {self.note.title}"
