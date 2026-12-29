# Usar no Windows

A esteira não roda direto no Windows. Ela roda dentro do **WSL**, o Ubuntu que a própria Microsoft oferece dentro do Windows. Você **não precisa instalar Python, Node nem ffmpeg no Windows**: o que falta entra no Ubuntu durante a instalação.

O que foi testado e o que não foi: a instalação e um vídeo completo foram feitos em um Ubuntu 24.04 limpo, sem Python nem Node, com 8 GB de memória. É o mesmo sistema que o WSL instala, mas ainda **não foi testado em um computador com Windows de verdade**.

## O que o computador precisa

- Windows 11, ou Windows 10 atualizado (versão 2004 ou mais nova).
- 16 GB de memória. O WSL usa metade dela, a não ser que você mude (veja "Memória").
- Uns 25 GB livres no disco.
- Permissão de administrador, só no passo 1.

## Instalar (uma vez)

**1. Ubuntu.** Clique com o botão direito no menu Iniciar, abra **Terminal (Administrador)** e rode:

```powershell
wsl --install -d Ubuntu-24.04
```

Reinicie o computador se ele pedir. Abra o **Ubuntu** pelo menu Iniciar e crie um usuário e uma senha. A senha não aparece enquanto você digita; é normal.

**2. Programas do sistema.** No Ubuntu. Pede a senha do passo 1:

```bash
sudo apt-get update && sudo apt-get install -y curl git ffmpeg python3-venv libnss3 libegl1 libgles2 libatomic1
```

**3. Esteira.** Baixa cerca de 6 GB:

```bash
cd ~ && git clone https://github.com/fabiopapais/video-edit.git
cd video-edit
./instalar.sh
```

No fim precisa aparecer "Tudo certo". Não trabalhe em uma pasta dentro de `/mnt/c` (o disco do Windows): é muito mais lento, e o instalador recusa.

**4. Claude Code, também dentro do Ubuntu:**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Feche e abra o Ubuntu de novo.

## Usar no dia a dia

1. Abra o **Ubuntu** e rode `cd ~/video-edit && claude`.
2. Para colocar um vídeo, abra o Explorador de Arquivos do Windows e cole na barra de endereço `\\wsl.localhost\Ubuntu-24.04\home\SEU-USUARIO\video-edit\entrada`. Arraste o arquivo para lá. Vale criar um atalho.
3. Peça a edição ao Claude. Para ver a revisão ou os vídeos prontos, diga "abre para mim": eles abrem no Windows.

Os vídeos prontos ficam em `videos\...\2-pronto`, na mesma pasta. Copie para onde quiser.

## Memória

Com 16 GB, o WSL fica com 8 GB, o suficiente para um vídeo curto, um por vez. Para dar mais folga, crie no Windows o arquivo `C:\Users\SEU-NOME\.wslconfig` com:

```ini
[wsl2]
memory=12GB
```

Depois rode `wsl --shutdown` no Terminal do Windows e abra o Ubuntu de novo.

## Se algo der errado

- **"WSL não encontrado" ou erro de virtualização:** ative a virtualização na BIOS do computador e confira se o Windows está atualizado.
- **O render para no meio ou aparece "Killed":** faltou memória. Feche programas pesados e aumente o limite acima.
- **Qualquer outra coisa:** rode `./esteira checar` e mostre o resultado ao Claude.
