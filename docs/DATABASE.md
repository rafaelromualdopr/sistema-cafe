# DATABASE

Script completo: `database/schema.sql`.

## events
id, name, event_date, is_open, last_order_number, created_at, updated_at, created_by
Apenas um evento aberto por vez (indice unico parcial).

## products
id, name, category, price, is_active, created_at, updated_at, created_by
Indice unico em lower(trim(name)).

## orders
id, event_id, order_number, customer_name, team, room,
order_status, payment_status, total, notes, created_at, updated_at, created_by
Unico (event_id, order_number). Numero atribuido por trigger, de forma atomica.

## order_items
id, order_id, product_id, product_name, unit_price, quantity, subtotal (gerado)
product_name e unit_price sao copias do momento do pedido.

## RLS
anon: le cardapio ativo e evento aberto.
authenticated: acesso completo.
Criacao de pedido pelo cliente: funcao create_order(customer_name, team, room, items, notes),
security definer, com execute liberado para anon. Grava pedido e itens na mesma
transacao, valida evento aberto e produto ativo, congela nome e preco do item e
devolve apenas o resumo do proprio pedido.
