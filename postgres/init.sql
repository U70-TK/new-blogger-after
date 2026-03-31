-- Initialize database and a test user (idempotent)
DO
$do$
BEGIN
	IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'microblog') THEN
		CREATE USER microblog WITH PASSWORD 'microblogpass';
	END IF;
	IF NOT EXISTS (SELECT FROM pg_database WHERE datname = 'microblog') THEN
		CREATE DATABASE microblog;
	END IF;
	GRANT ALL PRIVILEGES ON DATABASE microblog TO microblog;
END
$do$;
