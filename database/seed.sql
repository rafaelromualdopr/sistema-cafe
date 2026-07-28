-- Dados minimos para testar a V1. Opcional.
insert into events (name, event_date, is_open)
select 'Evento de teste', current_date, true
where not exists (select 1 from events where is_open);

insert into products (name, category, price) values
  ('Cafe',            'Bebidas',   3.00),
  ('Cafe com leite',  'Bebidas',   4.00),
  ('Cappuccino',      'Bebidas',   4.00),
  ('Pao de queijo',   'Salgados',  4.00),
  ('Bolo',            'Doces',     6.00),
  ('Refrigerante',    'Bebidas'    4.00),
  ('Empada',          'Salgados'   5.00),
  ('Água',            'Bebidas'    4.00),
on conflict do nothing;
