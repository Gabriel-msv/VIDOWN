# ViDown

> Baixe e recorte vídeos públicos ou conteúdos que você tem autorização para salvar.

ViDown é uma aplicação web local para analisar links do YouTube, TikTok e Instagram, escolher resolução e formato e baixar um trecho definido por início e fim.

## Recursos

- Análise de vídeos públicos do YouTube, TikTok e Instagram, quando o site disponibiliza acesso sem autenticação.
- Escolha de qualidade: melhor disponível, 2160p, 1440p, 1080p, 720p, 480p ou 360p (limitada ao que a fonte oferece).
- Saída em MP4, MKV, WEBM, MP3 ou M4A.
- Recorte por início e fim, com precisão de segundos.
- Progresso de download, velocidade e estimativa de tempo quando fornecidos pela fonte.
- Interface responsiva em português.
- Execução local: o vídeo não é enviado a um serviço de terceiros.

## Requisitos

- Python 3.11 ou superior.
- FFmpeg instalado e disponível no `PATH`.
- Dependências Python listadas em `requirements.txt`.

### Instalação local

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000).

### Docker

```bash
docker compose up --build
```

A interface ficará disponível em `http://127.0.0.1:8000`. O Compose publica a porta apenas no endereço local.

## Como usar

1. Cole a URL de um vídeo público e clique em **Analisar vídeo**.
2. Confira o título e selecione a qualidade e o formato.
3. Para baixar apenas uma parte, habilite **Recortar vídeo** e informe início e fim em segundos.
4. Clique em **Preparar download** e aguarde o processamento.
5. Salve o arquivo gerado.

## Limitações

- Cada plataforma muda seus formatos e regras com frequência. Um link pode deixar de funcionar sem aviso.
- Conteúdos privados, restritos por login, protegidos por DRM ou indisponíveis publicamente não são suportados.
- O projeto não importa cookies, não solicita senhas e não tenta contornar paywalls, DRM, autenticação ou controles de acesso.
- Para alguns vídeos, a plataforma pode limitar a qualidade ou impedir a extração. O seletor mostra preferências; a disponibilidade real depende da fonte.
- A seleção de trecho depende do FFmpeg. Cortes podem ser ajustados a keyframes, então o início/fim pode variar ligeiramente em alguns formatos.

## Uso responsável

Use o ViDown somente com vídeos que você criou, que estão sob licença adequada ou para os quais você recebeu autorização de download. Respeite direitos autorais, privacidade e os termos aplicáveis de cada plataforma. O usuário é responsável por verificar se possui autorização para salvar e reutilizar o material.

## Desenvolvimento

```bash
pip install -r requirements.txt
pip install pytest
pytest
```

A API oferece `GET /api/health`, `POST /api/inspect`, `POST /api/download`, `GET /api/jobs/{job_id}` e `GET /api/jobs/{job_id}/file`.

## Licença

MIT. Consulte `LICENSE`.
