"""Area do Cliente: cardapio, escolha dos itens e envio do pedido.

Tudo numa tela so, de proposito: o participante usa pelo celular, em pe, e cada
navegacao a mais e uma chance de desistir.
"""
from __future__ import annotations

import streamlit as st

from app.components.layout import page_header, show_error
from app.components.order_summary import render_order_summary
from app.core.exceptions import AppError
from app.core.session import (
    clear_cart,
    clear_last_order,
    get_cart,
    get_last_order,
    quantity_key,
    set_last_order,
)
from app.models.order import OrderRequest
from app.services.event_service import EventService
from app.services.order_service import OrderService
from app.services.product_service import ProductService
from app.utils.constants import TEAMS
from app.utils.formatters import format_brl

order_service = OrderService()


@st.cache_data(ttl=60, show_spinner=False)
def carregar_cardapio() -> list[dict]:
    """Cardapio em cache curto: dezenas de celulares reconsultando a cada toque
    sobrecarregariam o banco sem necessidade, e o catalogo quase nao muda."""
    return [
        {
            "id": produto.id,
            "name": produto.name,
            "category": produto.category,
            "price": produto.price,
        }
        for produto in ProductService().list_menu()
    ]


# Resumo do pedido recem-enviado tem prioridade sobre o cardapio.
pedido_enviado = get_last_order()
if pedido_enviado is not None:
    render_order_summary(pedido_enviado)
    if st.button("Fazer outro pedido", type="primary", use_container_width=True):
        clear_last_order()
        st.rerun()
    st.stop()

page_header("Cardapio", "Escolha os itens, informe seus dados e envie.")

try:
    evento = EventService().get_open()
    cardapio = carregar_cardapio() if evento else []
except AppError as exc:
    show_error(exc)
    st.stop()

if evento is None:
    st.info("Nenhum evento aberto no momento. Procure a equipe do cafe.")
    st.stop()

if not cardapio:
    st.info("O cardapio ainda nao foi montado. Procure a equipe do cafe.")
    st.stop()

st.caption(f"Evento: {evento.name}")

categoria_atual = ""
for item in cardapio:
    if item["category"] != categoria_atual:
        categoria_atual = item["category"]
        st.subheader(categoria_atual)

    coluna_nome, coluna_quantidade = st.columns([3, 1], vertical_alignment="center")
    coluna_nome.write(f"**{item['name']}**  \n{format_brl(item['price'])}")
    coluna_quantidade.number_input(
        "Quantidade",
        min_value=0,
        max_value=20,
        step=1,
        key=quantity_key(item["id"]),
        label_visibility="collapsed",
    )

ids_do_cardapio = [item["id"] for item in cardapio]
carrinho = get_cart(ids_do_cardapio)
precos = {item["id"]: item["price"] for item in cardapio}
total = sum(precos[product_id] * quantidade for product_id, quantidade in carrinho.items())

st.divider()

if not carrinho:
    st.info("Escolha ao menos um item para continuar.")
    st.stop()

st.subheader(f"Total: {format_brl(total)}")

with st.form("dados_do_pedido"):
    nome = st.text_input("Seu nome")
    coluna_equipe, coluna_sala = st.columns(2)
    equipe = coluna_equipe.selectbox("Equipe", TEAMS, index=None, placeholder="Selecione")
    sala = coluna_sala.text_input("Sala de entrega")
    observacoes = st.text_input("Observacoes (opcional)", placeholder="Sem acucar, por exemplo")
    enviar = st.form_submit_button("Enviar pedido", type="primary", use_container_width=True)

if enviar:
    pedido = OrderRequest(
        customer_name=nome,
        team=equipe or "",
        room=sala,
        items=carrinho,
        notes=observacoes,
    )
    try:
        resumo = order_service.place_order(pedido)
    except AppError as exc:
        show_error(exc)
    else:
        clear_cart(ids_do_cardapio)
        set_last_order(resumo)
        st.rerun()
