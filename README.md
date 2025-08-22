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

---

## Instalação Local e Produção (Railway)
1. **Clone o repositório:**
```bash
git clone https://github.com/aguirreSL/wplacid.git
cd wplacid
```

2. **Crie e ative um ambiente virtual Python:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Configure o Redis:**
	- Instale e inicie o Redis localmente (padrão: `redis://127.0.0.1:6379`)

5. **Configure variáveis de ambiente:**
	 - Crie um arquivo `.env` (opcional) e defina:
		 - `DJANGO_SECRET_KEY=uma_senha_secreta`
		 - `REDIS_URL=redis://127.0.0.1:6379`
		 - `DATABASE_URL=postgresql://usuario:senha@host:porta/nome_db` (para produção, pegue do Railway Postgres)

6. **Execute as migrações do Django:**
```bash
python manage.py migrate
```

7. **Inicie o servidor Daphne (ASGI):**
```bash
daphne -b 0.0.0.0 -p 8000 core.asgi:application
```

8. **Acesse o sistema:**
Abra [http://localhost:8000](http://localhost:8000) no navegador.

### Para desenvolvimento local:
```bash
# Terminal 1: Servidor principal
daphne -b 0.0.0.0 -p 8000 core.asgi:application

# Terminal 2: Recarga de pixels
python manage.py pixel_recharge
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

## Scripts Utilitários

### Arquivo start.sh
Script de inicialização para produção que roda dois processos em paralelo:
```bash
#!/bin/bash
# Recarga de pixels em background
python manage.py pixel_recharge &
# Servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application
```

