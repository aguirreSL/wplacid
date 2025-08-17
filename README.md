Bem-vindo ao projeto **WPlacid.xet**! Este é um sistema colaborativo de pintura de pixels sobre o mapa, inspirado no famoso wplace.live, criado especialmente para a comunidade **Cid Cidoso** (XET).

## Sobre a Comunidade
Este projeto é dedicado à comunidade **Cid Cidoso** (XET), para promover interação, criatividade e diversão entre os membros. Sinta-se livre para contribuir, sugerir melhorias ou simplesmente pintar o mapa!

---

**Feito com carinho para o XET!**

## O que é?

WPlacidoso.xet permite que usuários pintem quadrados de 20x20 metros em um grid sobre o mapa mundial, de forma colaborativa e em tempo real. Cada usuário tem um limite de pixels para pintar, que se recarrega ao longo do tempo. O objetivo é criar arte coletiva, marcar território ou simplesmente se divertir com a galera do XET!

## Resumo Técnico

WPlacidoso.xet é um sistema colaborativo de pintura de pixels sobre o mapa, feito para a comunidade Cid Cidoso (XET). O backend utiliza Django 5.2.5, Channels (WebSocket via Daphne), Redis para grid e saldo em tempo real, e PostgreSQL para persistência dos dados de usuários/admin. O frontend usa Leaflet.js para o mapa interativo. O deploy é feito no Railway, com variáveis de ambiente para segredos, Redis e banco Postgres. 

**Principais funcionalidades:**
- **Sistema de coordenadas inteiras**: Grid organizado com pixels (x,y) ao invés de lat/lng decimais
- **Interface vertical compacta**: Layout lateral esquerdo economiza espaço na tela
- **Atalhos de teclado**: Tecla c para Cor, Espaço para seleção, ESC para cancelar
- Saldo dinâmico de pixels com recarga global automática (30s)
- Sistema de carregamento dinâmico por região/zoom para performance
- Seleção múltipla de pixels e preview em tempo real
- Timer global sincronizado entre todos os usuários
- Painel admin completo para gestão de usuários
- WebSocket para comunicação em tempo real

* Principais tecnologias:
- Django 5.2.5
- Channels/Daphne (ASGI)
- Redis (grid, saldo, tempo real)
- PostgreSQL (usuários, admin, sessões)
- Leaflet.js (mapa)
- Railway (deploy cloud)
- Whitenoise (static files)

---

## Funcionalidades
- Cadastro e login de usuários (Apelido do Xet + Senha)
- Perfil para editar apelido e senha
- **Coordenadas inteiras**: Sistema de grid organizado com pixels (x,y) como (1,1), (1,2)
- Limite de pixels por usuário (recarrega automaticamente a cada 30s)
- **Interface vertical compacta**: Botão Paint e cores na lateral esquerda, economia de espaço
- **Atalho de teclado P**: Abre/fecha menu Paint rapidamente
- **Carregamento dinâmico**: Pixels carregados apenas por região visível e zoom
- **Performance otimizada**: Não carrega todos os pixels de uma vez
- Pintura colaborativa em tempo real
- Seleção múltipla de pixels (segure espaço)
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




# Bugs Corrigidos

## 17/08/2025

### Novas Funcionalidades
- **Sistema de Backup Completo**: Implementado sistema abrangente de backup para preservar o grid pintado. Inclui múltiplas opções: interface web em `/backup/`, script standalone `backup_grid.py`, comando Django `python manage.py backup_grid`, e script automatizado `daily_backup.sh`.

- **Interface Web de Backup**: Página administrativa em `/backup/` permite download instantâneo de backups em formato JSON, com estatísticas em tempo real do grid (pixels pintados e usuários registrados). Sistema otimizado para Railway com armazenamento efêmero.

- **Compatibilidade Railway**: Backup system designed para funcionar perfeitamente com as limitações do Railway - sem dependência de armazenamento persistente, output para logs ou download imediato, autenticação staff, e integração com sistema de deploy automatizado.

### Melhorias de Performance e Navegação
- **Zoom Mais Suave**: Reduzido esforço de scroll (`wheelPxPerZoomLevel` 80→50), steps mais finos (0.5→0.25), e restrições de zoom relaxadas para melhor usabilidade sem perder performance.

