# Histórico de alterações

## 1.2.0 — 2026-12-28

### Funcionalidades

- Modo compacto do cronômetro com iniciar/pausar, finalizar e retorno à janela normal. A sessão e o tempo são preservados ao alternar os modos e é possível iniciar outra sessão sem sair do compacto.
- Tipos de estudo, preferência persistente de tema claro/escuro e Histórico com gráficos, filtros e totais por dia, semana e mês.

### Correções e estabilidade

- O cronômetro deixou de consultar o SQLite periodicamente durante a contagem; checkpoints e transições continuam persistidos pelos serviços de sessão.
- A migração do banco v1 para v2 preserva sessões anteriores e cria um backup antes de alterar o esquema.
- A matriz Windows de testes nativos evita o bloqueio da captura visual; o build isolado inclui o hook exigido pelos testes e valida os fluxos externos do executável em ambos os temas.

### Instalação e atualização

Extraia todo o conteúdo de `StudyTimer-Windows-v1.2.0.zip` e execute `StudyTimer.exe` dentro da pasta `StudyTimer`. Não é necessário instalar Python. Mantenha `_internal` ao lado do executável. Para atualizar, feche o programa e substitua a pasta do aplicativo; o histórico fica em `%LOCALAPPDATA%\StudyTimer\`, separado do pacote. Confira o arquivo `.sha256` antes da instalação.

### Limitações conhecidas

- O executável não possui assinatura de código; o Windows pode exibir um aviso do SmartScreen.
- O aceite manual em Windows limpo e as transições físicas de suspensão/hibernação dependem de um ambiente de teste apropriado.
