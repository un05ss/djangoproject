const editor = document.getElementById('note-editor');
const preview = document.getElementById('markdown-preview');
const saveButton = document.getElementById('autosave-button');

function updatePreview() {
    if (!preview) return;
    const markdown = editor.value;
    preview.textContent = markdown;
}

if (editor) {
    editor.addEventListener('input', updatePreview);
    updatePreview();
}

if (saveButton) {
    saveButton.addEventListener('click', async () => {
        const noteId = saveButton.dataset.noteId;
        const titleField = document.getElementById('id_title');
        const payload = new FormData();
        payload.append('content', editor.value);
        payload.append('title', titleField.value);
        const response = await fetch(`/notes/${noteId}/autosave/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
            },
            body: payload,
        });
        const data = await response.json();
        saveButton.textContent = data.success ? 'Sauvegardé' : 'Échec';
        setTimeout(() => { saveButton.textContent = 'Sauvegarder'; }, 1200);
    });
}

const noteSocket = window.noteSocket || null;
if (noteSocket && editor) {
    editor.addEventListener('keyup', () => {
        if (noteSocket.readyState === WebSocket.OPEN) {
            noteSocket.send(JSON.stringify({ type: 'content.update', content: editor.value }));
        }
    });
}
