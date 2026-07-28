-- ============================================================================
-- Sistema Cafe - schema inicial (V1 Autoatendimento)
-- Executar no SQL Editor do Supabase. O script e idempotente.
-- ============================================================================

create extension if not exists pgcrypto;

-- ----------------------------------------------------------------------------
-- Enums: producao e pagamento sao eixos independentes.
-- Um pedido pode estar finalizado e ainda pendente de pagamento.
-- ----------------------------------------------------------------------------
do $$ begin
  create type order_status as enum ('em_espera', 'em_producao', 'finalizado', 'cancelado');
exception when duplicate_object then null; end $$;

do $$ begin
  create type payment_status as enum ('pendente', 'pago');
exception when duplicate_object then null; end $$;

-- ----------------------------------------------------------------------------
-- events: escopo de cada evento da igreja. Da sentido ao Dashboard e aos
-- Relatorios da V2 e permite reiniciar a numeracao dos pedidos a cada evento.
-- ----------------------------------------------------------------------------
create table if not exists events (
  id                 uuid primary key default gen_random_uuid(),
  name               text not null check (length(trim(name)) between 2 and 80),
  event_date         date not null default current_date,
  is_open            boolean not null default true,
  last_order_number  integer not null default 0,
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now(),
  created_by         uuid references auth.users (id)
);

-- Apenas um evento aberto por vez: evita pedido cair no evento errado.
create unique index if not exists events_single_open_idx on events ((is_open)) where is_open;

-- ----------------------------------------------------------------------------
-- products: catalogo. Produto nunca e excluido, apenas desativado, porque os
-- pedidos historicos referenciam o registro.
-- ----------------------------------------------------------------------------
create table if not exists products (
  id          uuid primary key default gen_random_uuid(),
  name        text not null check (length(trim(name)) between 2 and 60),
  category    text not null default 'Geral',
  price       numeric(10, 2) not null check (price > 0),
  is_active   boolean not null default true,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  created_by  uuid references auth.users (id)
);

create unique index if not exists products_name_unique_idx on products (lower(trim(name)));
create index if not exists products_active_idx on products (is_active, category, name);

-- ----------------------------------------------------------------------------
-- orders: cliente sem login, identificado por nome + equipe + sala de entrega.
-- ----------------------------------------------------------------------------
create table if not exists orders (
  id              uuid primary key default gen_random_uuid(),
  event_id        uuid not null references events (id) on delete restrict,
  order_number    integer not null,
  customer_name   text not null check (length(trim(customer_name)) between 2 and 60),
  team            text not null,
  room            text not null,
  order_status    order_status not null default 'em_espera',
  payment_status  payment_status not null default 'pendente',
  total           numeric(10, 2) not null default 0 check (total >= 0),
  notes           text,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now(),
  created_by      uuid references auth.users (id),
  constraint orders_number_per_event_unique unique (event_id, order_number)
);

create index if not exists orders_queue_idx on orders (event_id, order_status, created_at);
create index if not exists orders_payment_idx on orders (event_id, payment_status);

-- ----------------------------------------------------------------------------
-- order_items: nome e preco sao copiados no momento do pedido. Alterar o
-- catalogo depois nao pode reescrever o historico nem o valor ja cobrado.
-- ----------------------------------------------------------------------------
create table if not exists order_items (
  id            uuid primary key default gen_random_uuid(),
  order_id      uuid not null references orders (id) on delete cascade,
  product_id    uuid not null references products (id) on delete restrict,
  product_name  text not null,
  unit_price    numeric(10, 2) not null check (unit_price > 0),
  quantity      integer not null check (quantity > 0),
  subtotal      numeric(10, 2) generated always as (unit_price * quantity) stored,
  constraint order_items_product_unique unique (order_id, product_id)
);

create index if not exists order_items_order_idx on order_items (order_id);

-- ----------------------------------------------------------------------------
-- Triggers
-- ----------------------------------------------------------------------------
create or replace function set_updated_at() returns trigger as $$
begin
  new.updated_at := now();
  return new;
end;
$$ language plpgsql;

drop trigger if exists events_set_updated_at on events;
create trigger events_set_updated_at before update on events
  for each row execute function set_updated_at();

drop trigger if exists products_set_updated_at on products;
create trigger products_set_updated_at before update on products
  for each row execute function set_updated_at();

drop trigger if exists orders_set_updated_at on orders;
create trigger orders_set_updated_at before update on orders
  for each row execute function set_updated_at();

-- Numeracao sequencial por evento, atomica: o update trava a linha do evento,
-- entao dois clientes simultaneos nunca recebem a mesma senha.
-- security definer porque o cliente anonimo nao tem permissao de update em events.
create or replace function assign_order_number() returns trigger as $$
declare
  next_number integer;
  event_is_open boolean;
