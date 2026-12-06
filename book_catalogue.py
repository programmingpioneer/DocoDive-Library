"""Related catalogue selections using published metadata and deliverable references."""


def related_pdf_books(cursor, category_id, book_id, author, language, accepts_pdf):
    if not category_id:
        return []
    cursor.execute(
        "SELECT d.id,d.title,d.author,c.level,d.image_url,d.telegram_link,"
        "COALESCE(d.download_count,0),COALESCE(d.view_count,0),d.slug "
        "FROM documents d JOIN categories c ON c.id=d.category_id "
        "WHERE d.approved=1 AND COALESCE(d.status,'approved')='approved' AND d.category_id=%s AND d.id<>%s "
        "AND COALESCE(d.resource_type,'pdf')='pdf' AND d.telegram_link IS NOT NULL AND d.telegram_link<>'' "
        "ORDER BY CASE WHEN LOWER(d.author)=NULLIF(NULLIF(LOWER(%s),'unknown'),'') THEN 1 ELSE 0 END DESC,"
        "CASE WHEN LOWER(d.language)=NULLIF(LOWER(%s),'') THEN 1 ELSE 0 END DESC,"
        "d.download_count DESC,d.id DESC LIMIT 16",
        (category_id, book_id, author or '', language or ''),
    )
    rows = [row for row in cursor.fetchall() if accepts_pdf(row[5])][:4]
    if not rows:
        return []
    ids = tuple(row[0] for row in rows)
    slots = ",".join(["%s"] * len(ids))
    cursor.execute("SELECT book_id,AVG(rating),COUNT(rating) FROM reviews WHERE book_id IN (" + slots + ") GROUP BY book_id", ids)
    ratings = {book: (round(float(value), 1), count) for book, value, count in cursor.fetchall() if value is not None}
    return [dict(id=row[0], title=row[1], author=row[2], level=row[3], image_url=row[4],
                 download_count=row[6], view_count=row[7], slug=row[8], resource_type="pdf",
                 avg_rating=ratings.get(row[0], (None, 0))[0], rating_count=ratings.get(row[0], (None, 0))[1])
            for row in rows]
