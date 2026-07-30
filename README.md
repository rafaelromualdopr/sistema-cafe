# Sistema Cafe

Autoatendimento para eventos da igreja. Streamlit + Supabase.

## Como rodar

Primeiro, copie `.env.example` para `.env` e preencha SUPABASE_URL e SUPABASE_KEY.

Depois, execute `run.bat` (duplo clique). Ele cria o ambiente virtual, instala as
dependencias e sobe o sistema.

Se preferir pelo terminal:

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe -m streamlit run app.py
```

Chamamos `venv\Scripts\python.exe` direto em vez de ativar o ambiente porque o
PowerShell bloqueia a execucao de scripts por padrao (`Activate.ps1`).

Passo a passo completo da configuracao: `docs/SETUP.md`.

## Banco

No SQL Editor do Supabase, execute nesta ordem:

1. `database/schema.sql` - tabelas, indices, triggers e RLS
2. `database/seed.sql` - dados de exemplo (opcional)

Depois, em Authentication > Users, crie os usuarios da Equipe e da Administracao.

## Estrutura

```
app.py                  navegacao e ponto de entrada
app/config/             configuracao tipada (.env / st.secrets)
app/core/               infraestrutura: Supabase, sessao, excecoes
app/models/             entidades e validacoes de formato
app/repositories/       unico ponto de acesso ao banco
app/services/           regras de negocio
app/components/         elementos de interface reutilizaveis
app/pages/              telas por area
app/utils/              funcoes genericas
database/               scripts SQL
```

Regra basica: pagina chama service, service chama repository, repository fala com o
Supabase. Nenhuma pagina acessa o banco diretamente.

## Areas

| Area | Acesso | Telas |
| --- | --- | --- |
| Cliente | publico, sem login | Cardapio |
| Producao | login | Fila de pedidos, Pagamentos |
| Administracao | login | Evento, Produtos |

## Testes

```powershell
venv\Scripts\python.exe -m pytest tests -q
```

Os testes usam repositorios falsos e nao tocam no banco.

## Documentacao

| Arquivo | Conteudo |
| --- | --- |
| `docs/SETUP.md` | configurar o Supabase e rodar na sua maquina |
| `docs/DEPLOY.md` | publicar e operar durante o evento |
| `docs/BUSINESS_RULES.md` | regras de negocio |
| `docs/DATABASE.md` | tabelas, RLS e a funcao create_order |
| `docs/ROADMAP.md` | o que vem depois da V1 |