- **Alinhamento de Pixels Corrigido**: Implementado rounding consistente (`Math.floor(x + 0.5)`) e bounds perfeitos usando `PIXEL_SIZE_DEGREES` para garantir alinhamento preciso do grid após reload da página.

- **Tiles CartoDB Light**: Substituído OpenStreetMap por tiles mais leves e rápidos, com animações otimizadas e carregamento dinâmico melhorado para navegação mais fluida.

### Correções de Validação
- **Usernames com Espaços**: Implementado `CustomUnicodeUsernameValidator` que permite espaços em usernames, resolvendo problema de edição de usuários como "Produtor de Festinha" no painel administrativo.

## 16/08/2025

### Correções Críticas de Funcionalidade
- **Persistência de Pixels Resolvida**: Corrigido bug crítico onde pixels desapareciam após refresh da página. O problema estava na função duplicada `removePreviewSquare` e sintaxe JavaScript incorreta que impedia o carregamento correto dos pixels via WebSocket.

- **Seleção com Barra de Espaço Otimizada**: Implementado comportamento correto da seleção múltipla - ao pressionar espaço, seleciona o pixel onde o mouse está; mantendo pressionado e movendo, seleciona pixels adicionais; ao soltar, para a seleção. Adicionado rastreamento preciso da posição do mouse.

- **Prevenção de Duplicatas na Seleção**: Corrigida lógica que permitia selecionar o mesmo pixel múltiplas vezes, causando aumento indevido de opacidade. Agora verifica se o pixel já está selecionado antes de adicionar novamente.

- **Função JavaScript Duplicada**: Removida definição duplicada de `removePreviewSquare` que causava conflitos e erro "not a function", impedindo a renderização correta dos pixels.

- **Concorrência WebSocket na Seleção**: Corrigido bug crítico onde pixels selecionados com barra de espaço não eram pintados. O problema estava em múltiplas chamadas WebSocket assíncronas que sobrescreviam `ws.onmessage` durante movimento rápido. Agora seleção com espaço usa lógica síncrona para 100% de confiabilidade.

