# Victory Engine Deck com o runtime local

`scripts/Start-EngineDeck.py` conecta a interface do projeto
[luiksksk/public-changes-dedsec](https://github.com/luiksksk/public-changes-dedsec)
ao checkpoint `d009930` do Victory RTX2080. Não modifica o renderer.
Interface externa GPL-3.0-or-later: revisão testada `9746bb7`.

Requisitos: Python 3.12, Pillow e checkout do Deck ao lado deste repositório.
`VICTORY_DECK_ROOT` permite indicar outra pasta para a interface.
O launcher não baixa nem atualiza executáveis automaticamente.

O manifesto local `../auditoria/deck-d009930.json` contém o hash SHA256
da build Release de `d009930`; o iniciador confere o hash antes de executar
`target/release/victory-d009930.exe`. A configuração de caminhos continua
em `../auditoria/victory-8gb-local.toml`. O perfil reproduz o ramo padrão
de `scripts/Start-Reference.ps1` desse commit.

```powershell
python scripts/Start-EngineDeck.py --check # verifica hash e configuração
python scripts/Start-EngineDeck.py         # abre a interface
python scripts/Start-EngineDeck.py --play  # abre a interface e inicia o jogo
```

Recursos integrados:

- Iniciar/encerrar jogo e acompanhar telemetria do processo.
- Aquecer shaders pelo comando nativo `translate --cache --jobs N`.
- Acessar as pastas e criar backups de saves pelo Deck.
- Manter saves e cache originais e logs separados por execução.

DLSS, geração de frames, seleção de outros motores, atualização de runtimes
e limpeza automática de memória ficam desativados neste perfil. Não são
configurações do checkpoint original. Pipelines são preparados no jogo;
`translate --pipelines` é diagnóstico e não substitui um cache completo de
pipelines. Por isso o botão de preload não apresenta essa função como pronta.

O runtime do Deck permanece instalado separadamente para rollback. Abrir
o Deck pelo adaptador deste repositório é necessário para usar esta integração.
O iniciador canônico local `J:\GTA6\Iniciar-VIctory.cmd` aponta ao adaptador.
