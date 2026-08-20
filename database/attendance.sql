-- ============================================================================
-- Controle de presenca - Mutirao de Pizza IX EJC Paraiso
-- Executar no SQL Editor do Supabase, depois de schema.sql. O script e idempotente.
-- ============================================================================

create extension if not exists pgcrypto;

do $$ begin
  create type attendance_status as enum ('pendente', 'aprovado', 'reprovado');
exception when duplicate_object then null; end $$;

-- ----------------------------------------------------------------------------
-- attendances: um par entrada/saida. Idas e vindas geram varias linhas; a soma
-- por equipe e feita na planilha, fora do sistema.
--
-- Minutos e ponto NAO sao colunas: sao calculados na aplicacao. Se a regra de
-- 60 minutos mudar, nada precisa ser reprocessado no banco.
--
-- Latitude e longitude sao gravadas apenas como apoio a conferencia manual. GPS
-- de celular em ambiente fechado erra de 20 a 100 metros, entao a distancia
-- nunca invalida um registro automaticamente.
-- ----------------------------------------------------------------------------
create table if not exists attendances (
  id                    uuid primary key default gen_random_uuid(),
  name                  text not null check (length(trim(name)) between 2 and 60),
  team                  text not null,
  device_id             text not null,

  checkin_at            timestamptz not null default now(),
  checkout_at           timestamptz,

  checkin_lat           numeric(9, 6),
  checkin_lng           numeric(9, 6),
  checkin_accuracy_m    numeric(10, 2),
  checkin_distance_m    numeric(10, 2),

  checkout_lat          numeric(9, 6),
  checkout_lng          numeric(9, 6),
  checkout_accuracy_m   numeric(10, 2),
  checkout_distance_m   numeric(10, 2),

  status                attendance_status not null default 'pendente',
  created_at            timestamptz not null default now(),
  updated_at            timestamptz not null default now(),

  constraint attendances_period_valid check (checkout_at is null or checkout_at >= checkin_at)
);

-- Um aparelho so pode ter uma presenca em aberto por vez: o banco garante,
-- entao dois toques simultaneos no botao nao criam duas entradas.
create unique index if not exists attendances_one_open_per_device_idx
  on attendances (device_id) where checkout_at is null;

create index if not exists attendances_device_idx on attendances (device_id);
create index if not exists attendances_review_idx on attendances (status, checkin_at desc);

drop trigger if exists attendances_set_updated_at on attendances;
create trigger attendances_set_updated_at before update on attendances
  for each row execute function set_updated_at();

-- ----------------------------------------------------------------------------
-- RLS
-- O participante e anonimo e NAO recebe permissao direta na tabela: uma policy
-- de select para anon exporia a presenca de todo mundo, e a de update deixaria
-- qualquer um encerrar a sessao alheia. Todo o acesso publico passa pelas tres
-- funcoes security definer abaixo, que so enxergam o proprio device_id.
-- Coordenacao (authenticated): acesso completo.
-- ----------------------------------------------------------------------------
alter table attendances enable row level security;

drop policy if exists attendances_staff_all on attendances;
create policy attendances_staff_all on attendances for all to authenticated
  using (true) with check (true);

-- ----------------------------------------------------------------------------
-- attendance_open_session: presenca em aberto do proprio aparelho.
-- ----------------------------------------------------------------------------
create or replace function attendance_open_session(p_device_id text)
returns jsonb
language sql
security definer
set search_path = public
as $$
  select to_jsonb(a)
    from attendances a
   where a.device_id = p_device_id
     and a.checkout_at is null
   order by a.checkin_at desc
   limit 1;
$$;

-- ----------------------------------------------------------------------------
-- attendance_check_in: registra a entrada. GPS obrigatorio.
-- ----------------------------------------------------------------------------
create or replace function attendance_check_in(
  p_name        text,
  p_team        text,
  p_device_id   text,
  p_lat         numeric,
  p_lng         numeric,
  p_accuracy_m  numeric default null,
  p_distance_m  numeric default null
) returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_row attendances%rowtype;
begin
  if coalesce(trim(p_device_id), '') = '' then
    raise exception 'Nao foi possivel identificar o aparelho. Recarregue a pagina.';
  end if;

  if p_lat is null or p_lng is null then
    raise exception 'Permita o acesso a localizacao para registrar a presenca.';
  end if;

  if exists (
    select 1 from attendances
     where device_id = p_device_id and checkout_at is null
  ) then
    raise exception 'Este aparelho ja tem uma entrada em aberto.';
  end if;

  insert into attendances (
    name, team, device_id,
    checkin_lat, checkin_lng, checkin_accuracy_m, checkin_distance_m
  ) values (
    trim(p_name), trim(p_team), p_device_id,
    p_lat, p_lng, p_accuracy_m, p_distance_m
  )
  returning * into v_row;

  return to_jsonb(v_row);
end;
$$;

-- ----------------------------------------------------------------------------
-- attendance_check_out: encerra a sessao aberta do aparelho.
-- Sem encerramento automatico: quem nao registra a saida nao pontua.
-- ----------------------------------------------------------------------------
create or replace function attendance_check_out(
  p_device_id   text,
  p_lat         numeric,
  p_lng         numeric,
  p_accuracy_m  numeric default null,
  p_distance_m  numeric default null
) returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_row attendances%rowtype;
begin
  if p_lat is null or p_lng is null then
    raise exception 'Permita o acesso a localizacao para registrar a saida.';
  end if;

  update attendances
     set checkout_at          = now(),
         checkout_lat         = p_lat,
         checkout_lng         = p_lng,
         checkout_accuracy_m  = p_accuracy_m,
         checkout_distance_m  = p_distance_m
   where id = (
     select id from attendances
      where device_id = p_device_id and checkout_at is null
      order by checkin_at desc
      limit 1
   )
  returning * into v_row;

  if v_row.id is null then
    raise exception 'Nao ha entrada em aberto neste aparelho.';
  end if;

  return to_jsonb(v_row);
end;
$$;

revoke all on function attendance_open_session(text) from public;
revoke all on function attendance_check_in(text, text, text, numeric, numeric, numeric, numeric) from public;
revoke all on function attendance_check_out(text, numeric, numeric, numeric, numeric) from public;

grant execute on function attendance_open_session(text) to anon, authenticated;
grant execute on function attendance_check_in(text, text, text, numeric, numeric, numeric, numeric) to anon, authenticated;
grant execute on function attendance_check_out(text, numeric, numeric, numeric, numeric) to anon, authenticated;
