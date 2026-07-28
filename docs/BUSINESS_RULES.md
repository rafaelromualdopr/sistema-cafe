# BUSINESS RULES

## Cliente
Clientes nao fazem login.
Identificacao do pedido: nome da pessoa + equipe (lista padrao) + sala de entrega.
Varios pedidos por pessoa sao permitidos.
Resumo exibido apos o envio do pedido.

## Pedido
Todo pedido pertence a um evento aberto.
Numeracao sequencial por evento, gerada pelo banco.
Nome e preco dos itens sao copiados no momento do pedido: alterar o cardapio
depois nao muda pedidos ja feitos.

## Status (dois eixos independentes)
order_status: em_espera -> em_producao -> finalizado (ou cancelado)
payment_status: pendente -> pago
Pagamento na entrega. Um pedido pode estar finalizado e ainda pendente de pagamento.
PIX na V2 altera apenas payment_status.

## Produtos
Produto nunca e excluido, apenas desativado, porque pedidos antigos o referenciam.
Nome unico, sem diferenciar maiusculas.
Preco sempre maior que zero.

## Acesso
Equipe e Administracao usam login (Supabase Auth) com RLS no banco.
