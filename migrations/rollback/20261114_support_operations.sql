-- Destructive rollback for the four new tables only. Retain/export workflow data
-- and obtain approval before running against any database with live records.
DROP TABLE IF EXISTS support_workflow_events;
DROP TABLE IF EXISTS support_tickets;
DROP TABLE IF EXISTS support_article_revisions;
DROP TABLE IF EXISTS support_articles;