### Melhorias de Experiência do Usuário  
- **Seleção Automática de Cor Pink XET**: Na primeira vez que o menu de cores é aberto, automaticamente seleciona a cor pink XET (#ff69b4 🩷). Nas próximas vezes, seleciona a última cor utilizada, salva no localStorage do navegador.

- **Memória de Última Cor Usada**: Sistema inteligente que lembra da cor preferida do usuário entre sessões, melhorando significativamente a experiência de pintura ao evitar reselecionar cores constantemente.

- **Atalho C como Toggle**: Corrigido atalho C para funcionar como toggle real - abre menu se fechado, fecha se aberto. Função close-menu agora realmente fecha o menu ao invés de mantê-lo aberto.

- **Event Listeners Limpos**: Removidos event listeners duplicados de keydown/keyup que causavam conflitos na detecção de teclas, garantindo funcionamento consistente dos atalhos.

- **Info Box Inteligente**: Corrigido comportamento do box de informações do pixel para aparecer APENAS quando usuário clica explicitamente para consultar um pixel (com menu fechado). Não aparece mais automaticamente após pintar, eliminando poluição visual durante a pintura. Adicionado botão X para fechar manualmente, mantendo auto-hide após 5 segundos.

### Correções Técnicas de Estabilidade
- **Prevenção de Scroll Indevido**: Adicionado `preventDefault()` na barra de espaço para evitar scroll da página durante seleção múltipla.

- **Sintaxe JavaScript Corrigida**: Corrigidas chaves extras e estrutura inconsistente no `ws.onmessage` que causavam erros de compilação e falhas na comunicação WebSocket.

- **Carregamento de Região Otimizado**: Restaurada lógica correta de cache de regiões (`loadedRegions`) para evitar recarregamentos desnecessários de pixels, melhorando performance.

## 15/08/2025

### Refinamentos de Interface e UX
- **Cursor Padrão Unificado**: Implementado cursor "default" (setinha) em toda a aplicação, sobrescrevendo o padrão "pointer" (maozinha) dos navegadores. Alteração aplicada em botões, inputs, mapa e toda área interativa para consistência visual.

- **Box de Informação Simplificada**: Removidas coordenadas lat/lng do box de informação do pixel, exibindo apenas as coordenadas inteiras do grid (x, y) para melhor clareza e organização.

- **Cursor do Mapa Corrigido**: Forçado cursor default em toda a área do mapa Leaflet, removendo o pointer que aparecia sobre o grid de pixels, garantindo experiência visual consistente.

- **Alerta de Saldo Insuficiente**: Adicionada mensagem clara quando o usuário tenta pintar mais pixels do que tem disponível, melhorando feedback durante a pintura.

- **Preview Removido Antes de Pintar**: Corrigida lógica para remover camada de preview antes de desenhar pixel sólido, evitando sobreposição visual e garantindo renderização limpa.

## 14/08/2025

### Interface de Autenticação Renovada
- **Design Acolhedor Implementado**: Todas as páginas de autenticação (login, registro e perfil) agora apresentam uma interface completamente redesenhada com foco na experiência da comunidade XET. O layout horizontal coloca uma imagem de boas-vindas à esquerda e os formulários à direita, criando uma atmosfera mais amigável e convidativa.

- **Branding da Comunidade**: Nova seção de boas-vindas com a mensagem "BEM VINDO! FAÇA PARTE DO XET E DA NOSSA FAMÍLIA!" acompanhada de representações visuais da comunidade, desenvolvida inteiramente com CSS puro para garantir compatibilidade e performance.

- **Layout Responsivo Consistente**: Design adaptativo que funciona perfeitamente tanto em desktop quanto em dispositivos móveis, com breakpoints otimizados para diferentes tamanhos de tela. Em telas menores, o layout se reorganiza verticalmente mantendo a usabilidade.

### Correções Técnicas Críticas
- **Sincronização Async/Sync Resolvida**: Solucionado problema crítico de "SynchronousOnlyOperation" que impedia o login dos usuários. O sistema agora utiliza threading seguro para operações Redis em contextos síncronos, eliminando conflitos entre Django signals e operações assíncronas.

- **Templates Limpos e Funcionais**: Removidas todas as duplicações de código, SVGs corrompidos e CSS exibido como texto. Os templates foram completamente reescritos com estrutura limpa, garantindo renderização consistente em todos os navegadores.

- **Gestão de Estados Melhorada**: Implementado sistema robusto de fallback para operações Redis, garantindo que a aplicação continue funcionando mesmo em caso de problemas de conectividade temporários.

### Melhorias de Performance e Confiabilidade
- **CSS Puro para Imagens**: Substituição das imagens SVG base64 por elementos CSS puros, eliminando dependências externas e problemas de codificação. A nova implementação é mais leve, confiável e de carregamento mais rápido.

- **Gestão de Erros Aprimorada**: Sistema de tratamento de exceções melhorado tanto no frontend quanto no backend, com mensagens de erro mais claras e recuperação automática de estados.

- **Compatibilidade de Navegadores**: Todos os elementos de interface foram testados e otimizados para funcionar consistentemente em diferentes navegadores e versões, garantindo uma experiência uniforme para toda a comunidade.

- **Sincronização Admin-Redis**: Corrigido bug crítico onde edições de pixels no Django admin não apareciam para os usuários. Agora mudanças no admin são automaticamente sincronizadas com Redis e transmitidas via WebSocket em tempo real.
- **Signal automático**: Implementado Django post_save signal para garantir que qualquer alteração no banco de dados seja refletida no Redis instantaneamente.
- **Admin funcional**: Painel administrativo agora funciona perfeitamente - edite pixels de qualquer usuário e veja as mudanças aparecerem imediatamente na interface.
- **Zoom suave no mapa**: O zoom agora é contínuo e animado, inspirado na experiência do Google Maps. Foram aplicadas as opções `zoomSnap: 0.5`, `zoomAnimation: true` e `wheelPxPerZoomLevel: 120` para garantir navegação fluida e confortável, inclusive em trackpads.
- **Performance otimizada**: O carregamento de pixels foi ajustado para funcionar apenas em steps de zoom de 0.5 ou maiores, evitando sobrecarga do navegador e garantindo leveza mesmo em máquinas mais simples.
- **Centralização inicial**: O mapa agora abre diretamente nas Ilhas Maurício, com zoom 12, tornando a experiência inicial mais acolhedora e personalizada para a comunidade.

### Tecnologias da Nova Interface
- **CSS Flexbox Avançado**: Layout responsivo construído com flexbox para alinhamento perfeito e adaptação automática a diferentes tamanhos de tela.
- **Gradientes CSS Modernos**: Implementação de gradientes lineares sofisticados para criar a identidade visual da comunidade XET.
- **Threading Seguro**: Utilização de threading daemon para executar operações assíncronas sem bloquear o loop principal do Django.
- **Box-sizing Border-box**: Implementação adequada de dimensionamento de elementos para garantir layouts previsíveis e consistentes.

- **Documentação e carinho**: Todas as melhorias foram feitas com atenção à experiência do usuário e à comunidade XET, mantendo o README sempre atualizado com o histórico de mudanças e decisões de design.

## 13/08/2025
- **Layout Vertical Compacto**: Interface redesenhada com botão Paint e menu de cores na lateral esquerda em formato vertical, ocupando muito menos espaço na tela. Design inspirado em esboço da comunidade.
- **Coordenadas Inteiras**: Sistema revolucionário implementado! Agora cada pixel tem coordenadas inteiras como (1,1), (1,2), etc. ao invés de decimais lat/lng. Mais organizado e eficiente para a comunidade XET! 💙
- **Atalho de Teclado P**: Tecla P abre/fecha o menu Paint rapidamente. Indicação visual [P] no botão e tooltip explicativo. UX melhorada para pintura rápida.
- **WebSocket Handler Consolidado**: Corrigido bug crítico onde múltiplos handlers `ws.onmessage` causavam conflitos e exibiam `[object Object]` ao invés dos pixels. Agora há uma única função que processa todas as mensagens WebSocket.
- **Performance crítica**: Sistema de carregamento dinâmico de pixels implementado. Agora os pixels são carregados apenas quando necessário (por região e zoom), eliminando o problema de carregar todos os pixels pintados de uma vez.
- **Otimização de zoom**: Pixels só são exibidos do zoom máximo até 10 níveis abaixo. Com 11+ zoom out, os pixels desaparecem para melhor performance.
- **Timer global sincronizado**: Timer de recarga de pixels agora é global e sincronizado entre todos os usuários, mostrando o tempo real até a próxima recarga.
- **Intervalo ajustado**: Recarga de pixels alterada de 15 para 30 segundos por decisão de balanceamento.
- **Deploy Railway**: Sistema de recarga automática configurado para funcionar em produção com processo em background.
- Correção: saldo de pixels agora é recarregado automaticamente a cada 30 segundos (intervalo ajustado no frontend).
- O balde de pixel (max_pixels) é atualizado dinamicamente na interface do usuário.
- Ajustes em draw/templates/draw/index.html e draw/views.py para garantir sincronização e exibição dos valores em tempo real.
- **Seleção única com menu fechado**: Agora, ao selecionar um pixel com o menu de cores fechado, apenas um pixel é selecionado, exibido em cinza bem transparente com borda preta fina para fácil visualização.
 **Cursor dos botões**: O cursor dos botões das telas de login, registro, perfil e admin_users foi alterado de "pointer" para "default" para exibir a setinha padrão em vez da "maozinha".
- **Pixels pintados permanecem visíveis**: Após clicar em "Salvar pintura", os pixels pintados permanecem sólidos no mapa, eliminando o bug de desaparecimento.
- **Forms de perfil exibidos sob demanda**: Na página de perfil, os formulários para mudar apelido e senha só aparecem ao clicar nos respectivos links, deixando a interface mais limpa.
- **Validação de senha**: O formulário de mudança de senha exige senha atual, nova senha e confirmação, com validação para garantir que as senhas coincidem.
- **Melhorias de usabilidade**: Ajustes visuais e funcionais para garantir que a experiência de seleção, pintura e edição de perfil seja intuitiva e sem bugs.


## 12/08/2025

- Sessão e exibição do apelido/pixels: corrigido para mostrar corretamente após login/cadastro.
- Box de informações do pixel: agora aparece corretamente ao clicar, mostrando cor e autor ou "não pintado".
- Painel admin: edição de pixels e máximo de pixels funcionando.
- Seleção múltipla de pixels: segure espaço e arraste ou clique para selecionar vários quadrados antes de pintar.
- Preview colorido: pixels selecionados aparecem com a cor escolhida e transparência, igual ao wplace.live.
- Saldo de pixels dinâmico: ao selecionar, o saldo diminui; ao cancelar, o saldo é restaurado; ao confirmar, o saldo é subtraído definitivamente.
- Pintura em lote: ao confirmar, todos os pixels selecionados são pintados de uma vez e o backend subtrai o saldo corretamente.
- O número de pixels disponíveis agora é atualizado em tempo real via WebSocket, sem precisar recarregar a página.
- O painel de administração permite editar tanto o número atual quanto o máximo de pixels de qualquer usuário diretamente pela interface.
- A lógica de recarga de pixels foi aprimorada: cada usuário recebe até 4 pixels por minuto (1 a cada 15 segundos), até atingir seu limite máximo.
- O apelido e o número de pixels do usuário logado aparecem no canto superior direito do mapa.
- Melhorias de layout e usabilidade no menu de cores (agora em 2 linhas) e status do WebSocket movido para o canto inferior direito. Layout mais limpo.
- Correção: botão "Confirmar pintura" agora pinta todos os pixels selecionados corretamente.
- Correção: seleção múltipla por espaço e cliques funciona como esperado.
- Correção: preview da seleção mostra a cor escolhida, não azul.
- Ao clicar em um pixel no mapa, aparece uma box com informações: cor e quem pintou (ou "não pintado" se estiver vazio), inspirado no wplace.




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


## Edição e Sincronização de Saldo/Limite de Pixels pelo Admin

O painel de administração permite editar o saldo de pixels e o limite máximo de pixels de qualquer usuário diretamente pela interface `/admin/users/`. Agora, ao editar pelo admin, os valores são sincronizados automaticamente com o Redis, garantindo que o saldo mostrado no mapa e no admin fiquem sempre iguais.

Como funciona:
- O admin altera o saldo/limite no Django (campo do usuário).
- O sistema atualiza o Redis com os novos valores, mantendo o frontend (mapa) sincronizado.
- Se o usuário não existir no banco, a alteração é feita apenas no Redis.

Para persistir esses valores no banco, adicione os campos no model User:
```python
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
	pixels = models.IntegerField(default=1000)
	max_pixels = models.IntegerField(default=1000)
```
E ajuste o settings.py:
```python
AUTH_USER_MODEL = 'draw.CustomUser'
```
Depois, rode as migrações:
```bash
python manage.py makemigrations draw
python manage.py migrate
```

1. Crie um serviço Django e um serviço Postgres no Railway.
2. Na aba "Variables" do serviço Django, defina:
	- `DJANGO_SECRET_KEY`
	- `REDIS_URL`
	- `DATABASE_URL` (pegue da aba Connect do serviço Postgres)
	- `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD` (opcional, para criar superuser automático)
3. O settings.py já está pronto para usar Redis e Postgres via variáveis.
4. Rode as migrações no banco remoto:
	```bash
	railway run python manage.py migrate
	```
5. Crie o superuser no banco remoto:
	```bash
	railway run python manage.py createsuperuser
	```
	Ou rode o script automático:
	```bash
	railway run python create_superuser.py
	```
6. O admin e os usuários agora ficam persistentes no Postgres.

## Superuser Automático

O arquivo `create_superuser.py` permite criar o superuser via variáveis de ambiente, ideal para deploys automatizados. Basta definir:
```
DJANGO_SUPERUSER_USERNAME=seu_usuario
DJANGO_SUPERUSER_EMAIL=seu_email
DJANGO_SUPERUSER_PASSWORD=sua_senha
```
E rodar:
```
python create_superuser.py
```

## Recarga Global de Pixels

O sistema possui recarga automática global: todos os usuários recebem +1 pixel a cada 30 segundos, respeitando o limite máximo (`max_pixels`) de cada um. O timer é sincronizado globalmente, mostrando o tempo real até a próxima recarga.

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

### Migração de Usuários Redis → PostgreSQL
Para migrar usuários existentes do Redis para PostgreSQL:
```bash
python migrate_redis_users_to_postgres.py
```
Este script:
- Busca todos os usuários no Redis (`user:*`)
- Cria contas correspondentes no PostgreSQL
- Preserva saldo de pixels e limites máximos
- Gera senha temporária padrão para todos

### Arquivo start.sh
Script de inicialização para produção que roda dois processos em paralelo:
```bash
#!/bin/bash
# Recarga de pixels em background
python manage.py pixel_recharge &
# Servidor Django/Daphne
daphne -b 0.0.0.0 -p 8000 core.asgi:application
```

