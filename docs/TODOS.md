# TODO

## Concluido (V1)
- [x] Estrutura do projeto e conexao com o Supabase
- [x] Schema, RLS e funcao create_order
- [x] CRUD de Produtos
- [x] Abrir e fechar evento
- [x] Area do Cliente: cardapio, carrinho, pedido e resumo
- [x] Fila da Producao com atualizacao automatica
- [x] Pagamentos e fechamento de caixa
- [x] Deploy no Streamlit Community Cloud

## Proximos
- [ ] Dashboard do evento (pedidos por hora, itens mais pedidos)
- [ ] Controle de estoque
- [ ] Relatorios exportaveis
- [ ] PIX e QR Code PIX
- [ ] Lista de salas cadastravel (hoje e texto livre)

## Controle de presenca - Mutirao de Pizza (22/08/2026)
- [x] Tabela attendances, RLS e funcoes de check-in/check-out
- [x] Model, repository e service de presenca
- [x] Pagina publica de check-in / check-out com GPS
- [x] Painel da coordenacao: filtros, aprovar/reprovar, alerta de aparelho
- [x] Exportacao CSV para a planilha de apuracao
- [ ] Rodar `database/attendance.sql` no Supabase
- [ ] Substituir as coordenadas aproximadas em `app/utils/geo.py` pelas exatas do salao
- [ ] `pip install -r requirements.txt` (nova dependencia: streamlit-js-eval)
- [ ] Gerar o QR Code apontando para a URL da pagina `/presenca`
- [ ] Teste no celular, no local, antes do evento

Fora do V1 do mutirao: ranking em tela, multi-evento, encerramento automatico de sessao.

