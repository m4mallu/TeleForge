"""Local help resources shipped with the application."""
from pathlib import Path

GITHUB = 'https://github.com/m4mallu'
BLOG = 'https://space4renjith.blogspot.com/'
TELEGRAM = 'https://t.me/Alienprojectsofficial'
TOPICS = (
    ('getting-started.pdf', '01  Getting started & projects', 'Choose a template, configure access and manage saved projects.'),
    ('menus-buttons.pdf', '02  Custom bots: menus & buttons', 'Design main menus, submenus, URLs and media buttons.'),
    ('quiz-builder.pdf', '03  Quiz bots', 'Question bank, CSV import, settings, preview, score and finish.'),
    ('workflows-replies.pdf', '04  Workflows & auto replies', 'Collect inputs, save records, branch and reply to keywords.'),
    ('file-management.pdf', '05  File bots & databases', 'Record Telegram file IDs and configure database storage.'),
    ('forwarding.pdf', '06  Forwarding bots', 'Configure channel IDs, permissions and forwarding.'),
    ('moderation.pdf', '07  Moderation bots', 'Configure group permissions and keyword rules.'),
    ('test-export.pdf', '08  Preview, test & export', 'Validate the token, generate Python code and export a ZIP or folder.'),
    ('deployment.pdf', '09  Run, deploy & troubleshoot', 'Python, Docker, VPS, build, updates and troubleshooting.'),
)

def topic_path(filename):
    if filename not in {t[0] for t in TOPICS}:
        raise ValueError('Unknown help topic')
    return Path(__file__).resolve().parent / 'help' / filename
