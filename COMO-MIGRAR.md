# 🛒 Multi-Loja — um servidor só pra todas as lojas da feira

Agora 1 site só hospeda várias lojas. Cada loja vira uma pasta dentro de
`lojas/`, e o endereço dela é `/nome-da-pasta`.

```
loja-flask-multi/
├── app.py
├── requirements.txt
├── Procfile
├── templates/
│   ├── home.html      ← lista todas as lojas (página inicial "/")
│   ├── index.html      ← site de cada loja
│   └── admin.html       ← painel de edição de cada loja
└── lojas/
    ├── leoes/
    │   ├── loja_data.json
    │   └── uploads/         ← fotos só dessa loja
    ├── tigres/
    │   ├── loja_data.json
    │   └── uploads/
    └── ... (uma pasta por time)
```

## Já vem uma loja pronta pra você ver o exemplo

A pasta `lojas/skz-breakfast/` já está com os dados reais da sua loja
(nome, slogan, cardápio, cores). Acesse `seusite.com/skz-breakfast/admin`
pra ver e editar. Só falta você subir as fotos de novo pelo painel — eu não
tenho os arquivos de imagem em si, só os textos que você me mandou.

Se quiser, pode renomear a pasta `skz-breakfast` pra outro nome (isso muda
o endereço do site) — só não use espaço ou acento no nome da pasta.

## Como criar as outras 9 lojas (o jeito mais fácil)

1. **Copie** a pasta `lojas/skz-breakfast` inteira.
2. **Cole** dentro de `lojas/` com um nome novo, por exemplo `lojas/leoes`.
3. Abra `lojas/leoes/loja_data.json` num editor de texto e troque os textos
   (nome da loja, slogan, cardápio) pelo conteúdo daquele time.
4. Apague os arquivos que estiverem em `lojas/leoes/uploads/` (são da loja
   que você copiou) e suba as fotos certas pelo `/leoes/admin`.
5. Repita para os outros times.

## Como migrar projetos antigos que já tinha pronto

Para cada um dos seus 10 projetos antigos (cada um com seu próprio `app.py`,
`loja_data.json` e `static/uploads/`):

1. Crie uma pasta dentro de `lojas/` com o nome/apelido do time, por exemplo
   `lojas/leoes/`. Esse nome vira o endereço: `seusite.com/leoes`.
   - Use só letras minúsculas, sem espaço ou acento (ex: `leoes`, não `Leões`).
2. Copie o `loja_data.json` daquele projeto antigo para dentro dessa pasta:
   `lojas/leoes/loja_data.json`
3. Copie todo o conteúdo de `static/uploads/` daquele projeto antigo para:
   `lojas/leoes/uploads/`
4. Repita para os outros 9 times.

Se uma loja ainda não existia antes, é só criar a pasta vazia
(`lojas/aguias/`) — ao acessar `/aguias/admin` pela primeira vez, ela é
criada automaticamente com o conteúdo padrão.

## Como rodar local

```
python app.py
```

- Página inicial com a lista de todas as lojas: `http://localhost:5000/`
- Site de uma loja: `http://localhost:5000/leoes/`
- Admin de uma loja: `http://localhost:5000/leoes/admin`

## Como publicar no Render

Igual ao processo de antes — um único repositório no GitHub com essa
estrutura completa (incluindo as fotos dentro de `lojas/*/uploads/`), um
único Web Service no Render, comando de start `gunicorn app:app`.

## Importante
- Cada loja só vê e edita os próprios dados — uma não consegue acessar nem
  sobrescrever a foto/admin de outra.
- As mesmas regras de antes continuam valendo: teste tudo local antes de
  subir, suba as imagens pro GitHub junto com o código, e evite editar pelo
  admin já no site publicado no Render (o disco se apaga quando o serviço
  reinicia no plano grátis).
