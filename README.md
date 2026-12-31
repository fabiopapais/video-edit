# Esteira de vídeos

Você entrega o vídeo cru, escolhe um estilo e recebe o Reel pronto: cortado, com legendas, artes, música e capa. Com a sua marca ou sem marca nenhuma. Quem opera a esteira é o [Claude Code](https://code.claude.com/docs/en/setup); você só conversa e aprova.

O vídeo e a voz **não saem do computador** para transcrever, cortar ou renderizar. O Claude vê a transcrição e alguns quadros parados para montar o plano.

## Começar

**Linux:**

```bash
git clone https://github.com/fabiopapais/video-edit.git
cd video-edit && ./instalar.sh
```

**Windows:** funciona dentro do WSL, o Ubuntu da Microsoft; não precisa instalar Python. No Terminal (Administrador), rode `wsl --install -d Ubuntu-24.04`, abra o Ubuntu e rode:

```bash
sudo apt-get update && sudo apt-get install -y curl git ffmpeg python3-venv libnss3 libegl1 libgles2 libatomic1
cd ~ && git clone https://github.com/fabiopapais/video-edit.git && cd video-edit && ./instalar.sh
curl -fsSL https://claude.ai/install.sh | bash
```

Baixa de 4 a 6 GB. O ideal são 16 GB de memória. Com 8 GB, a esteira usa um modelo de transcrição menor e demora mais; isso ainda não foi testado em um computador assim. O Windows de verdade ainda não foi testado, só um Ubuntu igual ao do WSL.

## Usar

**Abra o Claude nesta pasta e diga "vamos começar".** Na primeira vez, ele confere a instalação, pergunta da sua marca e ajuda com o primeiro vídeo. Em toda conversa, procura atualizações sozinho.

Para ver a página da esteira, diga "abre a página da esteira" ou abra [`comece-aqui.html`](comece-aqui.html) no navegador, com dois cliques. O GitHub não mostra essa página; é preciso ter baixado a pasta.

Tudo está nela: montar o pedido, acompanhar e aprovar os vídeos, ver estilos e músicas, configurar a marca, instalar passo a passo e resolver problemas.

## Alguns estilos

São 14 que saem prontos, e mais uns 30 que o Claude desenha para cada vídeo. Em cada imagem: capa, palavra de impacto, lista, logo e encerramento, com uma marca inventada e uma pessoa desenhada.

**Circuito**
![Estilo Circuito](estilos/heditor/circuito.jpg)

**Lousa de aula**
![Estilo Lousa de aula](estilos/heditor/lousa-de-aula.jpg)

**Podcast**
![Estilo Podcast](estilos/heditor/podcast.jpg)

**Marca viva**, com as suas cores
![Estilo Marca viva](estilos/marca-viva/amostra.jpg)

## Para quem mexe no código

[Como funciona](guia/como-funciona.md), [criar um estilo](guia/novo-estilo.md), [uma cópia para cada marca](guia/copias.md), [formato da marca](marca/LEIA-ME.md).

## Créditos

A renderização é do [heditor](https://github.com/pycodebr/heditor) e do HyperFrames; a transcrição, do faster-whisper; o recorte da pessoa, do MediaPipe; a redução de ruído, do DeepFilterNet. As músicas são do [Mixkit](https://mixkit.co/license/#musicFree), baixadas na hora do uso. A letra da página é a Geist (licença OFL, em `guia/pagina/`).
