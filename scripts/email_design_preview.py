"""Write offline sample email HTML/text. Does not import the app or send mail."""
from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from email_design import (build_account_email, build_invitation_email,
                          build_security_email, email_button, email_layout,
                          email_link, email_text)
from newsletter_presentation import build_newsletter_welcome


def example(subject, label, title, paragraphs, action=None):
    content = ''.join('<p style="margin:0 0 16px;">' + escape(text) + '</p>' for text in paragraphs)
    if action:
        content += email_button(action[0], action[1]) + email_link(action[0])
    html = email_layout(subject, label, title, content,
                        contact_url='https://example.test/contact',
                        privacy_url='https://example.test/privacy')
    return dict(subject=subject, html=html, text=email_text(html))


def write_preview():
    output = ROOT / 'deliverables' / 'email-preview'
    output.mkdir(parents=True, exist_ok=True)
    samples = {
        'team-invitation': build_invitation_email('https://example.test/official-support/invitation/sample-link', ('studio', 'support')),
        'team-sign-in': build_security_email('DocoDive team sign-in code', '042816'),
        'studio-sign-in': build_security_email('Admin Studio sign-in code', '042816'),
        'verify-email': example('Confirm your email', 'Email verification', 'One step to your next great read',
                                ['Hi Alex,', 'Thanks for joining DocoDive. Confirm your email to activate your account and explore the library.'],
                                ('https://example.test/user/verify/sample-link', 'Verify email address')),
        'password-code': build_security_email('Your password reset code', '1234', minutes=10, label='Password reset'),
        'password-link': example('Reset your DocoDive password', 'Password reset', 'Set a new password',
                               ['Your code was confirmed. Use the secure link below to choose a new DocoDive password.'],
                               ('https://example.test/user/reset/sample-link', 'Reset password')),
        'book-approved': example('Book approved - DocoDive', 'Document review', 'Your document is live',
                               ['Your submission has been approved. Thank you for sharing knowledge with the community.', 'The Art of Learning is ready for readers.'],
                               ('https://example.test/book/the-art-of-learning/42', 'View your book')),
        'book-update': example('An update on your submission', 'Document review', 'An update about your book',
                             ['The Art of Learning was not approved for publication.', 'You can review the upload guidelines and submit another document.'],
                             ('https://example.test/user/upload', 'Review your uploads')),
        'support-reply': example('A reply from DocoDive Official', 'Official support', 'Your idea has a reply',
                               ['Hi Alex,', 'Thanks for suggesting a new reading category.', 'DocoDive Official: Thanks for sharing this idea. We appreciate your thoughtful suggestion.'],
                               ('https://example.test/feedback', 'View the conversation')),
        'account-restored': build_account_email('Your account has been restored',
                                               ['Your DocoDive account is active again.', 'Your deletion request was cancelled. Welcome back to your library.']),
        'newsletter-welcome': build_newsletter_welcome(
            'https://example.test/books', 'https://example.test/learn/python',
            'https://example.test/contact', 'https://example.test/privacy', 'help@example.test'),
        'new-books-digest': example('New books for curious minds', 'New in the library', 'Your next great read is here',
                                  ['New books have been added in your selected categories.', 'The Art of Learning · Personal growth', 'A practical guide to cultivating curiosity and making time for what matters.'],
                                  ('https://example.test/books', 'Explore new books')),
    }
    links = []
    for name, mail in samples.items():
        (output / (name + '.html')).write_text(mail['html'], encoding='utf-8')
        (output / (name + '.txt')).write_text(mail['text'], encoding='utf-8')
        label = name.replace('-', ' ').title()
        links.append(f'<a href="{name}.html" target="email-preview">{escape(label)}</a>')
    gallery = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DocoDive email previews</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f1f5f9;color:#17223d;font:15px/1.5 Arial,sans-serif}header{padding:24px 28px;background:#17223d;color:white}h1{margin:0;font-size:24px}header p{margin:5px 0 0;color:#c7d2fe}.gallery{display:grid;grid-template-columns:240px minmax(0,1fr);min-height:100vh}nav{padding:20px;display:flex;align-items:stretch;flex-direction:column;gap:5px}nav a{padding:9px 12px;border-radius:7px;color:#4338ca;text-decoration:none}nav a:hover,nav a:focus{background:#e0e7ff}main{padding:20px}iframe{width:100%;max-width:760px;height:1160px;border:1px solid #dbe2ee;border-radius:12px;background:#eef2ff}@media(max-width:700px){.gallery{grid-template-columns:1fr}nav{flex-direction:row;flex-wrap:wrap;padding:12px}nav a{padding:6px;font-size:12px}main{padding:8px}}</style></head><body><header><h1>DocoDive email previews</h1><p>Offline samples · Blue and purple shared identity · HTML and plain text</p></header><div class="gallery"><nav aria-label="Email samples">''' + ''.join(links) + '''</nav><main><iframe name="email-preview" title="DocoDive email preview" src="team-invitation.html"></iframe></main></div></body></html>'''
    (output / 'index.html').write_text(gallery, encoding='utf-8')
    print(str(output / 'index.html'))


if __name__ == '__main__':
    write_preview()
