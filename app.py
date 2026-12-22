from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory, abort
import json
import os
import re
import unicodedata
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-change-me')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOJAS_DIR = os.path.join(BASE_DIR, 'lojas')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'}

os.makedirs(LOJAS_DIR, exist_ok=True)

DEFAULT_DATA = {
    "nome_loja": "Minha Loja",
    "slogan": "Bem-vindo à nossa loja!",
    "quem_somos": "Conte aqui um pouco sobre a sua loja.",
    "logo": "",
    "banner": "",
    "cor_primaria": "#faf37a",
    "cor_secundaria": "#f5acd6",
    "cor_destaque": "#7ab2f2",
    "cor_fundo": "#F9CEE0",
    "cor_texto": "#a6eaf3",
    "fonte": "Poppins",
    "cardapio": [],
    "horario": ""
}


# ───────────────────────── Helpers de loja (multi-tenant) ─────────────────────────

def listar_lojas():
    """Lista os slugs (subpastas) existentes dentro de lojas/."""
    if not os.path.isdir(LOJAS_DIR):
        return []
    return sorted(
        nome for nome in os.listdir(LOJAS_DIR)
        if os.path.isdir(os.path.join(LOJAS_DIR, nome))
    )


def loja_existe(slug):
    return os.path.isdir(os.path.join(LOJAS_DIR, slug))


def pasta_loja(slug):
    return os.path.join(LOJAS_DIR, slug)


def pasta_uploads(slug):
    caminho = os.path.join(pasta_loja(slug), 'uploads')
    os.makedirs(caminho, exist_ok=True)
    return caminho


def arquivo_dados(slug):
    return os.path.join(pasta_loja(slug), 'loja_data.json')


def load_data(slug):
    caminho = arquivo_dados(slug)
    if os.path.exists(caminho):
        with open(caminho, 'r', encoding='utf-8') as f:
            return json.load(f)
    return DEFAULT_DATA.copy()


def save_data(slug, data):
    os.makedirs(pasta_loja(slug), exist_ok=True)
    with open(arquivo_dados(slug), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def exigir_loja(slug):
    if not loja_existe(slug):
        abort(404)


def slugify(texto):
    """Transforma 'Loja dos Leões!' em 'loja-dos-leoes' (sem espaço/acento)."""
    texto = (texto or '').strip().lower()
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('ascii')
    texto = re.sub(r'[^a-z0-9]+', '-', texto)
    texto = re.sub(r'-+', '-', texto).strip('-')
    return texto or 'loja'


# ───────────────────────────────── Rotas ─────────────────────────────────

@app.route('/')
def home():
    lojas = []
    for slug in listar_lojas():
        data = load_data(slug)
        lojas.append({
            'slug': slug,
            'nome': data.get('nome_loja', slug),
            'logo': data.get('logo', ''),
        })
    return render_template('home.html', lojas=lojas)


@app.route('/nova-loja', methods=['POST'])
def nova_loja():
    nome = request.form.get('nome_loja', '').strip()
    if not nome:
        return redirect(url_for('home'))

    slug_base = slugify(nome)
    slug = slug_base
    contador = 2
    while loja_existe(slug):
        slug = f"{slug_base}-{contador}"
        contador += 1

    data = DEFAULT_DATA.copy()
    data['nome_loja'] = nome
    save_data(slug, data)

    return redirect(url_for('admin', slug=slug))


@app.route('/<slug>/')
def index(slug):
    exigir_loja(slug)
    data = load_data(slug)
    categorias = {}
    for item in data.get('cardapio', []):
        cat = item.get('categoria', 'Geral')
        categorias.setdefault(cat, []).append(item)
    return render_template('index.html', data=data, categorias=categorias, slug=slug)


@app.route('/<slug>/admin')
def admin(slug):
    exigir_loja(slug)
    data = load_data(slug)
    return render_template('admin.html', data=data, slug=slug)


@app.route('/<slug>/salvar', methods=['POST'])
def salvar(slug):
    exigir_loja(slug)
    data = load_data(slug)

    campos = ['nome_loja', 'slogan', 'quem_somos', 'cor_primaria', 'cor_secundaria',
              'cor_destaque', 'cor_fundo', 'cor_texto', 'fonte',
              'whatsapp', 'instagram', 'endereco', 'horario']
    for campo in campos:
        if campo in request.form:
            data[campo] = request.form[campo]

    if 'logo' in request.files:
        file = request.files['logo']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename('logo_' + file.filename)
            file.save(os.path.join(pasta_uploads(slug), filename))
            data['logo'] = filename

    if 'banner' in request.files:
        file = request.files['banner']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename('banner_' + file.filename)
            file.save(os.path.join(pasta_uploads(slug), filename))
            data['banner'] = filename

    save_data(slug, data)
    return redirect(url_for('admin', slug=slug))


@app.route('/<slug>/salvar_cardapio', methods=['POST'])
def salvar_cardapio(slug):
    exigir_loja(slug)
    data = load_data(slug)
    cardapio_json = request.form.get('cardapio_json', '[]')
    try:
        cardapio = json.loads(cardapio_json)

        # Preserva a imagem de produtos que não receberam um novo arquivo
        # nesta gravação específica.
        imagens_atuais = {
            str(p.get('id')): p.get('imagem', '')
            for p in data.get('cardapio', [])
        }

        for i, item in enumerate(cardapio):
            item_id = str(item.get('id'))
            field_name = f'img_{item_id}'
            nova_imagem_enviada = False
            if field_name in request.files:
                file = request.files[field_name]
                if file and file.filename and allowed_file(file.filename):
                    filename = secure_filename(f'produto_{item_id}_{file.filename}')
                    file.save(os.path.join(pasta_uploads(slug), filename))
                    cardapio[i]['imagem'] = filename
                    nova_imagem_enviada = True
            if not nova_imagem_enviada:
                cardapio[i]['imagem'] = imagens_atuais.get(item_id, item.get('imagem', ''))

        data['cardapio'] = cardapio
        save_data(slug, data)
    except json.JSONDecodeError:
        pass
    return redirect(url_for('admin', slug=slug) + '#cardapio')


@app.route('/<slug>/upload_produto_img', methods=['POST'])
def upload_produto_img(slug):
    exigir_loja(slug)
    if 'imagem' not in request.files:
        return jsonify({'erro': 'Nenhum arquivo'}), 400
    file = request.files['imagem']
    produto_id = request.form.get('id', 'novo')
    if file and allowed_file(file.filename):
        filename = secure_filename(f'produto_{produto_id}_{file.filename}')
        file.save(os.path.join(pasta_uploads(slug), filename))
        return jsonify({
            'filename': filename,
            'url': url_for('uploaded_file', slug=slug, filename=filename),
        })
    return jsonify({'erro': 'Arquivo inválido'}), 400


@app.route('/<slug>/resetar')
def resetar(slug):
    exigir_loja(slug)
    save_data(slug, DEFAULT_DATA.copy())
    return redirect(url_for('admin', slug=slug))


@app.route('/uploads/<slug>/<filename>')
def uploaded_file(slug, filename):
    exigir_loja(slug)
    return send_from_directory(pasta_uploads(slug), filename)


if __name__ == '__main__':
    app.run(debug=True)
