create table public.bot_sessions (
    chat_id bigint primary key,
    telegram_user_id bigint,
    username text,

    -- Identifies which journey this session belongs to.
    journey_id uuid not null default gen_random_uuid(),

    -- What response the bot currently expects.
    state text not null default 'awaiting_bus_number',

    bus_number text,
    wave integer,
    cgs text,
    bus_plate text,
    bus_ic text,
    bus_2ic text,
    passenger_count integer,

    details_confirmed boolean not null default false,
    checklist_started boolean not null default false,

    -- Index into the existing `steps` list in your bot.
    step_index integer not null default 0,

    -- Used while collecting checkpoint passenger count / mismatch reason.
    pending_step text,
    pending_actual_pax integer,
    pending_expected_pax integer,

    updated_at timestamptz not null default now()
);

create table public.checkpoints (
    id bigint generated always as identity primary key,
    journey_id uuid not null,
    chat_id bigint not null,
    bus_number text not null,
    step_key text not null,
    actual_pax integer not null,
    expected_pax integer not null,
    remark text,
    recorded_at timestamptz not null default now(),

    -- Prevent the same checkpoint being recorded twice for a journey.
    unique (journey_id, step_key)
);

create table public.processed_updates (
    update_id bigint primary key,
    processed_at timestamptz not null default now()
);

alter table public.bot_sessions enable row level security;
alter table public.checkpoints enable row level security;
alter table public.processed_updates enable row level security;