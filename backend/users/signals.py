from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from notes.models import Category, Folder

User = get_user_model()

# Catégories et dossiers par défaut
DEFAULT_CATEGORIES = [
    'Personnel',
    'Travail',
    'Projet',
    'Idées',
    'Réunions',
]

DEFAULT_FOLDERS = [
    'À faire',
    'En cours',
    'Terminé',
    'Archives',
]

@receiver(post_save, sender=User)
def create_default_categories_and_folders(sender, instance, created, **kwargs):
    """Créer les catégories et dossiers par défaut quand un utilisateur est créé"""
    if created:
        # Créer les catégories par défaut
        for category_name in DEFAULT_CATEGORIES:
            Category.objects.get_or_create(
                name=category_name,
                owner=instance
            )
        
        # Créer les dossiers par défaut
        for folder_name in DEFAULT_FOLDERS:
            Folder.objects.get_or_create(
                name=folder_name,
                owner=instance
            )
