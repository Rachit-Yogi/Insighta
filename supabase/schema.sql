-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- Sources table
create table if not exists sources (
    id uuid default uuid_generate_v4() primary key,
    source_id text unique not null,
    source_name text not null,
    source_type text not null check (source_type in ('pdf', 'youtube')),
    original_filename text,
    video_url text,
    video_id text,
    status text default 'active',
    created_at timestamptz default now(),
    updated_at timestamptz default now()
);

-- Chat messages table
create table if not exists chat_messages (
    id uuid default uuid_generate_v4() primary key,
    session_id text not null,
    role text not null check (role in ('user', 'assistant')),
    content text not null,
    created_at timestamptz default now()
);

-- Chat sessions table
create table if not exists chat_sessions (
    id uuid default uuid_generate_v4() primary key,
    session_id text unique not null,
    title text,
    created_at timestamptz default now(),
    updated_at timestamptz default now()
);

-- Indexes
create index if not exists idx_chat_messages_session on chat_messages(session_id);
create index if not exists idx_sources_type on sources(source_type);
create index if not exists idx_sources_status on sources(status);

-- Row level security (optional, enable when auth is added)
-- alter table sources enable row level security;
-- alter table chat_messages enable row level security;
-- alter table chat_sessions enable row level security;
