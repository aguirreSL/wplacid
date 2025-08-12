# Bugs Corrigidos


## 12/08/2025
- Seleção única com menu fechado, múltipla com menu aberto.
- Pixels pintados aparecem sólidos no mapa após confirmação.
- Handler do WebSocket consolidado: eventos de pintura processados corretamente no frontend.
- Pop-up de informações do pixel só aparece ao clicar, com menu fechado e zoom máximo.
- Preview colorido e transparente na seleção, cor correta.
- Saldo de pixels atualizado corretamente após pintura e cancelamento.
- Correção de overlays: quadrados pintados não são removidos indevidamente.
- Usabilidade: pop-up não aparece ao pintar, apenas em consulta.

- Mapa não aparecia: corrigido movendo toda a lógica dependente do objeto `map` para depois da inicialização do Leaflet.
- Redirecionamento após login/cadastro: agora o usuário vai direto para o mapa, não para a tela de perfil.
- Erro de import do decorator `@csrf_exempt`: todos os imports foram movidos para o topo do arquivo para evitar NameError.
- Sessão e exibição do apelido/pixels: corrigido para mostrar corretamente após login/cadastro.
- Box de informações do pixel: agora aparece corretamente ao clicar, mostrando cor e autor ou "não pintado".
- Painel admin: edição de pixels e máximo de pixels funcionando.
- Seleção múltipla de pixels: segure espaço e arraste ou clique para selecionar vários quadrados antes de pintar.
- Preview colorido: pixels selecionados aparecem com a cor escolhida e transparência, igual ao wplace.live.
- Saldo de pixels dinâmico: ao selecionar, o saldo diminui; ao cancelar, o saldo é restaurado; ao confirmar, o saldo é subtraído definitivamente.
- Pintura em lote: ao confirmar, todos os pixels selecionados são pintados de uma vez e o backend subtrai o saldo corretamente.

# Atualizações


## 12/08/2025

- O número de pixels disponíveis agora é atualizado em tempo real via WebSocket, sem precisar recarregar a página.
- O painel de administração permite editar tanto o número atual quanto o máximo de pixels de qualquer usuário diretamente pela interface.
- A lógica de recarga de pixels foi aprimorada: cada usuário recebe até 4 pixels por minuto (1 a cada 15 segundos), até atingir seu limite máximo.
- O apelido e o número de pixels do usuário logado aparecem no canto superior direito do mapa.
- Melhorias de layout e usabilidade no menu de cores e status do WebSocket.
- Correção: botão "Confirmar pintura" agora pinta todos os pixels selecionados corretamente.
- Correção: seleção múltipla por espaço e cliques funciona como esperado.
- Correção: preview da seleção mostra a cor escolhida, não azul.
- Ao clicar em um pixel no mapa, aparece uma box com informações: cor e quem pintou (ou "não pintado" se estiver vazio), inspirado no wplace.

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
