import io
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView, View
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from .forms import CommentForm, NoteForm, SearchForm, ShareForm
from .models import Comment, Note, NoteShare, NoteVersion, Notification


class NoteAccessMixin(LoginRequiredMixin):
    def get_note(self):
        note = get_object_or_404(Note, pk=self.kwargs['pk'])
        if not note.can_read(self.request.user):
            raise Http404('Note non autorisée.')
        return note


class NoteListView(LoginRequiredMixin, ListView):
    model = Note
    template_name = 'notes/note_list.html'
    context_object_name = 'notes'
    paginate_by = 12

    def get_queryset(self):
        queryset = Note.objects.filter(
            Q(owner=self.request.user) | Q(shared_with=self.request.user) | Q(is_public=True)
        ).distinct()
        
        # Appliquer les filtres de recherche
        form = SearchForm(self.request.GET, user=self.request.user)
        if form.is_valid():
            q = form.cleaned_data.get('q')
            category = form.cleaned_data.get('category')
            if q:
                queryset = queryset.filter(Q(title__icontains=q) | Q(content__icontains=q) | Q(tags__name__icontains=q)).distinct()
            if category:
                queryset = queryset.filter(category=category)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = SearchForm(self.request.GET, user=self.request.user)
        return context


class NoteDetailView(NoteAccessMixin, DetailView):
    model = Note
    template_name = 'notes/note_detail.html'
    context_object_name = 'note'

    def get_context_data(self, **kwargs):
        note = self.get_note()
        all_versions = note.versions.order_by('version_number')
        context = super().get_context_data(**kwargs)
        context.update({
            'comment_form': CommentForm(),
            'share_form': ShareForm(),
            'can_edit': note.can_edit(self.request.user),
            'can_comment': note.can_comment(self.request.user),
            'versions': all_versions[:6],
            'oldest_version': all_versions.first(),
            'latest_version': all_versions.last(),
        })
        return context


class NoteCreateView(LoginRequiredMixin, CreateView):
    model = Note
    form_class = NoteForm
    template_name = 'notes/note_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        note = form.save()
        NoteVersion.objects.create(note=note, title=note.title, content=note.content, author=self.request.user)
        messages.success(self.request, 'Note créée avec succès.')
        return redirect(note.get_absolute_url())


class NoteUpdateView(NoteAccessMixin, UserPassesTestMixin, UpdateView):
    model = Note
    form_class = NoteForm
    template_name = 'notes/note_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def test_func(self):
        note = self.get_note()
        return note.can_edit(self.request.user)

    def form_valid(self, form):
        note = form.save()
        NoteVersion.objects.create(note=note, title=note.title, content=note.content, author=self.request.user)
        messages.success(self.request, 'Note mise à jour et version enregistrée.')
        return redirect(note.get_absolute_url())


class NoteDeleteView(NoteAccessMixin, UserPassesTestMixin, DeleteView):
    model = Note
    template_name = 'notes/note_confirm_delete.html'
    success_url = reverse_lazy('notes:note_list')

    def test_func(self):
        note = self.get_note()
        return note.owner == self.request.user


class NoteShareView(NoteAccessMixin, UserPassesTestMixin, View):
    def test_func(self):
        note = self.get_note()
        return note.owner == self.request.user

    def post(self, request, *args, **kwargs):
        note = self.get_note()
        form = ShareForm(request.POST)
        if form.is_valid():
            share_data = form.save(commit=False)
            share_data.note = note
            
            # Utiliser get_or_create pour éviter les doublons
            share, created = NoteShare.objects.get_or_create(
                note=note,
                user=share_data.user,
                defaults={'permission': share_data.permission}
            )
            
            # Si le partage existait déjà, mettre à jour la permission
            if not created and share.permission != share_data.permission:
                share.permission = share_data.permission
                share.save()
                messages.info(request, f'Permission mise à jour pour {share.user.username}.')
            elif created:
                Notification.objects.create(
                    recipient=share.user,
                    actor=request.user,
                    note=note,
                    verb=f'a partagé la note avec permission {share.get_permission_display()}',
                )
                messages.success(request, f'Note partagée avec {share.user.username}.')
            else:
                messages.info(request, f'La note est déjà partagée avec {share.user.username}.')
        else:
            # Afficher les erreurs du formulaire
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
        return redirect(note.get_absolute_url())


