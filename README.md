# Hill Climb Racing 2 (fan homebrew) para PS3

O zip original é um projeto **Godot 3** (GDScript). O Godot não exporta para PS3, então este
projeto é um **port nativo em C** para o SDK homebrew **PSL1GHT**, no estilo Hill Climb Racing:
física própria de carro com suspensão, terreno procedural infinito, moedas, combustível, HUD e
telas de título / game over. Os sprites vêm do projeto original (licença MIT, ver
`assets_src/LICENSE-original-hill-climb-racing.txt`). Não é um produto da Fingersoft.

## Controles
- R2 / Direita / X: acelerar (no ar, inclina o nariz para cima)
- L2 / Esquerda / Quadrado: frear / ré (no ar, inclina o nariz para baixo)
- X ou START: iniciar / tentar de novo

## Gerar o PKG
Precisa do [ps3toolchain](https://github.com/ps3dev/ps3toolchain) (inclui PSL1GHT):

    export PS3DEV=/usr/local/ps3dev
    export PSL1GHT=$PS3DEV
    export PATH=$PATH:$PS3DEV/bin:$PS3DEV/ppu/bin
    make pkg          # gera hcr2ps3.pkg

Instale o `.pkg` em um PS3 com CFW/HEN (Package Manager > Install Package Files).

## Testar no PC (sem PS3)
    make host && mkdir -p out && ./host_test out   # grava out/title.ppm, play*.ppm, over.ppm

## Estrutura
- `source/game.c`: jogo inteiro (física, terreno, render por software 640x360)
- `source/main_ps3.c`: vídeo RSX 720p, controle e loop principal
- `source/assets.c`: sprites convertidos (`tools/convert_assets.py` regenera a partir de `assets_src/`)
- `Makefile`, `sfo.xml`, `ICON0.PNG`: empacotamento

## Estado
O núcleo do jogo foi compilado e simulado no PC (física estável, 300+ m percorridos, coleta de
moedas/combustível, telas). A camada PS3 e o `make pkg` **não foram compilados nem testados em
hardware**: o ambiente onde isso foi feito não tem o toolchain PS3. Se der erro de compilação em
algum nome de função do PSL1GHT, ele estará em `source/main_ps3.c` (poucas linhas). Sem áudio.

## Sem PC (só iPhone/iPad): compilar no GitHub
1. Crie uma conta grátis em github.com e um repositório novo (branch `main`).
2. Envie o conteúdo desta pasta (no site: Add file > Upload files; mantenha a pasta `.github`).
3. Aba Actions > "Build PS3 PKG" > Run workflow. Ao terminar, baixe o artefato `hcr2ps3-pkg` (um zip com o `.pkg`).
4. Copie o `.pkg` para um pendrive FAT32, pasta `packages` (app Arquivos do iOS + adaptador USB), e instale no PS3.
