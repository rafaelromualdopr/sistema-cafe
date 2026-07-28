# Configuracao do Supabase

## 1. Criar o projeto
1. Acesse https://supabase.com e crie uma conta.
2. "New project". Escolha um nome, uma senha para o banco (guarde) e a regiao
   mais proxima (South America - Sao Paulo).
3. Aguarde alguns minutos ate o projeto ficar pronto.

## 2. Pegar as credenciais
No painel do projeto: **Settings > API Keys**.

- **URL do projeto**: em Settings > API (algo como `https://abcd1234.supabase.co`)
- **Chave**: aba "API Keys" > secao **Publishable key** (`sb_publishable_...`)

Se o seu projeto ainda mostrar apenas as chaves antigas, use a aba
"Legacy API Keys" e copie a chave **anon**. As duas funcionam.

> Nunca use a chave `secret` / `service_role` no app: ela ignora o RLS.

## 3. Preencher o .env
Na raiz do projeto, copie `.env.example` para `.env` e preencha:

```
SUPABASE_URL=https://abcd1234.supabase.co
SUPABASE_KEY=sb_publishable_xxxxxxxx
APP_ENVIRONMENT=dev
```

O arquivo `.env` esta no `.gitignore` e nunca deve ir para o repositorio.

## 4. Criar as tabelas
No painel: **SQL Editor > New query**.

1. Cole todo o conteudo de `database/schema.sql` e clique em **Run**.
2. (Opcional) Repita com `database/seed.sql` para ter produtos de exemplo.

Confira em **Table Editor** se aparecem: `events`, `products`, `orders`, `order_items`.

## 5. Criar os usuarios da Equipe
No painel: **Authentication > Users > Add user > Create new user**.

- Preencha e-mail e senha.
- Marque **Auto Confirm User** (senao o usuario fica pendente de e-mail).

Crie um usuario para voce (Administracao) e um para a Equipe da cozinha.

## 6. Bloquear cadastro publico
Em **Authentication > Sign In / Providers > Email**, desative
**Allow new users to sign up**. Sem isso, qualquer pessoa com a chave publishable
poderia criar um login e virar Equipe.

## 7. Rodar o app
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Abra http://localhost:8501, entre com o usuario criado no passo 5 e cadastre os
produtos em Administracao > Produtos.

## O que voce precisa alterar no codigo
Apenas um arquivo: `app/utils/constants.py`.

- `TEAMS`: troque pela lista real de equipes da igreja.
- `PRODUCT_CATEGORIES`: ajuste se quiser outras categorias no cardapio.

Todo o resto e configuracao no painel do Supabase ou no `.env`.

## Problemas comuns
- **"Configuracao ausente"**: o `.env` nao foi encontrado ou esta com nome errado.
  Ele precisa estar na mesma pasta do `app.py` e se chamar exatamente `.env`.
- **"E-mail ou senha invalidos"**: usuario criado sem "Auto Confirm User".
- **Lista de produtos vazia apos cadastrar**: o `schema.sql` nao foi executado por
  completo. Rode de novo, ele e seguro para repetir.
