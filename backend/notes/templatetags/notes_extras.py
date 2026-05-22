import re

from django import template
from django.utils.html import conditional_escape, urlize
from django.utils.safestring import mark_safe

register = template.Library()

IMAGE_MARKDOWN_RE = re.compile(r'!\[([^\]]*)\]\((https?://[^\s)]+)\)')
LINK_MARKDOWN_RE = re.compile(r'\[([^\]]+)\]\((https?://[^\s)]+)\)')
IMAGE_URL_RE = re.compile(r'(https?://[^\s<]+?\.(?:png|jpe?g|gif|svg))', re.IGNORECASE)
URL_RE = re.compile(r'(https?://[^\s<]+)', re.IGNORECASE)


@register.filter(is_safe=True)
def render_note_content(value, is_markdown=False):
    if value is None:
        return ''

    text = conditional_escape(value)

    if is_markdown:
        text = IMAGE_MARKDOWN_RE.sub(
            r'<img src="\2" alt="\1" class="note-image" style="max-width:100%; margin:0.75rem 0; border-radius:0.35rem;" />',
            text
        )
        text = LINK_MARKDOWN_RE.sub(
            r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
            text
        )
    else:
        def replace_image_url(match):
            url = match.group(1)
            return f'<img src="{url}" alt="Image" class="note-image" style="max-width:100%; margin:0.75rem 0; border-radius:0.35rem;" />'

        text = IMAGE_URL_RE.sub(replace_image_url, text)

    text = urlize(text, nofollow=True, autoescape=False)
    text = text.replace('\n', '<br />')
    return mark_safe(text)


@register.simple_tag
def get_note_media(content, is_markdown=False, media_urls=''):
    text = (content or '')
    if media_urls:
        text += '\n' + media_urls

    images = []
    links = []
    if not text.strip():
        return {'images': images, 'links': links}

    if is_markdown:
        for match in IMAGE_MARKDOWN_RE.finditer(text):
            images.append({'url': match.group(2), 'alt': match.group(1)})
        for match in LINK_MARKDOWN_RE.finditer(text):
            links.append({'url': match.group(2), 'text': match.group(1)})
    else:
        image_urls = {match.group(1) for match in IMAGE_URL_RE.finditer(text)}
        for url in image_urls:
            images.append({'url': url, 'alt': 'Image'})
        for match in URL_RE.finditer(text):
            url = match.group(1)
            if url not in image_urls:
                links.append({'url': url, 'text': url})

    return {'images': images, 'links': links}


@register.filter
def is_image_file(value):
    if not value:
        return False
    filename = str(value)
    return filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp'))