class NoteCommentView(NoteAccessMixin, LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        note = self.get_note()
        if not note.can_comment(request.user):
            messages.error(request, 'Vous ne pouvez pas commenter cette note.')
            return redirect(note.get_absolute_url())
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.note = note
            comment.author = request.user
            comment.save()
            Notification.objects.create(
                recipient=note.owner,
                actor=request.user,
                note=note,
                verb='a commenté votre note',
            )
            messages.success(request, 'Commentaire ajouté.')
        return redirect(note.get_absolute_url())


class NoteVersionListView(NoteAccessMixin, ListView):
    model = NoteVersion
    template_name = 'notes/note_versions.html'
    context_object_name = 'versions'

    def get_queryset(self):
        note = self.get_note()
        return note.versions.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['note'] = self.get_note()
        return context


class NoteRestoreView(NoteAccessMixin, UserPassesTestMixin, View):
    def test_func(self):
        note = self.get_note()
        return note.can_edit(self.request.user)

    def post(self, request, *args, **kwargs):
        note = self.get_note()
        version_id = request.POST.get('version_id')
        version = get_object_or_404(NoteVersion, pk=version_id, note=note)
        note.title = version.title
        note.content = version.content
        note.save()
        NoteVersion.objects.create(note=note, title=note.title, content=note.content, author=request.user)
        messages.success(request, 'Version restaurée avec succès.')
        return redirect(note.get_absolute_url())


class NoteCompareView(NoteAccessMixin, View):
    template_name = 'notes/note_compare.html'

    def get(self, request, *args, **kwargs):
        note = self.get_note()
        left_id = request.GET.get('left')
        right_id = request.GET.get('right')
        left_version = get_object_or_404(NoteVersion, pk=left_id, note=note)
        right_version = get_object_or_404(NoteVersion, pk=right_id, note=note)
        return render(request, self.template_name, {
            'note': note,
            'left': left_version,
            'right': right_version,
        })


class NoteSearchView(LoginRequiredMixin, ListView):
    model = Note
    template_name = 'notes/note_search.html'
    context_object_name = 'notes'

    def get_queryset(self):
        form = SearchForm(self.request.GET, user=self.request.user)
        queryset = Note.objects.filter(Q(owner=self.request.user) | Q(shared_with=self.request.user) | Q(is_public=True)).distinct()
        if form.is_valid():
            q = form.cleaned_data.get('q')
            category = form.cleaned_data.get('category')
            if q:
                queryset = queryset.filter(Q(title__icontains=q) | Q(content__icontains=q) | Q(tags__name__icontains=q)).distinct()
            if category:
                queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = SearchForm(self.request.GET, user=self.request.user)
        return context


class NoteAutoSaveView(NoteAccessMixin, LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        note = self.get_note()
        if not note.can_edit(request.user):
            return JsonResponse({'success': False, 'message': 'Permission refusée.'}, status=403)
        content = request.POST.get('content', '')
        title = request.POST.get('title', note.title)
        if content != note.content or title != note.title:
            note.content = content
            note.title = title
            note.save()
            NoteVersion.objects.create(note=note, title=note.title, content=note.content, author=request.user)
            return JsonResponse({'success': True, 'updated_at': note.updated_at.isoformat()})
        return JsonResponse({'success': True, 'message': 'Aucun changement détecté'})


class ExportMarkdownView(NoteAccessMixin, LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        note = self.get_note()
        response = HttpResponse(note.content, content_type='text/markdown')
        response['Content-Disposition'] = f'attachment; filename="{note.title}.md"'
        return response


class ExportPDFView(NoteAccessMixin, LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        note = self.get_note()
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=letter)
        pdf.setTitle(note.title)
        text = pdf.beginText(40, 750)
        text.setFont('Helvetica', 12)
        text.textLine(note.title)
        text.textLine('')
        for line in note.content.split('\n'):
            text.textLine(line[:95])
        pdf.drawText(text)
        pdf.showPage()
        pdf.save()
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{note.title}.pdf"'
        return response
