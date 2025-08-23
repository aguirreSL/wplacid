Bem-vindo ao projeto **WPlacid.xet**! Este é um sistema colaborativo de pintura de pixels sobre o mapa, inspirado no famoso wplace.live, criado especialmente para a comunidade **Cid Cidoso** (XET).

## Sobre a Comunidade
Este projeto é dedicado à comunidade **Cid Cidoso** (XET), para promover interação, criatividade e diversão entre os membros. Sinta-se livre para contribuir, sugerir melhorias ou simplesmente pintar o mapa!

---
**Feito com carinho para o XET!**
## O que é?
WPlacidoso.xet permite que usuários pintem quadrados de 20x20 metros em um grid sobre o mapa mundial, de forma colaborativa e em tempo real. Cada usuário tem um limite de pixels para pintar, que se recarrega ao longo do tempo. O objetivo é criar arte coletiva, marcar território ou simplesmente se divertir com a galera do XET!

## Resumo Técnico

WPlacidoso.xet é um sistema colaborativo de pintura de pixels sobre o mapa, feito para a comunidade Cid Cidoso (XET). O backend utiliza Django 5.2.5, Channels (WebSocket via Daphne), Redis para grid e saldo em tempo real, e PostgreSQL para persistência dos dados de usuários/admin. O frontend usa Leaflet.js para o mapa interativo. O deploy é feito no Railway, com variáveis de ambiente para segredos, Redis e banco Postgres. 

**Principais tecnologias:**
- Django 5.2.5
- Channels/Daphne (ASGI)
- Redis (grid, saldo, tempo real)
- PostgreSQL (usuários, admin, sessões)
- Leaflet.js (mapa)
- Railway (deploy cloud)
- Whitenoise (static files)

**Principais funcionalidades:**
- Sistema de coordenadas inteiras Grid organizado com pixels (x,y) ao invés de lat/lng decimais
- Atalhos de teclado: Tecla c para Cor, Espaço para seleção, ESC para cancelar
- Saldo dinâmico de pixels com recarga global automática (30s)
- Sistema de carregamento dinâmico por região/zoom para performance
- Seleção múltipla de pixels e preview em tempo real
- Painel admin completo para gestão de usuários
- WebSocket para comunicação em tempo real
- Cadastro e login de usuários (Apelido do Xet + Senha)
- Página de Perfil para editar apelido e senha
- Limite de pixels por usuário (recarrega automaticamente a cada 30s)
- Interface vertical compacta: Botão Cor e cores na lateral esquerda, economia de espaço
- Carregamento dinâmico: Pixels carregados apenas por região visível e zoom
- Performance otimizada: Não carrega todos os pixels de uma vez
- Pintura colaborativa em tempo real
- Seleção e remoção de seleção múltipla de pixels (segure espaço)
- Preview colorido antes de confirmar
- Timer global sincronizado entre usuários
- Visualização do mapa com grid interativo
- Administração completa de usuários

## WebSocket Actions Disponíveis

O sistema WebSocket suporta as seguintes ações:
1. **get_pixels**: Consulta saldo atual do usuário
2. **load_region**: Carrega pixels de uma região específica do mapa
3. **get_pixel_info**: Consulta informações de um pixel específico (cor, autor)
4. **Pintura individual**: Envio de lat/lng/color para pintar pixel
5. **Pintura múltipla**: Envio de array de pixels para pintura em lote

## Edição e Sincronização de Saldo/Limite de Pixels pelo Admin

O painel de administração permite editar o saldo de pixels e o limite máximo de pixels de qualquer usuário diretamente pela interface `/admin/users/`. Agora, ao editar pelo admin, os valores são sincronizados automaticamente com o Redis, garantindo que o saldo mostrado no mapa e no admin fiquem sempre iguais.

Como funciona:
- O admin altera o saldo/limite no Django (campo do usuário).
- O sistema atualiza o Redis com os novos valores, mantendo o frontend (mapa) sincronizado.
- Se o usuário não existir no banco, a alteração é feita apenas no Redis.
 O admin e os usuários agora ficam persistentes no Postgres.

## Recarga Global de Pixels
O sistema possui recarga automática global: todos os usuários recebem +1 pixel a cada 30 segundos, respeitando o limite máximo (`max_pixels`) de cada um. O timer é sincronizado globalmente, mostrando o tempo real até a próxima recarga.

