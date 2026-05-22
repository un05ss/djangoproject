from django import forms
from django.contrib.auth import get_user_model
from .models import Note, NoteShare, Comment, Category, Folder, Tag

User = get_user_model()


class NoteForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        label='Tags (séparés par des virgules)',
        help_text="Séparez les tags par des virgules. Vous pouvez aussi coller des liens ou des images Markdown dans le contenu.",
        widget=forms.TextInput(attrs={'placeholder': 'ex: projet, réunion, urgent'})
    )
    media_urls = forms.CharField(
        required=False,
        label='Médias / URLs',
        help_text='Une URL par ligne. Les images et liens seront affichés dans la section Médias de la note.',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'https://...'})
    )
    media_file = forms.FileField(
        required=False,
        label='Fichier média',
        help_text='Téléchargez une image ou un fichier depuis votre ordinateur.',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Note
        fields = ['title', 'content', 'is_markdown', 'category', 'folder', 'tags', 'media_urls', 'media_file', 'is_public']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre de la note'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 12, 'id': 'note-editor'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'folder': forms.Select(attrs={'class': 'form-select'}),
            'is_markdown': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['category'].queryset = Category.objects.filter(owner=self.user)
            self.fields['folder'].queryset = Folder.objects.filter(owner=self.user)
        if self.instance and self.instance.pk and not self.data:
            self.fields['tags'].initial = ', '.join(self.instance.tags.values_list('name', flat=True))

    def clean_tags(self):
        tags = self.cleaned_data.get('tags', '')
        names = [name.strip() for name in tags.split(',') if name.strip()]
        return names

    def save(self, commit=True):
        note = super().save(commit=False)
        if self.user and note.pk is None:
            note.owner = self.user
        if commit:
            note.save()
            tags = self.cleaned_data.get('tags', [])
            note.tags.clear()
            for name in tags:
                tag, _ = Tag.objects.get_or_create(name=name.lower())
                note.tags.add(tag)
            note.save()
        return note


class ShareForm(forms.ModelForm):
    user = forms.ModelChoiceField(
        queryset=User.objects.exclude(is_superuser=True).order_by('username'),
        label='Utilisateur à partager',
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='--- Sélectionner un utilisateur ---'
    )

    class Meta:
        model = NoteShare
        fields = ['user', 'permission']
        widgets = {
            'permission': forms.Select(attrs={'class': 'form-select'}),
        }

    def save(self, commit=True):
        share = super().save(commit=commit)
        return share


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ajoutez un commentaire...'}),
        }


class SearchForm(forms.Form):
    q = forms.CharField(required=False, label='Recherche', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Chercher une note...'}))
    category = forms.ModelChoiceField(required=False, queryset=Category.objects.none(), widget=forms.Select(attrs={'class': 'form-select'}))

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['category'].queryset = Category.objects.filter(owner=user)
