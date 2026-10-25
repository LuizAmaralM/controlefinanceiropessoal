from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sqlite3

from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "financas.db"

app = Flask(__name__)
app.secret_key = "troque-esta-chave-antes-de-publicar"

CATEGORIAS = [
    "Salário", "Alimentação", "Transporte", "Estudos", "Lazer",
    "Saúde", "Casa", "Investimentos", "Outros",
]


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def iniciar_banco():
    with conectar() as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS movimentacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL CHECK (tipo IN ('receita', 'despesa')),
                descricao TEXT NOT NULL,
                categoria TEXT NOT NULL,
                valor_centavos INTEGER NOT NULL CHECK (valor_centavos > 0),
                data TEXT NOT NULL
            )
        """)


def centavos_do_form(valor_texto):
    # Aceita valores como 12,50 ou 12.50; não usa float para dinheiro.
    normalizado = valor_texto.strip().replace("R$", "").replace(" ", "")
    if "," in normalizado:
        normalizado = normalizado.replace(".", "").replace(",", ".")
    try:
        valor = Decimal(normalizado)
    except InvalidOperation as erro:
        raise ValueError("Digite um valor válido, como 12,50.") from erro
    if valor <= 0 or valor.as_tuple().exponent < -2:
        raise ValueError("O valor deve ser positivo e ter no máximo duas casas decimais.")
    return int(valor * 100)


def formatar_reais(centavos):
    reais = Decimal(centavos) / 100
    return f"R$ {reais:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@app.template_filter("reais")
def reais_filter(centavos):
    return formatar_reais(centavos)


@app.route("/", methods=["GET"])
def index():
    hoje = date.today()
    mes = request.args.get("mes", hoje.strftime("%Y-%m"))
    try:
        ano, numero_mes = map(int, mes.split("-"))
        if not 1 <= numero_mes <= 12 or not 2000 <= ano <= 2100:
            raise ValueError
        inicio = date(ano, numero_mes, 1).isoformat()
        fim = date(ano + (numero_mes == 12), numero_mes % 12 + 1, 1).isoformat()
    except ValueError:
        mes = hoje.strftime("%Y-%m")
        inicio = date(hoje.year, hoje.month, 1).isoformat()
        fim = date(hoje.year + (hoje.month == 12), hoje.month % 12 + 1, 1).isoformat()

    with conectar() as conexao:
        movimentacoes = conexao.execute(
            "SELECT * FROM movimentacoes WHERE data >= ? AND data < ? ORDER BY data DESC, id DESC",
            (inicio, fim),
        ).fetchall()

    receitas = sum(m["valor_centavos"] for m in movimentacoes if m["tipo"] == "receita")
    despesas = sum(m["valor_centavos"] for m in movimentacoes if m["tipo"] == "despesa")
    return render_template(
        "index.html", movimentacoes=movimentacoes, mes=mes,
        receitas=receitas, despesas=despesas, saldo=receitas - despesas,
        categorias=CATEGORIAS,
    )


@app.route("/adicionar", methods=["POST"])
def adicionar():
    tipo = request.form.get("tipo", "")
    descricao = request.form.get("descricao", "").strip()
    categoria = request.form.get("categoria", "")
    data_mov = request.form.get("data", "")
    try:
        valor_centavos = centavos_do_form(request.form.get("valor", ""))
        date.fromisoformat(data_mov)
        if tipo not in {"receita", "despesa"}:
            raise ValueError("Escolha receita ou despesa.")
        if categoria not in CATEGORIAS:
            raise ValueError("Escolha uma categoria válida.")
        if not descricao or len(descricao) > 100:
            raise ValueError("A descrição deve ter entre 1 e 100 caracteres.")
    except ValueError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("index"))

    with conectar() as conexao:
        conexao.execute(
            "INSERT INTO movimentacoes (tipo, descricao, categoria, valor_centavos, data) VALUES (?, ?, ?, ?, ?)",
            (tipo, descricao, categoria, valor_centavos, data_mov),
        )
    flash("Movimentação adicionada.", "sucesso")
    return redirect(url_for("index", mes=data_mov[:7]))


@app.route("/excluir/<int:movimentacao_id>", methods=["POST"])
def excluir(movimentacao_id):
    with conectar() as conexao:
        conexao.execute("DELETE FROM movimentacoes WHERE id = ?", (movimentacao_id,))
    flash("Movimentação excluída.", "sucesso")
    return redirect(url_for("index"))


iniciar_banco()

if __name__ == "__main__":
    # A aplicação fica acessível apenas neste computador.
    app.run(host="127.0.0.1", port=5000, debug=True)
