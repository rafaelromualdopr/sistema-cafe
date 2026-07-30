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
order_status: em_espera -> em_producao -> finalizado
Cancelado e possivel a partir de em_espera e em_producao.
E possivel voltar um passo (finalizado -> em_producao -> em_espera) para desfazer
um toque errado.

payment_status: pendente -> pago, com estorno permitido.
Pagamento na entrega. Um pedido pode estar finalizado e ainda pendente de pagamento.
PIX na V2 altera apenas payment_status.

Pedido pago nao pode ser cancelado: e preciso estornar antes.
Pedido cancelado nao recebe pagamento.

## Concorrencia
Toda mudanca de situacao so grava se a situacao no banco ainda for a que a tela
mostrava. Se duas pessoas mexerem no mesmo pedido, a segunda recebe um aviso em
vez de sobrescrever a primeira.

## Produtos
Produto nunca e excluido, apenas desativado, porque pedidos antigos o referenciam.
Nome unico, sem diferenciar maiusculas.
Preco sempre maior que zero.

## Evento
Apenas um evento aberto por vez.
Fechar o evento interrompe novos pedidos, mas a cobranca continua disponivel.

## Acesso
Cardapio e publico, sem login.
Producao e Administracao usam Supabase Auth com RLS.
