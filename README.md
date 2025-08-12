# WPlacidoso.xet

Bem-vindo ao projeto **WPlacidoso.xet**! Este é um sistema colaborativo de pintura de pixels sobre o mapa, inspirado no famoso wplace.live, criado especialmente para a comunidade **Cid Cidoso** (XET).

## O que é?

WPlacidoso.xet permite que usuários pintem quadrados de 20x20 metros em um grid sobre o mapa mundial, de forma colaborativa e em tempo real. Cada usuário tem um limite de pixels para pintar, que se recarrega ao longo do tempo. O objetivo é criar arte coletiva, marcar território ou simplesmente se divertir com a galera do XET!

## Funcionalidades
- Cadastro e login de usuários (Apelido do Xet + Senha)
- Perfil para editar apelido e senha
- Limite de pixels por usuário (recarrega automaticamente)
- Pintura colaborativa em tempo real
- Visualização do mapa com grid interativo
- Administração de usuários (em desenvolvimento)

## Instalação Local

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

## Sobre a Comunidade
Este projeto é dedicado à comunidade **Cid Cidoso** (XET), para promover interação, criatividade e diversão entre os membros. Sinta-se livre para contribuir, sugerir melhorias ou simplesmente pintar o mapa!

---

**Feito com carinho para o XET!**
# wplacid
small version of place
