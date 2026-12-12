# ViDown

> Um site para analisar, recortar e salvar vídeos públicos ou conteúdos que você tem autorização para baixar.

O ViDown foi preparado para ser **hospedado na internet** e não depende do computador de quem visita o site. A arquitetura de produção usa FastAPI, Redis + RQ, um worker separado para yt-dlp/FFmpeg, volume persistente e Caddy com HTTPS automático.

## Funcionalidades

- YouTube, TikTok e Instagram, conforme compatibilidade e disponibilidade pública da plataforma.
- Qualidade: melhor disponível, 4K, 1440p, 1080p, 720p, 480p e 360p.
- MP4, MKV, WEBM, MP3 e M4A.
- Recorte por início e fim.
- Fila de downloads, progresso, velocidade e estimativa quando disponíveis.
- Interface responsiva em português, termos e política de privacidade.
- Arquivos disponíveis por até 24 horas.
- Limites de frequência, duração, tamanho e fila para proteger a infraestrutura.

## Publicar como site público

O repositório GitHub guarda o código; não é, sozinho, o servidor de downloads. Como o ViDown executa yt-dlp e FFmpeg e precisa guardar arquivos grandes, a implantação de produção usa um **servidor Linux com Docker Compose e armazenamento persistente**.

O passo a passo está em [docs/DEPLOY-VPS.md](docs/DEPLOY-VPS.md). Resumo:

1. Tenha um servidor Linux com Docker Engine e Docker Compose.
2. Aponte o DNS do seu domínio para o IP do servidor.
3. Clone este repositório no servidor.
4. Copie .env.example para .env e configure VIDOWN_DOMAIN.
5. Libere as portas TCP 80 e 443 no firewall.
6. Inicie os serviços:

```bash
docker compose up -d --build --scale worker=2
```

7. Verifique https://SEU_DOMINIO/api/health.

O Caddy solicita e renova o certificado HTTPS automaticamente quando o domínio já aponta para o servidor e as portas estão acessíveis. O site ficará em https://SEU_DOMINIO.

> **Importante:** GitHub Pages e hospedagem apenas estática não conseguem executar o backend de downloads. São necessários contêineres, Redis e disco persistente.

## Estrutura da aplicação

```text
app/                 API, worker e serviços de download
static/              interface, CSS, JavaScript e páginas legais
tests/               testes automatizados
docs/                implantação em servidor público
Dockerfile           imagem da aplicação
docker-compose.yml   web, worker, Redis e proxy HTTPS
Caddyfile            proxy reverso e TLS automático
```

## Limites padrão

| Recurso | Limite |
|---|---:|
| Downloads por IP | 10 por dia |
| Análises por IP | 30 por hora |
| Fila de tarefas | 30 |
| Duração do vídeo | 2 horas |
| Recorte | 60 minutos |
| Tamanho do arquivo | 2 GB |
| Retenção | até 24 horas |
| Tempo máximo por tarefa | 60 minutos |

Os limites podem ser ajustados no arquivo .env. A capacidade real depende do CPU, memória, espaço em disco e banda do servidor.

## Atualizar uma implantação

No servidor, dentro da pasta do repositório:

```bash
git pull
docker compose up -d --build --scale worker=2
docker compose ps
```

Ver logs:

```bash
docker compose logs -f web
docker compose logs -f worker
docker compose logs -f redis
docker compose logs -f caddy
```

## Desenvolvimento

Para subir todos os serviços em um ambiente Docker:

```bash
cp .env.example .env
docker compose up --build
```

O site responde em https://localhost. O certificado local do Caddy pode exigir confiança no navegador.

Para execução Python fora do Docker, instale Python 3.11+, FFmpeg e Redis. Configure VIDOWN_REDIS_URL=redis://localhost:6379/0, instale as dependências e execute a API e o worker em terminais separados:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Em outro terminal:

```bash
source .venv/bin/activate
python -m app.worker
```

Execute os testes com:

```bash
pip install pytest
pytest
```

## Uso responsável

Use o ViDown somente com vídeos que você criou, que estão sob licença adequada ou para os quais recebeu autorização. Respeite direitos autorais, privacidade e os termos de cada plataforma. O serviço não acessa conteúdo privado, não importa cookies, não solicita senhas e não contorna DRM, autenticação ou paywalls.

Leia também [Termos de uso](/terms) e [Política de privacidade](/privacy).

## Licença

MIT. Consulte [LICENSE](LICENSE).