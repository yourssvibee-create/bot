-- shared social pool: post log, token rotations, account registry.

create table if not exists social_post_log (
  id          bigserial primary key,
  ts          timestamptz not null default now(),
  bot_id      text not null,
  platform    text not null,
  account_id  text,
  action      text not null,
  post_id     text,
  success     bool not null,
  error_code  text,
  error_msg   text,
  latency_ms  int,
  payload_hash text,
  raw_payload jsonb
);
create index if not exists social_post_log_bot_ts
  on social_post_log (bot_id, ts desc);
create index if not exists social_post_log_platform_ts
  on social_post_log (platform, success, ts desc);

create table if not exists social_token_rotations (
  id              bigserial primary key,
  ts              timestamptz not null default now(),
  bot_id          text not null,
  platform        text not null,
  account_id      text,
  rotation_type   text,
  old_expires_at  timestamptz,
  new_expires_at  timestamptz,
  success         bool not null,
  error           text
);
create index if not exists social_token_rotations_bot_platform_ts
  on social_token_rotations (bot_id, platform, ts desc);

create table if not exists social_account_registry (
  id                  bigserial primary key,
  bot_id              text not null,
  platform            text not null,
  account_handle      text,
  account_id          text,
  current_expires_at  timestamptz,
  status              text not null default 'healthy',
  last_post_at        timestamptz,
  posts_today         int not null default 0,
  notes               text,
  unique (bot_id, platform)
);
create index if not exists social_account_registry_expiry
  on social_account_registry (current_expires_at)
  where current_expires_at is not null;
