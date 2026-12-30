# Changelog WPlacid.xet

## 30/12/2026 - Ferramentas de desenho, paleta maior e atalhos configuráveis
- Ferramentas novas no menu de cores: linha (L), retângulo (R), retângulo cheio (F), círculo ou elipse (O), balde (G) e conta-gotas (I), além do pincel (P). As formas usam dois cliques e mostram uma pré-visualização.
- Balde: preenche o pixel clicado e os vizinhos da mesma cor ligados pelos lados, limitado à área visível e ao saldo. Em área vazia, exige contorno fechado.
- Paleta ampliada de 27 para 80 cores, gerada a partir da lista `PALETTE` em `index.html`.
- Atalhos 0 a 9 configuráveis pelo botão ⌨, salvos no navegador. Corrigido o rótulo "0" que aparecia na cor errada.
- Mapa de volta aos tiles do OpenStreetMap, porque os da CARTO passaram a exigir chave de API.
- Corrigido: um clique com o menu aberto substituía o tratador de mensagens do WebSocket, e a página parava de receber pixels e saldo.
- Corrigido: `redis` fixado em 7.4.1, porque as versões 8.x derrubam o WebSocket após 5 segundos sem atividade.

## 24/08/2025 - Correção de alinhamento dos pixels e preenchimento sem falhas
- **Alinhamento dos pixels:** Corrigido o cálculo de grid no frontend para usar arredondamento tipo Python (bankers rounding), garantindo que os pixels desenhados coincidam exatamente com o grid do backend em todas as latitudes e zooms.
- **Preenchimento contínuo:** Removido o contorno (stroke) dos retângulos de pixel e ativado o renderizador Canvas do Leaflet, eliminando linhas finas e falhas entre pixels adjacentes.
- **Deduplicação de células:** Ao carregar regiões, o frontend agora remove e substitui retângulos antigos para evitar sobreposição ou duplicidade causada por formatos mistos de chave (lat/lng e x/y).
- **Tamanho consistente:** Todos os pixels agora usam o mesmo tamanho fixo em graus, igual ao backend, para garantir mosaico perfeito.
- **Melhoria visual:** Pixels pintados aparecem perfeitamente alinhados e sem gaps, mesmo após zoom ou recarregamento de regiões.

## 23/08/2025 - Borracha (atalho B), Transparente (apagar pago) e ícone atualizado
- Ícone da borracha atualizado para SVG do Lucide (licença permissiva) incorporado inline no botão do menu de cores.
- Atalho da borracha alterado de "E" para "B"; estado do botão e do atalho ficam sincronizados (contorno azul quando ativo) e indicador “␡ Borracha Ativa”.
- Semântica ajustada:
	- Borracha: agora cancela/deseleciona pixels da seleção pendente (não gasta saldo) — comportamento antes associado ao transparente.
	- Transparente (0): agora apaga pixels já pintados (operação paga), com preview em contorno vermelho tracejado e confirmação no salvar.
- Painel de ajuda e tooltip do botão atualizados para refletir o novo atalho (B) e a mudança de comportamento.
- Ajustes no frontend para suportar a nova lógica (detecção de pixel já pintado, remoção de previews por célula e controle de visibilidade dos layers).

## 23/08/2025 - Suporte a deploy local (Daphne)
- Adicionado script de inicialização local `start_local_daphne.sh` para executar migrations, iniciar `pixel_recharge` em background e subir Daphne (ASGI) para testes locais com WebSockets.
- Adicionado `start_daphne.sh` e `Makefile` com alvos úteis (`runserver`, `daphne`, `redis-up`) para facilitar desenvolvimento local.
- Atualizado `README.md` com instruções de Quickstart para rodar localmente sem afetar o deploy no Railway; `.env.local` e `logs/` são git-ignorados.
- Criado conveniência para fallback de Redis via Docker (`redis-local`) em ambiente de desenvolvimento.
- Corrigido `core/settings.py` para garantir `DEBUG` padrão como False quando `DJANGO_DEBUG` não estiver definido, evitando falhas no deploy.


## 23/08/2025 - Atalhos e cor transparente
- Atalhos numéricos (0–9) agora funcionam mesmo com o menu de cores aberto; 1–9 selecionam a cor e persistem como última usada.
- A cor 0 (transparente) não atua mais como borracha. Ao clicar em um pixel já selecionado (e ainda não salvo), remove esse pixel da seleção e devolve ao banco do usuário.
- Com 0 (transparente) selecionado, não adicionamos novos pixels via clique com espaço; o transparente serve apenas para cancelar seleções pendentes.
- O modo borracha continua existindo e é controlado apenas pelo atalho “E” (exibe “BORRACHA ATIVA”). Transparente e borracha têm comportamentos distintos.

