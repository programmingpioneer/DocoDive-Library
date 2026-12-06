"""Shared, offline DocoDive email presentation. No delivery or configuration reads.

The layout accepts trusted application HTML; builders escape every supplied value.
Keep the visual identity here so account, team and reader emails stay consistent.
"""
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit

BRAND_COLOR = '#4F46E5'
BRAND_BLUE = '#2563EB'
BRAND_DARK = '#17223D'
BRAND_LIGHT = '#EEF2FF'


def _safe(value):
    return escape(str(value if value is not None else ''), quote=True)


def _web_url(value):
    if (not isinstance(value, str) or '\\' in value
            or any(ord(character) < 32 or ord(character) == 127 for character in value)):
        raise ValueError('Email links must be absolute HTTP(S) URLs')
    parsed = urlsplit(value)
    if (parsed.scheme not in ('https', 'http') or not parsed.hostname
            or parsed.username is not None or parsed.password is not None):
        raise ValueError('Email links must be absolute HTTP(S) URLs without credentials')
    try:
        parsed.port
    except ValueError as error:
        raise ValueError('Invalid email URL port') from error
    return _safe(value)


def email_button(url, label, color=None):
    """An email-safe primary action; color accepts only a literal hex color."""
    href = _web_url(url)
    color = color if color and re.fullmatch(r'#[0-9a-fA-F]{6}', color) else BRAND_COLOR
    return f'''<table role="presentation" border="0" cellpadding="0" cellspacing="0" style="margin:26px 0 8px;">
<tr><td bgcolor="{color}" style="background:{color};border-radius:10px;text-align:center;mso-padding-alt:15px 24px;">
<a href="{href}" style="display:inline-block;padding:15px 24px;border:1px solid {color};border-radius:10px;color:#FFFFFF;font-family:Arial,Helvetica,sans-serif;font-size:15px;font-weight:700;line-height:22px;text-decoration:none;">{_safe(label)} <span aria-hidden="true">&rarr;</span></a>
</td></tr></table>'''


def email_link(url):
    href = _web_url(url)
    return f'''<p style="margin:18px 0 0;color:#64748B;font-size:12px;line-height:20px;">Button not working? Copy this link into your browser:<br>
<a href="{href}" style="color:{BRAND_COLOR};text-decoration:underline;word-break:break-all;overflow-wrap:anywhere;">{href}</a></p>'''


def _symbol(label, icon):
    if icon:
        return _safe(icon)
    label = label.lower()
    if any(word in label for word in ('code', 'security', 'password', 'verification', 'sign-in')):
        return '&#9672;'
    if 'review' in label or 'approved' in label:
        return '&#10003;'
    if 'invitation' in label or 'team' in label:
        return '&#10022;'
    if 'support' in label or 'feedback' in label or 'reply' in label:
        return '&#9993;'
    return '&#10022;'


