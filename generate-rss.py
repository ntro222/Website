def parse_markdown_post(filepath, post_id):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    meta = {'title': 'Untitled', 'date': '', 'category': 'General', 'tags': []}
    body_start_index = 0

    for i, line in enumerate(lines):
        line_stripped = line.strip()
        if ':' in line_stripped and not line_stripped.startswith('<'):
            key, val = line_stripped.split(':', 1)
            key = key.strip().lower()
            val = val.strip()
            if key == 'tags':
                meta['tags'] = [t.strip() for t in val.split(',') if t.strip()]
            else:
                meta[key] = val
        elif line_stripped == '':
            body_start_index = i + 1
            if i > 0 and any(meta.values()):
                break

    if body_start_index == 0 or body_start_index >= len(lines):
        for i, line in enumerate(lines):
            if ':' not in line and line.strip() != '':
                body_start_index = i
                break

    body_text = '\n'.join(lines[body_start_index:]).strip()
    body_text = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', body_text)

    date_str = meta.get('date', '')
    date_str = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_str, flags=re.IGNORECASE)

    pub_date = None
    if date_str:
        for fmt in ('%d %B, %Y', '%d %B %Y', '%B %d, %Y', '%b %d, %Y', '%Y-%m-%d'):
            try:
                pub_date = datetime.strptime(date_str, fmt)
                break
            except ValueError:
                continue

    if not pub_date:
        pub_date = datetime.now()

    return {
        'id': post_id,
        'title': meta['title'],
        'category': meta['category'],
        'description': body_text,
        'date': format_datetime(pub_date),
        'timestamp': pub_date.timestamp()
    }
