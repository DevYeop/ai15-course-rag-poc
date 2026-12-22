CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS course_rag_chunks (
    document text NOT NULL,
    page integer NOT NULL CHECK (page > 0),
    chunk integer NOT NULL CHECK (chunk > 0),
    body text NOT NULL CHECK (length(body) > 0),
    embedding vector(1536) NOT NULL,
    PRIMARY KEY (document, page, chunk)
);