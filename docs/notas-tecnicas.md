# Notas técnicas

- **Disco:** Track 01 em MODE1/2352. O arquivo base é a versão em inglês 1.10 (286.722.912 bytes, CRC32 `7ab83e03`). A beta 4 altera 827 setores e recalcula EDC e ECC. Resultado: CRC32 `049398b2`.
- **Aplicador:** guarda só a diferença (XOR) entre os setores e confere cada um antes e depois. Sem o arquivo original, os dados não formam nada legível.
- **Falas:** arquivos `MSGD*.PRG`, sem compressão. A primeira palavra é o tamanho da tabela de ponteiros de 16 bits, e os demais ponteiros são relativos ao fim dela.
- **Letras:** o código `0x212A+n` mostra o bloco `n` (16x16) de `CHIP000F.SPR`. Cada bloco traz duas letras de 8 pixels. A montagem redistribui os pares de letras conforme o texto em português.
- **Caixa de texto:** 16 blocos por linha (32 letras), duas linhas por página. Linha cheia não leva quebra.
- **Controles:** 0 quebra, 1 pausa, 2 e 3 opções, 5 número, 6 e 7 quem fala, 8 espera, `FFFF` fim.
- **`PROG.PRG`:** itens, golpes, descrições, menus, textos de batalha e perfis dos heróis.
- **`EMP_*.PRG`:** nomes e golpes dos inimigos, usados pelas duas campanhas.
- **Telas de salvar e de continuar:** a última linha foi aproximada em `PROG.PRG` para "Cancelar" caber na moldura.
- **Desenhos:** `logo.py` e `miniatura.py` (logotipo), `letreiros.py` e `creditos.py` (abertura), `aviso.py` (primeira tela), `telas.py` (carregamento e telas finais), `rotulos.py`, `extra.py` e `batalha.py` (rótulos dos menus e da batalha).

## Travamento no MiSTer FPGA

A tela "ADDRESS ERROR" vista na beta 3 aponta para `0x13262e`, em `EXT_SYS.PRG`, na rotina que percorre a lista de arquivos do disco. A tradução não altera essa rotina nem os setores da lista. O erro não apareceu no MAME (`neocdz`) nem no núcleo NeoCD do RetroArch. A causa ainda não foi comprovada.
