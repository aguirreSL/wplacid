# WPlacid.xet

Pintura colaborativa de pixels sobre o mapa mundial, em tempo real, inspirada no wplace.live e feita para a comunidade Cid Cidoso (XET).

![Mapa do Parque Ibirapuera com pixels pintados](docs/img/mapa.png)

Cada pixel é um quadrado de 20 x 20 metros em um grid sobre o mapa. O usuário começa com 1000 pixels de saldo, gasta um a cada quadrado pintado e recebe +1 a cada 30 segundos, até o limite da conta.

## Tecnologias

- Python 3.11 e Django 5.2
- Channels e Daphne (ASGI) para o WebSocket
- Redis para o grid, o saldo de pixels e a comunicação em tempo real
- PostgreSQL em produção e SQLite no desenvolvimento local, para usuários, sessões e favoritos
- Leaflet.js no mapa
- Whitenoise para os arquivos estáticos
- Railway para o deploy

## Como rodar localmente

É preciso ter Python 3.11 ou mais novo e um Redis em `127.0.0.1:6379`.

```bash
git clone https://github.com/aguirreSL/wplacid.git
cd wplacid
python3 -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
./start_local_daphne.sh
```

Depois abra http://127.0.0.1:8000 e crie uma conta em `/register/`.

![Tela de login](docs/img/login.png)

O script `start_local_daphne.sh` liga o modo debug, aplica as migrações, inicia a recarga de pixels em segundo plano e sobe o Daphne na porta 8000. Se o Redis não responder, ele tenta subir um contêiner `redis:7` pelo Docker. Sem Docker, inicie o Redis antes, por exemplo com `redis-server`.

Com o modo debug ligado, o banco é um `db.sqlite3` local e nenhuma outra configuração é necessária. Para mudar alguma variável, crie um `.env.local` na raiz, que o script carrega e o git ignora:

```bash
DJANGO_DEBUG=1
REDIS_URL=redis://127.0.0.1:6379
```

Para rodar os processos em terminais separados:

```bash
export DJANGO_DEBUG=1
python manage.py migrate
daphne -b 0.0.0.0 -p 8000 core.asgi:application   # terminal 1
python manage.py pixel_recharge                   # terminal 2
```

O `Makefile` tem atalhos para as mesmas tarefas: `make redis-up`, `make migrate`, `make daphne` e `make runserver`.

## Variáveis de ambiente

| Variável | Uso | Padrão |
|---|---|---|
| `DJANGO_DEBUG` | Liga o modo local com SQLite | desligado |
| `DJANGO_SECRET_KEY` | Chave secreta do Django, obrigatória em produção | chave insegura de desenvolvimento |
| `REDIS_URL` | Endereço do Redis | `redis://127.0.0.1:6379` |
| `DATABASE_URL` | Endereço do PostgreSQL, usado com o debug desligado | nenhum |

## Mapa do código

| Caminho | Conteúdo |
|---|---|
| `core/` | Configuração do Django, rotas HTTP (`urls.py`) e entrada ASGI (`asgi.py`) |
| `draw/consumers.py` | WebSocket: pintura, consulta de pixel, carga por região e saldo |
| `draw/views.py` | Páginas e endpoints HTTP: registro, login, perfil, favoritos, admin e backup |
| `draw/models.py` | Usuário e pixels favoritos |
| `draw/templates/draw/index.html` | Frontend do mapa, com todo o JavaScript |
| `draw/management/commands/` | Comandos `pixel_recharge` e `backup_grid` |
| `start.sh` | Script de deploy do Railway |
| `start_local_daphne.sh` | Script de desenvolvimento local |

Os outros scripts Python da raiz são utilitários avulsos. `backup_grid.py` faz backup e restauração do grid, `image_to_grid*.py` e `pixelart_converter.py` convertem uma imagem em pixels no mapa, e os demais (`draw_*_test.py`, `clear_*.py`, `check_redis_pixels.py`, `debug_exact_region.py`, `comprehensive_debug.py`, `test_backend_search.py`) foram usados para depuração.

## WebSocket

