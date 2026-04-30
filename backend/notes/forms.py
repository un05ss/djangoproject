from django import forms
from django.contrib.auth import get_user_model
from .models import Note, NoteShare, Comment, Category, Folder, Tag

User = get_user_model()


class NoteForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        label='Tags (séparés par des virgules)',
        widget=forms.TextInput(attrs={'placeholder': 'ex: projet, réunion, urgent'})
    )

    class Meta:
        model = Note
        fields = ['title', 'content', 'is_markdown', 'category', 'folder', 'tags', 'is_public']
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
    username = forms.CharField(
        label='Utilisateur à partager',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'nom d’utilisateur'})
    )

    class Meta:
        model = NoteShare
        fields = ['username', 'permission']
        widgets = {
            'permission': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError('Utilisateur introuvable.')

    def save(self, commit=True):
        share = super().save(commit=False)
        share.user = self.cleaned_data['username']
        if commit:
            share.save()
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
