from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from notes.models import Category, Folder

User = get_user_model()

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

class Command(BaseCommand):
    help = 'Crée les catégories et dossiers par défaut pour les utilisateurs existants'

    def handle(self, *args, **options):
        users = User.objects.all()
        
        for user in users:
            # Créer les catégories par défaut
            for category_name in DEFAULT_CATEGORIES:
                category, created = Category.objects.get_or_create(
                    name=category_name,
                    owner=user
                )
                if created:
                    self.stdout.write(
                        self.style.SUCCESS(f'Catégorie créée: {category_name} pour {user.username}')
                    )
            
            # Créer les dossiers par défaut
            for folder_name in DEFAULT_FOLDERS:
                folder, created = Folder.objects.get_or_create(
                    name=folder_name,
                    owner=user
                )
                if created:
                    self.stdout.write(
                        self.style.SUCCESS(f'Dossier créé: {folder_name} pour {user.username}')
                    )
        
        self.stdout.write(self.style.SUCCESS('Catégories et dossiers par défaut créés avec succès!'))
