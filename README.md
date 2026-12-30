# Samurai Shodown RPG (Neo Geo CD): tradução não oficial para português do Brasil

Tradução de fãs de **Shinsetsu Samurai Spirits: Bushidou Retsuden** (SNK, Neo Geo CD, 1997), conhecido como *Samurai Shodown RPG*. Foi feita a partir da **tradução de fãs para o inglês, versão 1.10**, com acentos, cedilha e letras minúsculas.

> **Status: beta 4.** O jogo inteiro está em português, mas a segunda campanha ainda não foi jogada do começo ao fim. [Conte o que encontrar](../../issues/new/choose).

## O que está traduzido

| Parte do jogo | Situação |
|---|---|
| Campanha 1, *Descida das Trevas* | Em português |
| Campanha 2, *Lamento das Flores Pálidas* | Em português |
| Itens, golpes, inimigos e mensagens de batalha | Em português |
| Menus, ajustes, telas de salvar e de continuar | Em português |
| Abertura, letreiros, créditos da abertura e aviso inicial | Em português |
| Tela de título ("Contos do Bushido") | Em português |
| Telas de carregamento ("Carregando") | Em português |
| Siglas HP, SP, EXP, STR, SPD, ATK, DEF, EVD e LCK | Mantidas de propósito |
| Vozes | Em japonês, sem dublagem |

## Onde funciona

| Onde | Situação |
|---|---|
| Neo Geo CD | A beta 3 funcionou no console. A beta 4 ainda não foi testada nele |
| Emuladores (RetroArch com NeoCD, MAME) | A beta 4 abre e roda |
| **MiSTer FPGA** | **Não funciona por enquanto.** O jogo para com "ADDRESS ERROR" depois da primeira tela, tanto em `.chd` quanto em `.bin/.cue` |

A causa do erro no MiSTer ainda não foi encontrada. Se você joga nele, [conte](../../issues/new/choose) se a versão em inglês 1.10, sem alterações, também para.

## O que já foi testado e o que não foi

**No Neo Geo CD de verdade:** a beta 3, que tinha só a primeira campanha, abriu e rodou traduzida.

**A beta 4, só em emulador:** abertura, título, escolha de herói e de capítulo, começo das duas campanhas, uma batalha completa, menus, ajustes e a tela de continuar. O texto de todas as falas foi relido de dentro do disco gerado e confere com o roteiro.

**Ainda não testado:**

- As duas campanhas jogadas do começo ao fim.
- Lojas, batalhas da segunda campanha, chefes e telas finais.
- A beta 4 no Neo Geo CD de verdade.

Por isso, salve com frequência e em mais de um espaço.

## Como aplicar

Você precisa da sua própria cópia do jogo **já com a tradução para o inglês 1.10**. O arquivo usado é o **Track 01 (.bin)**, com 286.722.912 bytes (CRC32 `7ab83e03`). **Este repositório não contém o jogo nem a BIOS**, e pedidos deles serão fechados. A versão japonesa original e a inglesa 1.0 não servem.

1. Baixe o pacote na página de [releases](../../releases), descompacte e abra `samurai-rpg-ptbr-aplicador.html` no navegador, em um computador.
2. Escolha o Track 01 da versão em inglês 1.10. Tudo acontece no seu computador e nada é enviado.
3. Baixe o Track 01 novo e coloque numa **cópia** da pasta do jogo, no lugar do antigo e com o mesmo nome. As outras faixas e o `.cue` continuam iguais.
4. Se usa `.chd`, gere o arquivo de novo a partir dessa pasta.

Na dúvida, abra o aplicador e escolha o Track 01 da pasta montada: a página diz se ele já está em português. O resultado correto tem CRC32 `049398b2`.

Não use um estado salvo do emulador (save state) feito em outra versão, porque ele traz de volta os textos antigos. Os saves normais do jogo não são alterados pela tradução.

## Como relatar um erro

Use os [formulários do projeto](../../issues/new/choose). Se preferir relatar em outro lugar, copie e preencha:

```
Onde estava (lugar e o que tinha acabado de fazer):
Herói e campanha:
O que apareceu:
O que você esperava:
Emulador e versão, ou console:
Captura de tela:
```

## Créditos e aviso legal

**Projeto e curadoria:** Rafael "Riris" Barbosa ([@HeresAChallenger](https://github.com/HeresAChallenger)).

**Coautoria:** Claude (Anthropic), que fez a maior parte do trabalho técnico e da tradução.

**Tradução para o inglês usada como base:** Jeff Nussbaum, Justin Gibbins, Pennywise e combustocrat. Eles não participam deste projeto.

**Letra dos letreiros da abertura:** Protest Revolution, sob a [SIL Open Font License 1.1](https://openfontlicense.org).

Samurai Shodown pertence à SNK e aos demais detentores de direitos. Este é um projeto de fãs, gratuito, sem fins comerciais e sem vínculo com eles nem apoio deles. Não venda a tradução nem cópias do jogo traduzido, e não distribua o jogo nem a imagem já traduzida: compartilhe só o aplicador.

As ferramentas têm [licença MIT](LICENSE). A licença não cobre o jogo, nem a tradução dos textos dele.
