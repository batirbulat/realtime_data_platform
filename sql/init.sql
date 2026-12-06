CREATE TABLE IF NOT EXISTS raw_recentchange (
    event_id    uuid PRIMARY KEY,
    event_ts    timestamptz NOT NULL,
    wiki        text,
    event_type  text,
    title       text,
    user_name   text,
    is_bot      boolean,
    server_name text,
    loaded_at   timestamptz NOT NULL DEFAULT now()
);