begin
  update events
     set last_order_number = last_order_number + 1
   where id = new.event_id
  returning last_order_number, is_open into next_number, event_is_open;

  if next_number is null then
    raise exception 'Evento inexistente.';
  end if;

  if not event_is_open then
    raise exception 'O evento esta fechado e nao aceita novos pedidos.';
  end if;

  new.order_number := next_number;
  return new;
end;
$$ language plpgsql security definer;

drop trigger if exists orders_assign_number on orders;
create trigger orders_assign_number before insert on orders
  for each row execute function assign_order_number();

-- ----------------------------------------------------------------------------
-- RLS
-- Cliente (anon): le o cardapio e o evento aberto, cria pedidos. Nao le pedidos
-- de terceiros - o resumo pos-envio usa o retorno do proprio insert.
-- Equipe/Administracao (authenticated): acesso completo.
-- ----------------------------------------------------------------------------
alter table events      enable row level security;
alter table products    enable row level security;
alter table orders      enable row level security;
alter table order_items enable row level security;

drop policy if exists events_read_open on events;
create policy events_read_open on events for select to anon using (is_open);

drop policy if exists events_staff_all on events;
create policy events_staff_all on events for all to authenticated using (true) with check (true);

drop policy if exists products_read_active on products;
create policy products_read_active on products for select to anon using (is_active);

drop policy if exists products_staff_all on products;
create policy products_staff_all on products for all to authenticated using (true) with check (true);

-- Pedidos: o cliente anonimo NAO recebe insert direto.
-- Motivo: (1) inserir pedido e itens em duas chamadas separadas deixa pedido sem
-- itens se a segunda falhar; (2) o PostgREST exige policy de select para devolver
-- a linha criada, o que exporia os pedidos de todos os participantes.
-- A etapa "Pedidos" vai criar a funcao create_order(...) security definer, que
-- grava pedido + itens na mesma transacao e devolve apenas o resumo do proprio
-- pedido. Ate la, somente a Equipe autenticada acessa estas tabelas.
drop policy if exists orders_insert_anon on orders;
drop policy if exists order_items_insert_anon on order_items;

drop policy if exists orders_staff_all on orders;
create policy orders_staff_all on orders for all to authenticated using (true) with check (true);

drop policy if exists order_items_staff_all on order_items;
create policy order_items_staff_all on order_items for all to authenticated using (true) with check (true);

-- ----------------------------------------------------------------------------
-- create_order: unico caminho pelo qual o cliente cria um pedido.
-- Grava pedido e itens na mesma transacao, valida o evento e os produtos, e
-- devolve somente o resumo do proprio pedido. security definer permite que o
-- cliente anonimo execute sem receber permissao de escrita nas tabelas.
--
-- p_items: [{"product_id": "uuid", "quantity": 2}, ...]
-- ----------------------------------------------------------------------------
create or replace function create_order(
  p_customer_name text,
  p_team          text,
  p_room          text,
  p_items         jsonb,
  p_notes         text default null
) returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_event_id     uuid;
  v_order        orders%rowtype;
  v_total        numeric(10, 2);
  v_itens_gravados integer;
begin
  if p_items is null or jsonb_array_length(p_items) = 0 then
    raise exception 'Selecione ao menos um item.';
  end if;

  select id into v_event_id from events where is_open limit 1;
  if v_event_id is null then
    raise exception 'Nenhum evento aberto no momento.';
  end if;

  insert into orders (event_id, customer_name, team, room, notes)
  values (
    v_event_id,
    trim(p_customer_name),
    trim(p_team),
    trim(p_room),
    nullif(trim(coalesce(p_notes, '')), '')
  )
  returning * into v_order;

  -- O preco e o nome sao lidos do catalogo agora e congelados no item.
  insert into order_items (order_id, product_id, product_name, unit_price, quantity)
  select v_order.id, p.id, p.name, p.price, (item ->> 'quantity')::integer
    from jsonb_array_elements(p_items) as item
    join products p on p.id = (item ->> 'product_id')::uuid
   where p.is_active;

  get diagnostics v_itens_gravados = row_count;
  if v_itens_gravados <> jsonb_array_length(p_items) then
    raise exception 'Algum produto selecionado nao esta mais disponivel.';
  end if;

  select coalesce(sum(subtotal), 0) into v_total
    from order_items where order_id = v_order.id;

  update orders set total = v_total where id = v_order.id;

  return jsonb_build_object(
    'id',            v_order.id,
    'order_number',  v_order.order_number,
    'customer_name', v_order.customer_name,
    'team',          v_order.team,
    'room',          v_order.room,
    'total',         v_total,
    'items', (
      select jsonb_agg(
               jsonb_build_object(
                 'product_name', product_name,
                 'quantity',     quantity,
                 'unit_price',   unit_price,
                 'subtotal',     subtotal
               ) order by product_name
             )
        from order_items where order_id = v_order.id
    )
  );
end;
$$;

revoke all on function create_order(text, text, text, jsonb, text) from public;
grant execute on function create_order(text, text, text, jsonb, text) to anon, authenticated;
