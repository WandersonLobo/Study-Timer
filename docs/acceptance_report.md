# Aceite do MVP e da distribuição

## Atualização da preparação v1.2.0 — 28/12/2026

O [PR #14](https://github.com/WandersonLobo/Study-Timer/pull/14) integrou as
correções de CI na `develop` em `c700206`. O
[workflow desse commit](https://github.com/WandersonLobo/Study-Timer/actions/runs/52195780192)
aprovou `quality`, `native (light)`, `native (dark)` e `package` no Windows.
O gate do pacote inclui os seis smoke de abertura/migração e os quatro fluxos
externos do executável, sem aceitar casos ignorados. Isso substitui o estado
**pendente** da execução remota descrita na rodada histórica abaixo; os fatos
e hashes daquela rodada permanecem registrados como histórico.

A migração v1→v2, os ciclos do cronômetro, o modo compacto, os relatórios e os
temas têm cobertura automatizada. O aceite em Windows 10/11 limpo e offline,
as transições físicas de suspensão/hibernação e DPI entre equipamentos ainda
precisam de execução própria. O pacote candidato v1.2.0 requer validação antes
da tag e da publicação estável.

Registro de 30/10/2026. Dados sintéticos e bancos temporários, sem dados pessoais.
Ambiente de desenvolvimento: Windows x64, Python 3.12.10, Tcl/Tk 8.6,
dependências fixadas com hashes. Nenhum commit é produzido por esta validação.

## Relatórios e Histórico

| Critério | Resultado | Evidência |
| --- | --- | --- |
| Hoje, semana de segunda a domingo, mês atual e mês selecionado | Aprovado | `test_reports.py`, `test_history.py` |
| Viradas de dia, semana, ano, mês e fevereiro bissexto | Aprovado | Fronteiras meio abertas, sem perda/dupla soma |
| Fusos e DST | Aprovado | Nova York: 23/25 h e fold; São Paulo: meia-noite inexistente; Havana: meia-noite ambígua; Lord Howe: 23,5 h; Apia: dia suprimido |
| 35 s + 35 s = 1 minuto após agregação | Aprovado | 70 segundos no serviço e 1 min nos cartões reais do modelo de UI |
| Snapshot antes do heartbeat, sem dupla soma | Aprovado | Snapshot substitui checkpoint; relatório não escreve no banco |
| Calendário e total selecionados independentes dos cartões | Aprovado | Navegação mensal e seleção de dia em testes integrados |
| Visibilidade ao alternar entre as telas | Aprovado | Teste Tk do empilhamento dos contêineres e navegação visual no executável corrigido |
| Intensidade, dias vazios e sessões zeradas | Aprovado | Faixas absolutas e zero atribuído ao dia de criação |
| 1.000 sessões: consultas em até 2 s | Aprovado | 0,021 s na medição inicial dos três relatórios |
| 1.000 sessões: primeira página com Tk real em até 2 s | Aprovado | 0,205 s; detalhes limitados inicialmente a 50 sessões |

Os tempos são medições locais, não garantias para outro equipamento.

## Fluxos e persistência

| Critério | Resultado | Evidência/limite |
| --- | --- | --- |
| Iniciar, pausar, retomar e finalizar, com nome bloqueado | Aprovado | Callbacks dos botões com Tk real e fonte temporal simulada |
| Janela 900×600 e navegação durante contagem | Aprovado local | Tk real; células sem transbordamento horizontal; Histórico rolável |
| Falha de COMMIT ao fechar e repetição segura | Aprovado | Janela permanece aberta e snapshot não contabiliza espera |
| Falhas de leitura, disco cheio, banco bloqueado/somente leitura | Aprovado automatizado | SQLite real e testes de recuperação/serviço |
| Recuperação após saída abrupta e novo processo | Aprovado | WAL e checkpoints, sem tempo do processo fechado |
| Backup/restauração e retenção | Aprovado | API SQLite, validação e preservação pré-restauração; cenário com Tk real |
| UI com sockets indisponíveis | Aprovado automatizado | Bloqueio por exceção no acesso à API socket; não equivale a firewall do executável |
| Suspensão S3 física | Confirmado pelo usuário | Estado pausado e tempo estável; log `reason=suspend`, banco íntegro |
| Hibernação física | Pendente | Usuário optou por testar ao final; seguir `manual_power_test.md` |
| Todas as escalas DPI e variações de hardware | Pendente | Uma janela mínima local não comprova toda a matriz de equipamentos |

Cada cenário nativo roda em processo próprio, mantendo uma única raiz Tk como
na aplicação. Diálogos são substituídos nos testes automatizados para evitar
modais bloqueantes; a lógica das três escolhas é coberta por `test_ui_states.py`.

## Distribuição

| Critério | Estado |
| --- | --- |
| Build pelo script oficial, smoke, ZIP e SHA-256 | Aprovado local: Python 3.12.10 x64; pip check, Ruff, formatação e mypy; 235 testes e 1 smoke test aprovados |
| Pacote sem dados pessoais ou caminhos privados detectáveis | Aprovado no escopo inspecionado: scanner no onedir e ZIP extraído; inspeção adicional de 420 payloads descomprimidos e 10.758 objetos de código |
| Execução no host de desenvolvimento | Aprovado local: ciclo completo, pausa estável, Histórico rolável, cartões e navegação mensal pela janela real do EXE |
| Substituição da pasta do programa preserva os dados | Aprovado local: SHA-256 dos registros sintéticos de sessões/intervalos inalterado antes de novas ações; mesmo esquema/versão |
| Fechamento e reabertura do executável | Aprovado local: saída normal com paused, sem intervalo aberto; novo processo inicializou com os mesmos 6 segundos confirmados |
| Executável em ambiente local sem permissões de rede | Aprovado local: AppContainer=1, sem capabilities de rede; sondagem de conectividade bloqueada; ciclo e Histórico funcionaram |
| Windows limpo sem Python | Pendente por decisão do usuário: VM ainda sem Windows/ISO |
| Windows limpo sem Python e com rede da VM desconectada | Pendente junto ao aceite da VM; seguir o roteiro preparado |

Pacote local: `StudyTimer-Windows-v0.1.0.zip`, 14.397.682 bytes.
SHA-256:

```text
56ecefdf206d02075cde68ab5fb044604606abcf2b2fdd4868b074ba9169a455
```

O build revelou incompatibilidade do altgraph antigo com setuptools sem
pkg_resources; os pins de PyInstaller, hooks e altgraph foram atualizados.
A execução restrita revelou também uma falha de bibliotecas ao escrever em
stderr ausente no EXE sem console. A entrada agora prepara streams ausentes,
e o smoke exige `APPLICATION_READY` após construir a interface. A inspeção
visual encontrou o Histórico encoberto pelo Cronômetro; a navegação foi corrigida
para elevar o contêiner rolável externo. Os candidatos anteriores foram retirados
de `dist`; somente o ZIP corrigido e seu SHA-256 permanecem na saída final.

O teste de rede usou a restrição do sistema operacional no AppContainer, sem
alterar firewall, antivírus ou configurações de privacidade. Ele é distinto do
teste automatizado de sockets e não comprova o cenário da VM sem Python.
Tcl/Tk e Python estão presentes no host; variáveis e PATH de Python foram
retirados do ambiente do executável durante o teste. A comparação de dados
não exercita uma migração de esquema, pois a versão do esquema continua 1.

O pacote só poderá ser declarado aprovado para distribuição após os aceites
pendentes relevantes. Não se considera um host com Python instalado equivalente
a uma VM limpa. Nenhum teste suspende/hiberna o computador automaticamente ou
desativa proteções de segurança do Windows.
O passo a passo do aceite adiado está em
[distribution_acceptance.md](distribution_acceptance.md).

## Privacidade

Os relatórios públicos usam referências genéricas, sem nome de conta, caminho
de perfil, IDs de sessão, inventário do equipamento ou conteúdo pessoal.
Logs de instalação e caches continuam locais e ignorados pelo Git.
A inspeção complementar descomprimiu os módulos PYZ do executável e os `.pyc`
de `base_library.zip`, sem executar o código extraído. Não encontrou o perfil
privado nos payloads nem caminhos de perfil em `co_filename`. Isso não certifica
todos os formatos possíveis de metadados ou segredos. Os logs do aplicativo
usados no aceite contêm códigos/motivos, sem nomes de sessões ou caminhos privados.
Uma busca por formatos conhecidos de credenciais no histórico local não encontrou
ocorrências; isso não certifica todo tipo de segredo. Foi encontrado endereço de
autoria fora do formato noreply do GitHub nos metadados dos commits. O valor não
é reproduzido aqui, e o histórico não foi alterado. Torná-lo público pode expor
essa autoria. Artefatos remotos do GitHub Actions não foram inspecionados.

## Comandos

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m mypy
$env:STUDYTIMER_NATIVE_UI = '1'
.\.venv\Scripts\python.exe -m pytest --basetemp .pytest_cache/mvp-full
.\packaging\build.ps1
Remove-Item Env:STUDYTIMER_NATIVE_UI
```

Na validação final, o script oficial executou as ferramentas de qualidade e
`pytest -m 'not build'` no ambiente novo, seguido de `pytest -m build` após gerar
o onedir. O opt-in nativo estava habilitado também nessa execução do build.

## Bloco 1 — validação posterior do esquema v2 e serviços

Em 04/11/2026, o código-fonte do bloco 1 foi validado em Python 3.12.10 x64 no
Windows, usando apenas bancos temporários e relógios simulados. A migração
preserva os registros anteriores e tem testes de rollback de DDL/COMMIT e
encerramento abrupto antes da confirmação. A restauração de backups v1/v2 e a
proteção da origem durante a retenção também foram verificadas.

Pip check, Ruff, formatação e mypy passaram. A suíte completa aprovou 286 testes,
com cinco pulados: quatro cenários Tk opt-in e um smoke sem pacote gerado.
Executados separadamente com opt-in ativo, os quatro cenários Tk passaram,
confirmando o ciclo e a compatibilidade da interface atual com o esquema v2.
Comandos e cobertura estão em [testes](testing.md#bloco-1--tipos-preferências-e-migração-v1-para-v2).

O executável e o SHA-256 registrados anteriormente pertencem à entrega com
esquema v1. Não houve novo build neste bloco; aqueles aceites não certificam
um pacote contendo v2. Não foram realizados novos testes de energia física ou
Windows limpo. Os controles de tipos, temas e novos gráficos continuam para
os blocos seguintes, que aguardam o commit do usuário.

## Bloco 2 — Cronômetro classificado e Claro/Escuro

Em 04/11/2026, os controles de tipos, gerenciamento e preferência de aparência
foram integrados às duas telas existentes, preservando o esquema v2 e a lógica
temporal. O Histórico continua com o calendário e as consultas anteriores;
os gráficos por período não fazem parte deste incremento.

Pip check, Ruff, formatação e mypy passaram. A suíte com opt-in nativo aprovou
309 testes e pulou somente o smoke sem novo build. Inclui 14 casos Tk reais
nos dois modos, cadastro, recuperação, reabertura, falhas de gravação/leitura,
operação por teclado, navegação e layout com escalas simuladas de 100% a 200%.
As capturas sintéticas do Cronômetro, Histórico e gerenciamento foram conferidas
localmente em Claro/Escuro e nos tamanhos padrão/mínimo. Contraste de links e
estados desabilitados foi ajustado após essa inspeção. Os dados pessoais não
foram utilizados.

Os testes simulam tempo e escala de widgets; não certificam hibernação física,
mudança real de DPI entre monitores ou um pacote novo. Os avisos de fallback
de fonte observados e os comandos estão em [testes](testing.md). O executável
e hash da entrega original permanecem anteriores a este bloco. Ícone,
dependências, build e CI não foram alterados; os blocos 3 e 4 aguardam commit.

## Bloco 3 — Histórico por Dia, Semana, Mês e tipo

Em 04/11/2026, o Histórico passou a apresentar métricas, barras, ranking e
sessões do mesmo período/filtro. Os relatórios conservam segundos e snapshots,
incluem tipos arquivados e Sem tipo, respeitam fronteiras locais históricas e
exibem média parcial do período atual. Não houve alteração no esquema v2,
dados existentes, ícone, dependências ou regras do relógio.

A suíte final aprovou **354 testes**, com somente o smoke do executável pulado
por ausência de novo build. Pip check, Ruff, formatação e mypy passaram. São
42 novos testes do relatório e 16 cenários nativos nos dois temas, incluindo
o novo fluxo de filtros, barras, retorno, data, tema e contagem ativa.

As capturas de Dia/Semana/Mês nos dois modos e do tamanho mínimo foram
inspecionadas com dados sintéticos. Consultas de 1.000 sessões e renderização
da primeira página ficaram abaixo do alvo de dois segundos. Comandos, medidas
e limites detalhados estão em [testes](testing.md).

Não foi certificado um novo executável, Windows limpo, energia física ou DPI
entre monitores. Os testes Tk usam relógio controlado e messageboxes simulados;
não representam a automação externa planejada. A ampliação da CI permanece
reservada ao bloco 4, aguardando o commit do usuário.

## Bloco 4 — CI, regressões e executável

Validação em 04/11/2026, Windows 11, Python 3.12.10 x64 e Tcl/Tk 8.6.15.
O preflight local confirmou desktop de entrada interativo. Foram usados somente
perfis sintéticos e bancos temporários. Não houve alteração de código de
produção, esquema v2, dependências ou ícone, nem acesso ao banco pessoal.

O workflow passa a separar `quality`, `native (light)`, `native (dark)` e
`package`, em push/PR, com timeouts e cancelamento de versões antigas. O pacote
invoca o build oficial com `-DesktopTests`. A exportação prepara JUnit mínimo,
metadados permitidos e PNGs da janela própria, com retenção de sete dias;
bancos, backups, logs e tracebacks brutos não são publicados.

A suíte de regras/persistência aprovou **387 testes**, com 28 casos dependentes
de ambiente excluídos pela seleção explícita; nenhum teste selecionado foi
pulado. O JUnit foi aceito por `ci_checks.py verify --group quality`.
Pip check, Ruff, formatação e mypy passaram em 80 arquivos Python. As sequências
também conferem IDs/status e cardinalidade de intervalos com SQL independente,
sem depender somente do validador de produção.

Os 23 testes do preparador/validador de evidências Windows estão incluídos
nesses 387 casos. Eles verificam hash, matriz pendente, identidade, tipos dos
campos e consistência dos registros sintéticos. `windows_acceptance.ps1` não
executa nem supervisiona transições: é uma entrega preparatória, com
`hardware_certified: false`, mesmo quando os registros declarados são completos.
VirtualBox 7.2.16 foi localizado, mas a consulta COM retornou `E_ACCESSDENIED`;
nenhum convidado Windows foi iniciado ou confirmado nesta rodada.

A matriz nativa aprovou **18 cenários**, sem skips, e seu JUnit passou pela
verificação integral do manifesto. Foram geradas oito capturas de Cronômetro,
Dia, Semana e Mês em Claro/Escuro. As capturas foram abertas e inspecionadas
localmente; não foi usada comparação pixel a pixel. A integração das capturas
revelou uma espera em `Tk.update()`, que tenta esvaziar uma fila alimentada
pelos redesenhos periódicos. Aumentar o prazo isoladamente não resolveu o caso
no ambiente neutro. O diagnóstico por stack confirmou a espera; o capturador
passou a aguardar uma condição pelo loop Tk, com prazo próprio, e o cenário
visual estático cancela seus callbacks periódicos. Ciclos e atualização ao
vivo continuam cobertos pelos outros cenários, sem mudar a aplicação.
Os dois casos visuais corrigidos passaram em 5,77 s no próprio ambiente neutro.
O prazo externo contempla as quatro capturas e encerra a árvore de processos
própria em caso de timeout.
O primeiro build também parou no teste de troca de aparência do Histórico:
a asserção exigia identidade do relatório, embora `app.update()` possa entregar
o refresh periódico e criar um valor equivalente. A comparação foi corrigida
para igualdade de conteúdo, mantendo a seleção e a checagem da nova cor.
Os dois casos relacionados passaram depois da correção. As execuções
interrompidas não geraram um novo ZIP final; as correções foram verificadas
antes da nova execução, sem repetição silenciosa até ficar verde.

### Executável entregue a pedido do usuário

O build oficial seguinte gerou o onedir com esquema v2 e recursos completos.
Nessa execução passaram **387 testes de regras, 18 de Tk e seis smoke do EXE**:
**411 aprovados** nas três camadas, sem skips entre os selecionados. O build
parou nos quatro casos externos: o helper lia pixels do pai com filhos Tk
recortados, e a movimentação do cursor fora da fila de entrada permitia
cliques fora de ordem. A fonte foi corrigida com leitura no controle filho
do próprio PID, movimento/clique na mesma fila e prontidão por execução.
Ruff, formatação e mypy passaram após as correções.

A tentativa de executar novamente os quatro casos foi rejeitada pela ferramenta
como `rejected by user`. Ela não foi repetida. Portanto os quatro casos da fonte
corrigida permanecem **pendentes**, e o job completo `package -DesktopTests`
não foi aprovado nesta máquina. O gate obrigatório continua ativo na CI.

Após a solicitação explícita de finalizar e entregar o `.exe`, o onedir já
gerado pelo script oficial foi copiado completo para `dist/bloco4/StudyTimer/`.
Essa entrega não representa um novo build nem aprovação da bateria externa.
Foi criado um ZIP da pasta completa para transporte, preservando o artefato
histórico anterior. `check_bundle.py` passou na origem, na cópia entregue e
no conteúdo novamente extraído do ZIP. Nenhum perfil de teste foi incluído.

- Executável: `dist/bloco4/StudyTimer/StudyTimer.exe` (2.458.301 bytes).
- ZIP: `dist/StudyTimer-Windows-v0.1.0-bloco4.zip` (14.458.933 bytes).
- Checksum: mesmo nome do ZIP seguido de `.sha256`.

```text
cdc1e44ee46cf368dfccc4e2ad1b5d3f797ed4a0af6988ba9966dd7456613499
```

O `.exe` depende da pasta `_internal` e dos outros recursos ao seu lado.
Para transportar, extraia e preserve a pasta completa do ZIP. A aplicação
mantém os dados em `%LOCALAPPDATA%\StudyTimer\`; eles não ficam nessa pasta
de programa nem são substituídos pela entrega.

Comandos principais desta rodada:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m mypy
.\.venv\Scripts\python.exe -m pytest -m 'not native_ui and not build' --basetemp .pytest_cache/block4-quality-final --junitxml reports/raw/local-quality-final/tests.xml -q
$env:STUDYTIMER_NATIVE_UI = '1'
$env:STUDYTIMER_EVIDENCE_DIR = 'reports/raw/local-native-final/windows'
.\.venv\Scripts\python.exe -m pytest tests/test_native_ui.py --basetemp .pytest_cache/block4-native-final --junitxml reports/raw/local-native-final/tests.xml -q
.\.venv\Scripts\python.exe packaging/ci_checks.py verify reports/raw/local-native-final/tests.xml --group native
.\.venv\Scripts\python.exe packaging/ci_checks.py export reports/raw/local-native-final reports/public/local-native-final
```

### Aceites externos ainda separados

A execução remota da CI não foi iniciada nesta rodada, que ainda aguarda o
commit do usuário. Não foi alterada nem comprovada a proteção da branch:
os checks exigidos e o ensaio de PR deliberadamente falho estão descritos em
[testing.md](testing.md#checks-obrigatórios-no-repositório-remoto).
Os testes locais do gate comprovam sua rejeição de falhas/skips e matrizes
incompletas; não comprovam bloqueio de mesclagem no GitHub.

Windows 10/11 limpo sem Python, operação offline no convidado, transições reais
de suspensão/hibernação e DPI entre monitores permanecem aceites distintos.
Tk real com relógio simulado e mensagens Win32 não certificam energia física.
O controlador e os roteiros estão em [distribuição](distribution_acceptance.md)
e [energia](manual_power_test.md); nenhuma ação colocou o computador pessoal
em suspensão.
