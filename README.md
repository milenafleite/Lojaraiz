# Loja Raiz — Plataforma Multi-Loja em Flask

Um único servidor Flask que hospeda várias lojas de uma feira escolar: cada loja tem sua página pública, seu cardápio e seu painel administrativo, acessados por endereço próprio (`/nome-da-loja` e `/nome-da-loja/admin`).

**▶ Demo ao vivo:** https://lojaraiz.onrender.com/

## Funcionalidades

- Página inicial listando todas as lojas da feira
- Página pública de cada loja com cardápio e identidade visual própria
- Painel administrativo para editar dados da loja, cardápio e fotos dos produtos
- Criação de novas lojas pela interface, sem mexer no código
- Upload de imagens de produtos com nomes de arquivo seguros
- Dados de cada loja isolados em sua própria pasta (`lojas/<slug>/loja_data.json`)

## Tecnologias

- **Python + Flask** — backend e rotas
- **HTML, CSS e JavaScript** — páginas públicas e painel admin
- **JSON** — persistência dos dados de cada loja
- **Gunicorn** — servidor de produção

## Como rodar localmente

```bash
pip install -r requirements.txt
python app.py
```

Em produção, defina a variável de ambiente `SECRET_KEY` com um valor próprio e secreto.

## Estrutura

```
├── app.py               # Backend Flask (rotas públicas e admin)
├── requirements.txt
├── Procfile
├── templates/
│   ├── home.html        # Lista de lojas
│   ├── index.html       # Página de cada loja
│   └── admin.html       # Painel de edição
└── lojas/
    └── <slug>/
        ├── loja_data.json
        └── uploads/     # Fotos dos produtos da loja
```

Projeto desenvolvido por [Milena Leite](https://github.com/milenafleite) para a feira do Colégio Raiz.