## Sistema de Carregamento Dinâmico
Para otimizar performance com muitos pixels pintados, o sistema implementa carregamento dinâmico:
- **Carregamento por região**: Pixels são carregados apenas para a área visível do mapa
- **Zoom inteligente**: Pixels só aparecem do zoom máximo até 10 níveis abaixo
- **Cache de região**: Evita recarregar a mesma área múltiplas vezes
- **Performance**: Elimina o problema de carregar milhares de pixels de uma vez

Funcionamento:
1. Ao conectar, nenhum pixel é carregado automaticamente
2. Ao navegar/dar zoom, pixels da região são solicitados via WebSocket
3. Pixels ficam invisíveis com zoom muito distante (11+ níveis do máximo)
4. Novos pixels pintados aparecem em tempo real normalmente

---

## Instalação Local. (Produção testado no Railway)

1. **Clone o repositório:**
```bash
git clone https://github.com/aguirreSL/wplacid.git
cd wplacid
```

2. **Crie e ative um ambiente virtual Python:**
- Mac/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
- Windows:
```bash
python -m venv .venv
.venv/Scripts/activate
```

3. Crie um `.env.local` (exemplo mínimo)

- macOS / Linux (bash / zsh):
```bash
cat > .env.local <<'EOF'
DJANGO_DEBUG=1
# DJANGO_SECRET_KEY=your-secret
# REDIS_URL=redis://127.0.0.1:6379
EOF
```

- PowerShell (Windows):
```powershell
@'
DJANGO_DEBUG=1
# DJANGO_SECRET_KEY=your-secret
# REDIS_URL=redis://127.0.0.1:6379
'@ > .env.local
```

- cmd.exe (Windows antigo, sem PowerShell):
```cmd
(
  echo DJANGO_DEBUG=1
  echo # DJANGO_SECRET_KEY=your-secret
  echo # REDIS_URL=redis://127.0.0.1:6379
) > .env.local
```

4. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

5. **Configure o Redis:**
	- Instale e inicie o Redis localmente (padrão: `redis://127.0.0.1:6379`)
```bash
docker run -d --name redis-local -p 6379:6379 redis:7
```

6. **Execute as migrações do Django:**
```bash
python manage.py migrate
```

7. **Inicie o servidor Daphne (ASGI):**
- Inicie Daphne e background workers (Rode o arquivo de comando):
```bash
chmod +x ./start_local_daphne.sh
./start_local_daphne.sh
```
8) Abra no navegador:
```
http://127.0.0.1:8000
```

Caso não funcione, tente em terminais separados:
# Terminal 1: Servidor principal
```bash
daphne -b 0.0.0.0 -p 8000 core.asgi:application
```

# Terminal 2: Recarga de pixels
python manage.py pixel_recharge


## Acesse o sistema:
Abra [http://localhost:8000](http://localhost:8000) no navegador.

Importante: o Railway usa `start.sh` para deploy — NÃO altere `start.sh`. 
Tudo que fizermos para dev local deve ser separado e git-ignorável quando necessário.

Arquivos que devemos manter no repositório (sempre):
- `start.sh` (usado pelo Railway — NÃO mexer)
- `core/` e `draw/` (código da aplicação)
- `requirements.txt`, `manage.py`, `core/asgi.py` (infra)
- `Makefile` e `start_local_daphne.sh` (conveniência para dev local)

Arquivos opcionais/locais (não devem ser commitados):
- `.env.local` (variáveis de ambiente locais: `DJANGO_DEBUG=1`, `DJANGO_SECRET_KEY`, `REDIS_URL` etc.). Mantenha sempre no `.gitignore`
- `logs/` (logs locais).

Por que isso não afeta o Railway deploy
- `start.sh` continua sendo o script de deploy do Railway — não foi alterado.
- `.env.local` e `logs/` são git-ignorados e não estarão no repositório remoto.
- Os scripts locais (`start_local_daphne.sh`, `Makefile`) são utilitários que não mudam o comportamento de `start.sh` e podem ser usados apenas por desenvolvedores.

Se quiser, eu posso adicionar também um pequeno `.env.example` (sem segredos) para facilitar quem clona; quer que eu adicione? 

#### Alternativa rápida (Makefile)

Use the provided Makefile for common tasks (requires `make`):

```bash
# Start local Redis (docker)
make redis-up

# Run Django development server (with DEBUG)
make runserver

# Run Daphne (ASGI) for WebSocket testing
make daphne
```

### Para Railway:
O sistema está configurado com o arquivo `start.sh` que roda ambos os processos:
```bash
./start.sh
```
Ou alternativamente:
```bash
python manage.py pixel_recharge & daphne -b 0.0.0.0 -p 8000 core.asgi:application
```





