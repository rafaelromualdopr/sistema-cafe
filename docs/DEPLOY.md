# Publicar no Streamlit Community Cloud

O repositorio ja esta iniciado, com o primeiro commit feito na branch `main`.
O `.env` esta no `.gitignore` e nao vai para o GitHub: as credenciais sao
configuradas separadamente, na propria Streamlit Cloud.

## 1. Criar o repositorio no GitHub
Em https://github.com/new:

- Nome: `sistema-cafe`
- Visibilidade: **Private** (o plano gratuito permite 1 app privado)
- **Nao** marque "Add a README" nem "Add .gitignore" - ja existem aqui

## 2. Enviar o codigo
No terminal, dentro de `C:\Projects\sistema-cafe`:

```powershell
git remote add origin https://github.com/SEU_USUARIO/sistema-cafe.git
git push -u origin main
```

Na primeira vez o Git vai pedir login no GitHub pelo navegador.

Confira no GitHub se o arquivo `.env` **nao** aparece na listagem. Se aparecer,
pare e me avise antes de continuar.

## 3. Criar o app
Em https://share.streamlit.io:

1. Entre com a conta do GitHub e autorize o acesso aos repositorios privados.
2. "Create app" > "Deploy a public app from GitHub" (serve para privados tambem).
3. Preencha:
   - Repository: `SEU_USUARIO/sistema-cafe`
   - Branch: `main`
   - Main file path: `app.py`

## 4. Configurar as credenciais
Ainda na tela de criacao, abra **Advanced settings > Secrets** e cole:

```toml
SUPABASE_URL = "https://kjxjpiaitczffymuinmv.supabase.co"
SUPABASE_KEY = "sb_publishable_n_gNQwU7mDsj7QGQJBRG8w_7nB1O3IS"
APP_ENVIRONMENT = "prod"
```

O `settings.py` le `st.secrets` antes das variaveis de ambiente, entao nenhuma
linha de codigo muda entre a sua maquina e a nuvem.

Para alterar depois: Manage app > Settings > Secrets. Salvar reinicia o app.

## 5. Publicar
Clique em "Deploy". A primeira subida leva alguns minutos instalando as
dependencias. O endereco final fica no formato
`https://sistema-cafe-xxxx.streamlit.app`.

## Atualizacoes
Todo `git push` na branch `main` republica o app automaticamente.

## Limites do plano gratuito
- Cerca de 1 GB de memoria por app.
- **O app hiberna apos 12 horas sem acesso.** No dia do evento, abra o link
  uns 5 minutos antes de liberar para os participantes: o primeiro acesso
  depois da hibernacao demora cerca de 30 segundos.
- Sem dominio proprio. Para os participantes, gere um QR Code do endereco.
- 1 app privado. Apps adicionais precisam de repositorio publico.

## Antes de liberar para os participantes
- [ ] `database/schema.sql` executado no Supabase (a versao atual, com create_order)
- [ ] Cadastro publico desativado (Authentication > Sign In / Providers > Email)
- [ ] Usuarios da Equipe criados com "Auto Confirm User"
- [ ] Produtos cadastrados em Administracao > Produtos
- [ ] Evento aberto em Administracao > Evento
- [ ] Link aberto uns 5 minutos antes, para tirar o app da hibernacao
- [ ] QR Code do link impresso e nas mesas

## Durante o evento
- A Producao trabalha em **Producao > Fila de pedidos**, que se atualiza sozinha.
- A cobranca fica em **Producao > Pagamentos**.
- Pedido pago nao pode ser cancelado: estorne primeiro.

## Depois do evento
1. Feche o evento em **Administracao > Evento**. Isso interrompe novos pedidos.
2. Termine a cobranca em **Producao > Pagamentos**, escolhendo o evento na lista.
   O fechamento continua acessivel com o evento ja encerrado.
