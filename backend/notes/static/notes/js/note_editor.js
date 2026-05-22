const editor = document.getElementById('note-editor');
const preview = document.getElementById('markdown-preview');
const saveButton = document.getElementById('autosave-button');
const markdownCheckbox = document.getElementById('id_is_markdown');

function renderPreviewContent(text, isMarkdown) {
    if (!text) {
        return '<p class="text-muted">L\'aperçu apparaîtra ici...</p>';
    }

    const imageMarkdown = /!\[([^\]]*)\]\((https?:\/\/[^\s)]+)\)/g;
    const linkMarkdown = /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g;
    const imageUrl = /(https?:\/\/[^\s<]+?\.(?:png|jpe?g|gif|svg))/gi;
    const urlPattern = /(?<!["'\(\]])(https?:\/\/[^\s<]+)/gi;

    let result = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

    if (isMarkdown) {
        result = result.replace(imageMarkdown, '<img src="$2" alt="$1" class="note-preview-image" style="max-width:100%; margin:0.75rem 0; border-radius:0.35rem;" />');
        result = result.replace(linkMarkdown, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    }

    result = result.replace(imageUrl, (match) => {
        if (isMarkdown) {
            return match;
        }
        return `<img src="${match}" alt="Image" class="note-preview-image" style="max-width:100%; margin:0.75rem 0; border-radius:0.35rem;" />`;
    });

    result = result.replace(urlPattern, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
    result = result.replace(/\n/g, '<br />');
    return result;
}

function updatePreview() {
    if (!preview || !editor) return;
    const isMarkdown = markdownCheckbox ? markdownCheckbox.checked : false;
    preview.innerHTML = renderPreviewContent(editor.value, isMarkdown);
}

if (editor) {
    editor.addEventListener('input', updatePreview);
    if (markdownCheckbox) {
        markdownCheckbox.addEventListener('change', updatePreview);
    }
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
