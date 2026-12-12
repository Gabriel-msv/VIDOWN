# Uso responsável e limites técnicos

O ViDown foi pensado para salvar vídeos públicos ou materiais que o usuário tem autorização para baixar.

## O que o aplicativo não faz

- Não autentica em contas de terceiros.
- Não importa cookies de navegador nem solicita credenciais.
- Não contorna DRM, paywalls ou controles de acesso.
- Não tenta tornar público um conteúdo privado.
- Não baixa playlists automaticamente; a entrada deve representar um vídeo individual.

## Responsabilidade de quem usa

Antes de baixar, editar ou redistribuir um arquivo, confirme que você tem os direitos ou a autorização necessários. O fato de um vídeo estar publicamente acessível não significa que ele esteja livre de direitos autorais. Respeite a privacidade de quem aparece no conteúdo e as regras da plataforma de origem.

## Execução segura

A aplicação é destinada ao uso local. O `docker-compose.yml` publica a porta em `127.0.0.1`, não em todas as interfaces de rede. Não exponha o serviço diretamente à internet sem adicionar autenticação, limites de uso e revisão de segurança.