## 22/08/2025 - Otimização da Experiência do Usuário
- **Sistema de Notificações**: Substituição de alertas intrusivos por notificações elegantes no canto superior direito.
- **Timer Visual Melhorado**: Barra de progresso circular no timer de recarga, mostrando visualmente o tempo restante.
- **Feedback de Carregamento**: Indicador de carregamento durante requisições de pixels, com animações suaves.
- **Animações de Pixels**: Pixels pintados agora aparecem com animação suave para melhor feedback visual.
- **Sistema de Ajuda**: Painel de atalhos de teclado acessível via botão "?" para melhorar a usabilidade.
- **Interface Mobile**: Otimização completa para dispositivos móveis com botões e menus adaptados.
- **Feedback de Sucesso**: Confirmação visual quando pixels são pintados com sucesso.
- **Performance do Timer**: Sincronização corrigida para 30 segundos em todo o sistema (frontend + backend).
- **Processamento em Lotes**: Comando de recarga otimizado para processar usuários em lotes, melhorando performance.
- **Tooltips Informativos**: Melhor documentação dos atalhos de teclado diretamente na interface.

## 17/08/2025
- Sistema de backup completo: interface web (/backup/), script standalone, comando Django e script automatizado.
- Interface web de backup: download instantâneo, estatísticas em tempo real, otimizado para Railway.
- Compatibilidade Railway: backup sem dependência de armazenamento persistente, autenticação staff, integração com deploy automatizado.
- Zoom mais suave: scroll facilitado, steps mais finos, restrições de zoom relaxadas.
- Alinhamento de pixels corrigido: rounding consistente e bounds perfeitos.
- Tiles CartoDB Light: substituição do OpenStreetMap por tiles mais leves e rápidos.
- Usernames com espaços: agora permitido no painel admin.

## 16/08/2025
- Persistência de pixels resolvida: pixels não desaparecem após refresh.
- Seleção com barra de espaço otimizada: seleção múltipla confiável.
- Prevenção de duplicatas na seleção: não seleciona o mesmo pixel várias vezes.
- Função JavaScript duplicada removida.
- Concorrência WebSocket na seleção corrigida.
- Seleção automática de cor pink XET na primeira vez, depois última cor usada.
- Memória de última cor usada entre sessões.
- Atalho C como toggle para menu Paint.
- Event listeners duplicados removidos.
- Info box só aparece ao consultar pixel explicitamente.
- Prevenção de scroll indevido na barra de espaço.
- Sintaxe JavaScript corrigida.
- Carregamento de região otimizado.

## 15/08/2025
- Cursor padrão unificado em toda a aplicação.
- Box de informação simplificado: só coordenadas inteiras.
- Cursor do mapa corrigido.
- Alerta de saldo insuficiente ao tentar pintar mais pixels do que disponível.
- Preview removido antes de pintar.

## 14/08/2025
- Interface de autenticação renovada: layout horizontal, branding XET, responsivo.
- Sincronização async/sync resolvida: threading seguro para Redis.
- Templates limpos e funcionais.
- Gestão de estados melhorada.
- CSS puro para imagens.
- Gestão de erros aprimorada.
- Compatibilidade de navegadores garantida.
- Sincronização admin-Redis: alterações no admin refletem no Redis instantaneamente.
- Signal automático para sincronização.
- Admin funcional.
- Zoom suave no mapa.
- Performance otimizada no carregamento de pixels.
- Centralização inicial nas Ilhas Maurício.
- CSS Flexbox avançado, gradientes modernos, threading seguro, box-sizing border-box.

## 13/08/2025
- Layout vertical compacto: botão Paint e menu de cores na lateral.
- Coordenadas inteiras para pixels.
- Atalho de teclado P para menu Paint.
- WebSocket handler consolidado.
- Carregamento dinâmico de pixels por região e zoom.
- Timer global sincronizado.
- Intervalo de recarga ajustado para 30s.
- Deploy Railway configurado.
- Seleção única com menu fechado.
- Cursor dos botões ajustado.
- Pixels pintados permanecem visíveis após salvar.
- Forms de perfil exibidos sob demanda.
- Validação de senha aprimorada.
- Melhorias de usabilidade.

## 12/08/2025
- Sessão e exibição do apelido/pixels corrigidos.
- Box de informações do pixel funcionando.
- Painel admin: edição de pixels e máximo de pixels.
- Seleção múltipla de pixels.
- Preview colorido antes de confirmar.
- Saldo de pixels dinâmico.
- Pintura em lote.
- Número de pixels atualizado em tempo real via WebSocket.
- Painel admin permite editar saldo e limite.
- Recarga de pixels aprimorada.
- Apelido e pixels do usuário logado exibidos no mapa.
- Melhorias de layout e usabilidade no menu de cores e status do WebSocket.
- Botão "Confirmar pintura" funcionando corretamente.
- Seleção múltipla por espaço e cliques funcionando.
- Preview da seleção mostra a cor escolhida.
- Box de informações do pixel ao clicar no mapa.
