"""Homepage presentation defaults, separate from measured database totals."""

COMMUNITY_COUNTER_START = 273839

# Keep community feedback without a book, and apply the public book detail
# eligibility rule to reviews with a book. The aliases are part of this scope.
PUBLIC_REVIEW_BOOK = "d.approved = 1 AND COALESCE(d.status, 'approved') = 'approved'"
PUBLIC_WRITTEN_REVIEWS = f"""
    FROM reviews r
    JOIN users u ON u.id = r.user_id
    LEFT JOIN documents d ON d.id = r.book_id
    WHERE (r.book_id IS NULL OR ({PUBLIC_REVIEW_BOOK}))
      AND r.comment IS NOT NULL AND TRIM(r.comment) != ''
"""


def homepage_recent_reviews(cursor):
    """Load the one displayed quote against current committed publication state."""
    cursor.execute(
        f"SELECT u.username, u.first_name, u.last_name, u.avatar_url, r.rating, r.comment "
        f"{PUBLIC_WRITTEN_REVIEWS} ORDER BY r.created_at DESC, r.id DESC LIMIT 1"
    )
    return [
        dict(username=username, full_name=" ".join(filter(None, (first, last))).strip() or username,
             avatar=avatar or "", rating=rating, comment=comment)
        for username, first, last, avatar, rating, comment in cursor.fetchall()
    ]


def community_display_count(registered_users):
    return COMMUNITY_COUNTER_START + max(0, int(registered_users or 0))


def homepage_review_cards(reviews):
    if reviews:
        return [dict(review) for review in reviews]
    comments = (
        'A place to find your next programming book and keep learning at your own pace.',
        'Explore the library, save a useful title and return whenever you are ready to read.',
        'Follow a learning path and discover books that help you practise along the way.',
    )
    return [dict(username='Sample', full_name=f'Sample reader {index}', avatar='',
                 rating=5, comment=comment, sample=True)
            for index, comment in enumerate(comments, 1)]
