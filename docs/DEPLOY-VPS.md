# Implantação pública do ViDown

Este procedimento publica o ViDown em um servidor Linux com Docker Compose. O servidor executa a interface, a API, a fila, os workers de mídia e o HTTPS. Não basta ativar GitHub Pages: o downloader precisa executar yt-dlp/FFmpeg e manter os arquivos em disco.

## 1. O que você precisa

- Um servidor Linux com Docker Engine e o plugin Docker Compose.
- Um domínio ou subdomínio que você controla.
- Um endereço IPv4 público para o servidor.
- Pelo menos 2 vCPU, 4 GB de RAM e espaço em disco persistente. Para downloads 4K simultâneos, prefira mais CPU, memória e armazenamento.
- Portas TCP 80 e 443 liberadas no firewall do provedor e no firewall do sistema.

Os arquivos podem chegar a 2 GB por tarefa. Dimensione o disco considerando downloads simultâneos, retenção de 24 horas e margem livre. O ViDown recusa novas tarefas quando o espaço livre fica abaixo de duas vezes o limite configurado de arquivo, mais 512 MB de margem. Esse bloqueio não substitui o dimensionamento correto do servidor.

## 2. Configure o DNS

No painel do domínio, crie um registro A para o subdomínio escolhido apontando para o IPv4 do servidor. Se você criar um registro AAAA, ele também precisa apontar para um IPv6 funcional e acessível. Não publique um AAAA que não esteja roteado corretamente.

Exemplo ilustrativo: `down.seudominio.com` → `203.0.113.10`. Substitua pelo seu domínio e IP reais.

## 3. Instale Docker

Instale Docker Engine e o plugin Docker Compose seguindo a documentação oficial adequada à distribuição Linux do servidor. Depois, confirme que os comandos `docker` e `docker compose` funcionam no usuário que fará a implantação.

## 4. Baixe o código

```bash
git clone https://github.com/Gabriel-msv/VIDOWN.git
cd VIDOWN
cp .env.example .env
nano .env
```

Edite `.env` e informe seu domínio:

```dotenv
VIDOWN_DOMAIN=down.seudominio.com
VIDOWN_WORKER_REPLICAS=2
VIDOWN_MAX_QUEUE_SIZE=30
VIDOWN_MAX_DOWNLOADS_PER_DAY=10
VIDOWN_MAX_INSPECTIONS_PER_HOUR=30
VIDOWN_JOB_TIMEOUT_SECONDS=3600
VIDOWN_JOB_RETENTION_SECONDS=86400
VIDOWN_MAX_FILESIZE_MB=2048
```

Não coloque senhas ou tokens no repositório. O arquivo `.env` já está no `.gitignore`.

## 5. Libere as portas e inicie

Libere TCP 80 e 443 no firewall do provedor. No firewall Linux, permita também o acesso administrativo SSH apenas a partir das origens necessárias. Não publique as portas internas do Redis nem a porta 8000 do FastAPI.

Valide e suba os serviços:

```bash
docker compose config
docker compose up -d --build --scale worker=2
docker compose ps
```

O Caddy recebe o tráfego público, encaminha para o FastAPI e solicita o certificado HTTPS. A emissão automática depende do DNS já apontar para o servidor e das portas 80/443 estarem acessíveis.

## 6. Verifique o site

Abra `https://down.seudominio.com`. O endpoint de saúde deve responder com estado da aplicação e da fila:

```bash
curl -fsS https://down.seudominio.com/api/health
```

A resposta esperada contém `status: ok` e `queue: ok`. Faça um teste funcional apenas com um vídeo público que você tenha direito de baixar.

## 7. Atualize a aplicação

```bash
cd VIDOWN
git pull
docker compose up -d --build --scale worker=2
docker compose ps
```

Veja os logs quando necessário:

```bash
docker compose logs --tail=100 web
docker compose logs --tail=100 worker
docker compose logs --tail=100 redis
docker compose logs --tail=100 caddy
```

## 8. Dados e retenção

- Redis usa AOF e um volume Docker persistente para a fila e os estados das tarefas.
- Os arquivos finais ficam em um volume compartilhado pelos serviços web e worker.
- Arquivos e estados de tarefas expiram após até 24 horas.
- Os limites por IP usam hashes em vez de gravar o endereço IP em texto simples.
- Não remova os volumes `vidown-data` ou `redis-data` durante uma atualização normal.

Planeje backups do Redis e do volume de mídia conforme a política de operação do servidor. Não faça backup público dos vídeos enviados pelos visitantes.

## 9. Limites operacionais

O projeto começa com dois workers, até 30 tarefas na fila, 10 downloads por IP/dia, 30 análises por IP/hora, arquivos de até 2 GB e vídeos de até 2 horas. Ajustar esses limites sem aumentar recursos pode causar falta de espaço, lentidão ou indisponibilidade.

## 10. O que ainda depende do operador

Este repositório contém a configuração de implantação, mas não compra servidor, registra domínio, altera DNS nem abre portas no provedor. Esses recursos precisam existir e ser configurados na conta de hospedagem escolhida. Só então o domínio se torna um site público acessível por visitantes.