import os
import glob
import re
from datetime import datetime
from email.utils import format_datetime

POSTS_DIR = 'posts'
OUTPUT_DIR = 'rss'
OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'index.xml')
SITE_URL = 'https://nitrosworld.org'

MONTHS = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4,
    'may': 5, 'june': 6, 'july': 7, 'august': 8,
    'september': 9, 'october': 10, 'november': 11, 'december': 12,
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
}

def parse_custom_date(date_str):
    if not date_str:
        return None

    # Clean up suffixes like 'st', 'nd', 'rd', 'th' and commas
    cleaned = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_str, flags=re.IGNORECASE)
    cleaned = cleaned.replace(',', '').lower()
    parts = cleaned.split()

    if len(parts) < 3:
        return None

    day, month_str, year = None, None, None

    # Try to figure out which part is what based on content
    for p in parts:
        if p.isdigit():
            val = int(p)
            if val > 31:
                year = val
            elif not day:
                day = val
            else:
                year = val
        elif p in MONTHS:
            month_str = p

    if day and month_str in MONTHS and year:
        try:
            return datetime(year, MONTHS[month_str], day)
        except ValueError:
            pass

    return None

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
    pub_date = parse_custom_date(date_str)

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

def generate_feed():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    post_files = glob.glob(os.path.join(POSTS_DIR, '*.md'))
    posts = []

    for filepath in post_files:
        filename = os.path.basename(filepath)
        try:
            post_id = int(os.path.splitext(filename)[0])
            post_data = parse_markdown_post(filepath, post_id)
            posts.append(post_data)
        except ValueError:
            continue

    posts.sort(key=lambda x: x['timestamp'], reverse=True)

    items_xml = []
    for post in posts:
        post_url = f"{SITE_URL}/#post-{post['id']}"
        item = f"""    <item>
      <title><![CDATA[{post['title']}]]></title>
      <link>{post_url}</link>
      <guid>{post_url}</guid>
      <pubDate>{post['date']}</pubDate>
      <category><![CDATA[{post['category']}]]></category>
      <description><![CDATA[{post['description']}]]></description>
    </item>"""
        items_xml.append(item)

    rss_content = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0">
  <channel>
    <title>Nitrosquared</title>
    <link>{SITE_URL}</link>
    <description>Guitarist and developer</description>
    <language>en-us</language>
{"\n".join(items_xml)}
  </channel>
</rss>
"""

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(rss_content)

    print(f"Generated {OUTPUT_FILE} successfully with custom date parser.")

if __name__ == '__main__':
    generate_feed()
