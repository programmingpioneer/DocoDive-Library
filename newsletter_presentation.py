"""Pure multipart welcome content; sending and subscription state live elsewhere."""

from email_design import email_layout, email_button, email_text
from html import escape
from ipaddress import ip_address
import re
from urllib.parse import urlsplit


DEFAULT_NEWSLETTER_SITE = "https://docodive-library.onrender.com"


def newsletter_site_base(configured=None):
    """Return a configured origin, never an incoming request's Host header."""
    base = configured or DEFAULT_NEWSLETTER_SITE
    if not isinstance(base, str) or any(character.isspace() or ord(character) < 32
                                        for character in base) or "\\" in base:
        raise ValueError("Invalid newsletter site origin")
    parsed = urlsplit(base)
    host = parsed.hostname
    # Accessing .port also rejects malformed and out-of-range port numbers.
    port = parsed.port
    if (not host or port == 0 or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or parsed.path not in ("", "/")):
        raise ValueError("Newsletter site must be an origin without credentials or extra URL parts")
    local = host in ("localhost", "127.0.0.1", "::1")
    if parsed.scheme != "https" and not (parsed.scheme == "http" and local):
        raise ValueError("Newsletter site requires HTTPS; explicit loopback HTTP is allowed")
    try:
        address = ip_address(host)
    except ValueError:
        if not local and ("." not in host or any(
                not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
                for label in host.split("."))):
            raise ValueError("Invalid public newsletter hostname")
    else:
        if not local and not address.is_global:
            raise ValueError("Newsletter site must be public or explicit loopback")
    return parsed.scheme + "://" + parsed.netloc.rstrip("/")


def build_newsletter_welcome(library_url, learning_url, contact_url, privacy_url, support_email=None):
    """Build newsletter content inside the shared DocoDive email identity."""
    # The common button helper validates every action as an absolute web URL.
    for link in (library_url, learning_url, contact_url, privacy_url):
        email_button(link, 'Continue')
    library, learning = (escape(url, quote=True) for url in (library_url, learning_url))
    content = f'''<p style="margin:0 0 14px;color:#334155;font-size:16px;line-height:26px;">Thanks for joining the DocoDive newsletter. We're glad you're here.</p>
<p style="margin:0;color:#64748B;font-size:15px;line-height:25px;">Start with a book that sparks your curiosity, then see where it takes you. There is always something new to learn.</p>
{email_button(library_url, 'Browse the library')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:28px 0 0;border:1px solid #E0E7FF;border-radius:12px;background:#F8FAFF;">
<tr><td style="padding:21px 20px 16px;color:#4F46E5;font-size:11px;font-weight:700;letter-spacing:1px;">MAKE YOURSELF AT HOME</td></tr>
<tr><td style="padding:0 20px 20px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="34" valign="top" style="width:34px;color:#2563EB;font-size:16px;line-height:24px;font-weight:700;">01</td>
<td><a href="{library}" style="color:#17223D;font-size:15px;line-height:24px;font-weight:700;text-decoration:none;">Find a book worth your time</a><p style="margin:5px 0 0;color:#64748B;font-size:13px;line-height:21px;">Explore the free library and follow the subjects that interest you.</p></td>
</tr></table></td></tr>
<tr><td style="padding:0 20px 22px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="34" valign="top" style="width:34px;color:#7C3AED;font-size:16px;line-height:24px;font-weight:700;">02</td>
<td><a href="{learning}" style="color:#17223D;font-size:15px;line-height:24px;font-weight:700;text-decoration:none;">Build a little momentum</a><p style="margin:5px 0 0;color:#64748B;font-size:13px;line-height:21px;">Visit the Python Learning Hub for a focused place to begin.</p></td>
</tr></table></td></tr></table>
<p style="margin:24px 0 0;padding:17px 18px;border-left:3px solid #7C3AED;background:#F5F3FF;color:#5B21B6;font-size:13px;line-height:22px;"><strong>A small thought to take with you</strong><br>You do not have to learn everything today. One good page is a good start.</p>'''
    html = email_layout(
        'Welcome to the DocoDive newsletter. Find your next great read.',
        'Welcome to the newsletter', 'Good books. Fresh perspectives.', content,
        support_email=support_email, contact_url=contact_url, privacy_url=privacy_url,
        footer_note='You received this welcome because you subscribed to the DocoDive newsletter.',
        security_note=False)
    return {'subject': 'Welcome to DocoDive', 'text': email_text(html), 'html': html}