O frontend conversa com o servidor em `/ws/draw/`, com mensagens JSON. As coordenadas são inteiros do grid (`x`, `y`), e o formato antigo com `lat` e `lng` continua aceito.

| Mensagem | Efeito |
|---|---|
| `{"action": "get_pixels"}` | Devolve o saldo do usuário |
| `{"action": "load_region", "bounds": {...}}` | Devolve os pixels pintados na região visível |
| `{"action": "get_pixel_info", "x": 1, "y": 2}` | Devolve cor e autor de um pixel |
| `{"x": 1, "y": 2, "color": "#ff0000"}` | Pinta um pixel |
| `{"pixels": [{"x": 1, "y": 2, "color": "#ff0000"}]}` | Pinta vários pixels de uma vez |

A cor `transparent` apaga o pixel e também consome saldo. Cada pixel pintado é enviado a todos os clientes conectados. Os pixels só são carregados para a região visível e a partir de certo nível de zoom, o que evita trazer o grid inteiro.

## Ferramentas de desenho e atalhos

O menu de cores (tecla C) tem uma paleta de 80 cores, o seletor de cor livre e as ferramentas abaixo. Tudo o que as ferramentas desenham entra na seleção pendente e só é gravado ao salvar.

![Menu de cores aberto, com uma elipse na seleção e um retângulo cheio em pré-visualização](docs/img/ferramentas.png)

| Tecla | Ação |
|---|---|
| C | Abre e fecha o menu de cores |
| 0 a 9 | Seleciona a cor ligada ao número |
| T | Transparente, que apaga pixels já pintados e também consome saldo |
| P | Pincel: clique num pixel, ou segure Espaço e mova o mouse |
| L | Linha: clique no início e no fim |
| R | Retângulo: clique em dois cantos opostos |
| F | Retângulo cheio |
| O | Círculo ou elipse |
| G | Balde: pinta o pixel clicado e os vizinhos da mesma cor ligados a ele pelos lados |
| I | Conta-gotas: copia a cor de um pixel |
| B | Borracha, que remove pixels da seleção ainda não salva |
| S | Salva a seleção |
| Esc | Cancela a forma em andamento e, na segunda vez, a seleção |

O balde só age na área visível e dentro do saldo. Em área vazia, ele exige um contorno fechado.

Para trocar a cor de um número, clique no botão ⌨ do menu, escolha a cor e aperte o número. A escolha fica salva no navegador, e o link "Restaurar padrão" desfaz.

## Administração

Crie um administrador com `python manage.py createsuperuser`. Em ambientes sem terminal interativo, defina `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` e `DJANGO_SUPERUSER_PASSWORD` e rode `python create_superuser.py`.

O admin do Django fica em `/admin/`. A página `/admin/users/` edita o saldo e o limite de pixels de cada usuário e grava os valores no Redis, de forma que o mapa mostre o mesmo saldo. A página `/backup/` gera e baixa um backup do grid.

## Testes

```bash
python manage.py test
```

Os testes automáticos cobrem só o carregamento da página inicial. O roteiro de teste manual do mapa, dos atalhos e dos favoritos está em [TESTING.md](TESTING.md).

## Como contribuir

1. Abra uma issue descrevendo o problema ou a ideia.
2. Crie um branch a partir de `main` e faça a alteração.
3. Rode `python manage.py test` e o roteiro do [TESTING.md](TESTING.md) nas partes que você alterou.
4. Abra um pull request para `main`.

Não altere o `start.sh`, que é o script usado pelo Railway no deploy. O `.env.local` e a pasta `logs/` são locais e não devem ser commitados. O histórico de mudanças está em [CHANGELOG.md](CHANGELOG.md).

## Deploy

O Railway executa o `start.sh`, que aplica as migrações, coleta os arquivos estáticos, inicia o `pixel_recharge` e sobe o Daphne na porta 8000. O serviço precisa das variáveis `DJANGO_SECRET_KEY`, `REDIS_URL` e `DATABASE_URL`.

## Uso de IA

Parte do código e da documentação deste projeto foi escrita com apoio do Claude, da Anthropic.
