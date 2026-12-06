"""Owner-only access management using a valid Studio session."""
from datetime import timedelta
import re
from flask import abort, flash, redirect, render_template, request, url_for
from .security import identity, owner_required
from email_design import build_invitation_email
from newsletter_presentation import newsletter_site_base
from team_workspace import IDLE_TIMEOUT, TeamError

SESSION_WORKSPACES = {'studio': 'Admin Studio', 'support': 'Official Support'}
SESSION_REASONS = {
    'open': 'Open', 'timeout': 'Timed out', 'logout': 'Signed out',
    'revoked': 'Access revoked', 'credentials_changed': 'Credentials changed',
}


def add_team_management(bp, app, svc):
    def workspace():
        owner_required()
        service = app.extensions.get('team_workspace')
        if service is None:
            abort(503)
        return service

    def pending_invitations(service):
        return service.store.query(
            'SELECT token_hash,email,roles,expires_at FROM team_invitations '
            'WHERE accepted_at IS NULL AND revoked_at IS NULL AND expires_at>%s '
            'ORDER BY created_at DESC LIMIT 100',
            (service.clock(),),
        )

    @bp.route('/support-team', methods=['GET', 'POST'])
    @svc['limiter'].limit('6 per minute', methods=['POST'])
    def support_team():
        service = workspace()
        if request.method == 'POST':
            invite_page = url_for('admin.support_team', view='invite') if request.args.get('view') == 'invite' else url_for('admin.support_team')
            email = request.form.get('email', '').strip().lower()
            roles = request.form.getlist('roles')
            if roles and roles != ['support']:
                abort(403)
            actor = identity()['id']
            try:
                origin = newsletter_site_base(app.config.get('PUBLIC_SITE_URL'))
                token = service.invite(actor, email, ['support'])
            except ValueError:
                flash('Invitation email is temporarily unavailable. Try again later.', 'danger')
                return redirect(invite_page)
            except TeamError as error:
                if request.args.get('view') == 'invite' and error.status == 400:
                    return render_template('admin/support_team.html', team_view='invite',
                                           invitations=pending_invitations(service),
                                           invite_error=str(error), invite_email=email[:254]), 400
                flash(str(error), 'danger')
                return redirect(invite_page)
            link = origin + url_for('team.accept_invite', token=token)
            content = build_invitation_email(link, ['support'])
            try:
                sent = svc['send_email_notification'](content['subject'], email, content['text'], html_body=content['html'])
            except Exception:
                sent = False
            if not sent:
                cancelled = service.revoke_invite(actor, service.digest(token))
                message = ('Invitation delivery failed. The link has been cancelled.' if cancelled
                           else 'Invitation delivery could not be confirmed. Check the current invitation status.')
                flash(message, 'danger')
            else:
                flash('Invitation sent. It expires in 48 hours.', 'success')
            return redirect(invite_page)
        view = request.args.get('view', '')
        if not view:
            view = 'sessions' if 'page' in request.args or 'days' in request.args else 'overview'
        if view not in ('overview', 'access', 'sessions', 'invite'):
            abort(404)
        days = request.args.get('days', 90, type=int)
        days = days if days in (30, 90) else 90

        if view == 'sessions':
            page = min(10000, max(1, request.args.get('page', 1, type=int)))
            area = request.args.get('workspace', '')
            reason = request.args.get('reason', '')
            filters = dict(
                workspace=area if area in SESSION_WORKSPACES else '',
                member=request.args.get('member', '').strip()[:100],
                reason=reason if reason in SESSION_REASONS else '',
            )
            activity = service.activity(days, (page - 1) * 25, **filters)
            return render_template('admin/support_team.html', team_view=view,
                                   activity=activity[:25], next_page=len(activity)>25, page=page, days=days,
                                   session_filters=filters, workspaces=SESSION_WORKSPACES, reasons=SESSION_REASONS)

        if view == 'invite':
            return render_template('admin/support_team.html', team_view=view,
                                   invitations=pending_invitations(service))
        grants = service.members()
        access_events = service.store.query(
            "SELECT event,actor_id,subject_id,created_at FROM team_events WHERE event IN "
            "('invitation_created','invitation_accepted','invitation_revoked','support_revoked',"
            "'studio_revoked','owner_transferred') ORDER BY id DESC LIMIT 50")
        if view == 'access':
            return render_template('admin/support_team.html', team_view=view, members=grants,
                                   owner_user_id=service.owner_id(), access_events=access_events)

        activity = service.activity(days)
        now = service.clock()
        session_counts = service.store.query(
            'SELECT COUNT(*) FROM team_sessions WHERE ended_at IS NULL AND expires_at>%s AND last_activity>%s',
            (now, now - IDLE_TIMEOUT), one=True)[0]
        snapshots = service.store.query(
            'SELECT DATE(created_at),COUNT(*) FROM team_sessions WHERE created_at>=%s '
            'GROUP BY DATE(created_at) ORDER BY DATE(created_at) LIMIT 90',
            ((now - timedelta(days=days - 1)).replace(hour=0, minute=0, second=0, microsecond=0),))
        invites = pending_invitations(service)
        stats = (len({row[0] for row in grants if row[4]}), len(invites), session_counts, sum(bool(row[4]) for row in grants))
        return render_template('admin/support_team.html', team_view=view, members=grants, invitations=invites,
                               activity=activity[:5], stats=stats, snapshots=snapshots, days=days,
                               owner_user_id=service.owner_id(), access_events=access_events,
                               workspaces=SESSION_WORKSPACES, reasons=SESSION_REASONS)


    @bp.post('/support-team/member/<int:uid>/revoke')
    @svc['limiter'].limit('10 per minute')
    def revoke_support(uid):
        service = workspace()
        try:
            service.revoke(identity()['id'], uid, 'support')
            flash('Support access revoked.', 'success')
        except TeamError as error:
            flash(str(error), 'danger')
        return redirect(url_for('admin.support_team', view='access'))

    @bp.post('/support-team/invitation/<token_hash>/cancel')
    @svc['limiter'].limit('10 per minute')
    def cancel_support_invite(token_hash):
        service = workspace()
        if not re.fullmatch(r'[0-9a-f]{64}', token_hash):
            abort(404)
        if service.revoke_invite(identity()['id'], token_hash):
            flash('Pending invitation cancelled.', 'success')
        else:
            flash('This invitation is no longer pending.', 'warning')
        return redirect(url_for('admin.support_team', view='invite'))
