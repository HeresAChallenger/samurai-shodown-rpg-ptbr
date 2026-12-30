# Como contribuir

## Relatar um erro ou dar opinião

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie o jogo, a BIOS, links para eles nem o roteiro em inglês extraído**, em relatos ou em pull requests. Capturas de tela podem.

## Corrigir um texto

Os textos ficam na pasta `pt/`:

- `c1/` e `c5/`: falas da primeira campanha. `c2/`: falas da segunda. Uma fala por linha, com o número dela no começo.
- `MSGD1000.txt` e `v11.txt`: algumas falas da primeira campanha.
- `prog.txt`, `batalha.txt` e `inimigos.txt`: menus, itens, golpes e inimigos, no formato `inglês=português`.
- `indice.txt`: liga o número de cada fala à posição dela no jogo. Não edite.

Nas falas, `|` separa as linhas e `>` começa uma opção de resposta. Não mude o número da fala nem as marcas com `{ }`, `< >`, `$` e `@`. Cada linha tem até 32 letras; o programa avisa quando uma passa disso.

## Gerar o aplicador

É preciso Python 3 com `numpy`, `scipy` e `Pillow`, a fonte DejaVu Serif Bold instalada e o Track 01 da versão em inglês 1.10.

```sh
mkdir -p en out
cp "/caminho/do/Track 01.bin" en/t1.bin
cd ferramentas
python3 iso.py ../en/t1.bin ../en/fs
python3 disco2.py
node testa.mjs
```

O `disco2.py` grava em `out/` o aplicador e um Track 01 de teste. O `testa.mjs` aplica a tradução como o navegador faria e compara o resultado. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
