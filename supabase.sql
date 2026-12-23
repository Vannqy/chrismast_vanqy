-- Dán toàn bộ vào Supabase > SQL Editor > Run (chạy một lần)
create table public.letters (
  id bigint generated always as identity primary key,
  recipient text not null,
  message text not null check (char_length(btrim(message)) between 1 and 2000),
  created_at timestamptz not null default now()
);
create index on public.letters (recipient);

-- Khoá công khai không đọc/ghi được; chỉ app (secret key) truy cập
alter table public.letters enable row level security;
revoke all on public.letters from anon, authenticated;
grant usage on schema public to service_role;
grant select, insert on public.letters to service_role;

-- Tối đa 10 lá mỗi người, kể cả khi nhiều người gửi cùng lúc
create function public.limit_letters() returns trigger language plpgsql as $$
begin
  perform pg_advisory_xact_lock(hashtext(new.recipient));
  if (select count(*) from public.letters where recipient = new.recipient) >= 10 then
    raise exception 'mailbox_full';
  end if;
  return new;
end $$;
create trigger limit_letters before insert on public.letters
  for each row execute function public.limit_letters();