def email_layout(preheader, label, title, content, *, support_email=None,
                 contact_url=None, privacy_url=None, footer_note=None, icon=None,
                 security_note=True):
    """Frame trusted internal content with escaped labels and optional help links."""
    help_links = []
    if contact_url:
        help_links.append(f'<a href="{_web_url(contact_url)}" style="color:{BRAND_COLOR};text-decoration:underline;">Contact support</a>')
    if support_email and re.fullmatch(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', str(support_email)):
        help_links.append(f'<a href="mailto:{_safe(support_email)}" style="color:{BRAND_COLOR};text-decoration:underline;">Email our team</a>')
    help_text = 'Need a hand? ' + ' &nbsp;&middot;&nbsp; '.join(help_links) if help_links else 'Sent with care by the DocoDive team.'
    privacy = (f' &nbsp;&middot;&nbsp; <a href="{_web_url(privacy_url)}" style="color:#64748B;text-decoration:underline;">Privacy</a>'
               if privacy_url else '')
    note = footer_note or 'A little knowledge. A new possibility. Keep exploring with DocoDive.'
    symbol = _symbol(str(label), icon)
    year = datetime.now(timezone.utc).year
    outside_note = ('DocoDive will never ask you to share your password or verification code.'
                    if security_note else 'Free knowledge. Built for curious minds.')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="x-apple-disable-message-reformatting"><meta name="color-scheme" content="light"><title>{_safe(title)} | DocoDive</title>
<style>@media only screen and (max-width:620px){{.email-pad{{padding-left:24px!important;padding-right:24px!important}}.email-title{{font-size:28px!important;line-height:35px!important}}.email-outer{{padding:16px 8px!important}}}}</style></head>
<body data-docodive-email="v1" style="margin:0;padding:0;background:#EEF2FF;color:#334155;font-family:Arial,Helvetica,sans-serif;-webkit-text-size-adjust:100%;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;mso-hide:all;">{_safe(preheader)}&nbsp;&zwnj;&nbsp;&zwnj;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#EEF2FF" style="width:100%;background:#EEF2FF;">
<tr><td class="email-outer" align="center" style="padding:36px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;border:1px solid #DDE3F5;border-radius:20px;overflow:hidden;background:#FFFFFF;">
<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td height="5" bgcolor="#2563EB" style="height:5px;background:#2563EB;font-size:1px;line-height:1px;">&nbsp;</td><td height="5" bgcolor="#7C3AED" style="height:5px;background:#7C3AED;font-size:1px;line-height:1px;">&nbsp;</td></tr></table></td></tr>
<tr><td class="email-pad" bgcolor="#17223D" style="padding:25px 36px;background:#17223D;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="42" height="42" align="center" bgcolor="#4F46E5" aria-hidden="true" style="width:42px;height:42px;background:#4F46E5;border:1px solid #818CF8;border-radius:11px;font-size:25px;font-weight:800;line-height:42px;color:#FFFFFF;">D<span style="color:#BFDBFE;">.</span></td>
<td style="padding-left:13px;color:#FFFFFF;"><strong style="font-size:21px;line-height:26px;letter-spacing:-.4px;">DocoDive</strong><br><span style="font-size:12px;line-height:20px;color:#C7D2FE;">A home for curious minds.</span></td>
</tr></table></td></tr>
<tr><td class="email-pad" style="padding:34px 36px 36px;color:#334155;font-size:15px;line-height:25px;word-break:break-word;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="42" height="42" align="center" bgcolor="#EEF2FF" aria-hidden="true" style="width:42px;height:42px;background:#EEF2FF;border:1px solid #E0E7FF;border-radius:12px;color:#4F46E5;font-size:23px;line-height:42px;">{symbol}</td>
<td style="padding-left:12px;color:#4F46E5;font-size:11px;line-height:17px;letter-spacing:1.1px;font-weight:700;text-transform:uppercase;">{_safe(label)}</td>
</tr></table>
<h1 class="email-title" style="margin:20px 0 17px;color:#17223D;font-size:32px;line-height:39px;font-weight:800;letter-spacing:-.6px;">{_safe(title)}</h1>
{content}
</td></tr>
<tr><td class="email-pad" bgcolor="#F8FAFF" style="padding:24px 36px;background:#F8FAFF;border-top:1px solid #E2E8F0;">
<p style="margin:0 0 10px;color:#475569;font-size:12px;line-height:20px;">{_safe(note)}</p>
<p style="margin:0 0 15px;color:#475569;font-size:12px;line-height:20px;">{help_text}</p>
<p style="margin:0;color:#64748B;font-size:11px;line-height:19px;">&copy; {year} DocoDive{privacy}</p>
</td></tr></table>
<p style="margin:18px 12px 0;color:#64748B;font-size:11px;line-height:18px;text-align:center;">{_safe(outside_note)}</p>
</td></tr></table></body></html>'''


class _EmailText(HTMLParser):
    """Readable multipart alternative, retaining links and omitting hidden CSS."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skipped = 0
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('head', 'style', 'script') or 'display:none' in attrs.get('style', '').replace(' ', '').lower() or attrs.get('aria-hidden') == 'true':
            self.skipped += 1
        elif self.skipped and tag not in ('meta', 'br', 'hr', 'img', 'link', 'input'):
            self.skipped += 1
        if self.skipped:
            return
        if tag in ('p', 'h1', 'h2', 'h3', 'tr', 'div', 'br'):
            self.parts.append('\n')
        elif tag == 'td':
            self.parts.append(' ')
        if tag == 'a':
            self.links.append((attrs.get('href', ''), len(self.parts)))

    def handle_endtag(self, tag):
        if self.skipped:
            if tag not in ('meta', 'br', 'hr', 'img', 'link', 'input'):
                self.skipped -= 1
            return
        if tag == 'a' and self.links:
            href, start = self.links.pop()
            label = ''.join(self.parts[start:]).strip()
            if href and href != label:
                self.parts.append(' (' + href + ')')
        if tag in ('p', 'h1', 'h2', 'h3', 'tr', 'div'):
            self.parts.append('\n')

    def handle_data(self, data):
        if not self.skipped:
            self.parts.append(data)


def email_text(html):
    parser = _EmailText()
    parser.feed(str(html or ''))
    parser.close()
    lines = [re.sub(r'[\s\u200c]+', ' ', line).strip() for line in ''.join(parser.parts).splitlines()]
    return '\n\n'.join(line for line in lines if line)


def _message(subject, label, title, content, **options):
    html = email_layout(subject, label, title, content, **options)
    return {'subject': subject, 'text': email_text(html), 'html': html}


def build_security_email(title, code, minutes=5, label='Security code'):
    content = f'''<p style="margin:0;">Use this one-time verification code to continue:</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:24px 0;"><tr><td align="center" bgcolor="#EEF2FF" style="padding:23px 12px;background:#EEF2FF;border:1px solid #C7D2FE;border-radius:12px;color:#3730A3;font-size:34px;font-weight:800;line-height:42px;letter-spacing:8px;">{_safe(code)}</td></tr></table>
<p style="margin:0;color:#334155;">Expires in <strong>{_safe(minutes)} minutes</strong>. Never share this code.</p>
<p style="margin:14px 0 0;color:#64748B;font-size:13px;line-height:22px;">If you did not request it, you can safely ignore this message.</p>'''
    message = _message(title, label, title, content)
    message['text'] = (str(title) + '\n\nYour code is ' + str(code)
                       + '. It expires in ' + str(minutes) + ' minutes.\n\n'
                       + 'Never share this code. If you did not request it, you can safely ignore this message.\n\n'
                       + 'DocoDive will never ask you to share your password or verification code.')
    return message


def build_invitation_email(invite_link, roles=()):
    names = [name for role, name in (('studio', 'Studio'), ('support', 'Official Support')) if role in roles]
    access = ', '.join(names) or 'the DocoDive team'
    content = f'''<p style="margin:0;">You've been invited to join {access} on DocoDive.</p>
<p style="margin:14px 0 0;">Sign in with your verified personal account to review and accept your invitation.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:22px 0 0;"><tr><td bgcolor="#F8FAFF" style="padding:17px 18px;background:#F8FAFF;border:1px solid #E0E7FF;border-radius:10px;color:#475569;font-size:13px;line-height:22px;"><strong style="color:#17223D;">Your invitation expires in 48 hours.</strong><br>Use the verified email address this invitation was sent to.</td></tr></table>
{email_button(invite_link, 'Accept team invitation')}
{email_link(invite_link)}
<p style="margin:22px 0 0;color:#64748B;font-size:13px;line-height:22px;">If you weren't expecting this invitation, you can safely ignore it. Access is granted only after you accept.</p>'''
    return _message('Your DocoDive team invitation', 'Team invitation', "You're invited to the team", content)


def build_support_welcome_email(login_url, inbox_url):
    title = 'Welcome to DocoDive Official Support'
    content = f'''<p style="margin:0;">Your invitation is accepted. Your verified account now has access to Official Support.</p>
<p style="margin:14px 0 0;">Sign in with your personal account to review community feedback, help readers, and respond as DocoDive Official.</p>
{email_button(login_url, 'Sign in to Official Support', '#075D73')}
{email_link(login_url)}
<p style="margin:18px 0 0;"><a href="{_web_url(inbox_url)}" style="color:#075D73;text-decoration:underline;">Open the community inbox</a></p>'''
    return _message(title, 'Official Support', title, content)


def build_account_email(title, paragraphs):
    content = ''.join(f'<p style="margin:0 0 16px;color:#334155;font-size:15px;line-height:25px;">{_safe(item)}</p>' for item in paragraphs)
    return _message(title, 'Your account', title, content)


def build_reader_welcome_email(first_name, username, books_url, learning_url, profile_url):
    content = f'''<p style="margin:0;">Hi {_safe(first_name)}, your email is verified and your DocoDive account is ready.</p>
<p style="margin:16px 0 0;">Your profile handle is <strong>@{_safe(username)}</strong>. You can change it from <a href="{_web_url(profile_url)}">your profile</a> anytime.</p>
{email_button(books_url, 'Explore books')}
<p style="margin:18px 0 0;">Ready to learn something new? <a href="{_web_url(learning_url)}">Browse Learning Hubs</a> for guided lessons and practice.</p>'''
    return _message('Welcome to DocoDive', 'Account verified', 'Your personal library is ready', content,
                    footer_note='You received this account email because you verified your DocoDive signup.',
                    security_note=False)
