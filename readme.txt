================================================================================
MOCIO - MONITOR DE OCIOSIDADE E CONTROLADOR DE TELA (DOCUMENTACAO DO .INI)
================================================================================

VISAO GERAL
-----------
O mocio monitora a ociosidade do computador (teclado e mouse) e controla a
interacao com a TV conforme as regras definidas no arquivo mocio.ini.

Caracteristicas principais da configuracao:
- Toda a configuracao fica centralizada no mocio.ini.
- O programa nao grava estado de ociosidade no .ini durante a execucao.
- A edicao do arquivo e manual (ou aberta via "Editar ini" no menu do tray).
- O campo "token" na secao [TV] e atualizado apenas quando voce aciona
  explicitamente "Gerar token" no menu do tray.

================================================================================
SECAO [MONITOR] - DETECCAO DE OCIOSIDADE E TRANSICOES
================================================================================
Define quando o PC passa de ATIVO para OCIOSO, quando retorna a ATIVO e como
o envio de comandos de energia e controlado.

- time (numero em segundos | ex.: 600)
  Tempo sem atividade de teclado ou mouse para considerar o PC ocioso.
  Usar 0 desativa a entrada automatica em ociosidade.

- poll_interval (numero em segundos | ex.: 2.0)
  Intervalo entre cada verificacao do tempo de ociosidade no loop.
  Valores menores aumentam a agilidade; valores maiores reduzem leituras.

- return_tolerance (numero em segundos | ex.: 3.0)
  Limite de ociosidade abaixo do qual o programa considera que o usuario
  voltou a ficar ativo apos um periodo ocioso.

- cooldown_seg (numero em segundos | ex.: 5.0)
  Intervalo minimo obrigatorio entre acoes de comando para evitar disparos
  repetidos em curto espaco de tempo.

- disable_power_on_idle (booleano: true/false | ex.: true)
  Quando true, impede o envio de comando de energia quando o PC entra no estado
  ocioso apos ficar sem atividade pelo tempo configurado em "time".

- enable_power_on_return (booleano: true/false | ex.: true)
  Define se deve tentar enviar comando de energia quando o PC sai do estado
  ocioso e volta a ficar ativo.

================================================================================
SECAO [TV] - CONEXAO, IDENTIFICACAO E REGRAS DA TV
================================================================================
Define os dados de rede da TV, autenticacao e filtros de seguranca antes do
envio do comando de energia.

- ip (texto / IPv4 | ex.: 192.168.15.26)
  Endereco IP local da TV na rede.

- mac (texto / endereco MAC | ex.: AA:BB:CC:DD:EE:FF)
  Endereco fisico (MAC) da TV na rede, usado para identificacao do aparelho
  e cenarios de rede/despertar quando aplicavel.

- port (inteiro | ex.: 8002)
  Porta de comunicacao WebSocket/API da TV (tipicamente 8002 em modelos
  Samsung recentes).

- nome_app (texto | ex.: PCMS-Control)
  Nome do cliente/aplicacao informado a TV durante a conexao e pareamento.

- token (texto | inicialmente vazio)
  Token de autenticacao obtido no pareamento com a TV. Atualizado apenas ao
  clicar em "Gerar token" no menu do tray.

- timeout_ws (numero em segundos | ex.: 2.0)
  Tempo limite de espera para resposta de rede/WebSocket antes de abortar a
  tentativa.

- key_power (texto | ex.: KEY_POWER)
  Codigo da tecla remota enviada para controle de energia (padrao: KEY_POWER).

- skip_if_standby (booleano: true/false | ex.: true)
  Quando true, nao envia comando ao entrar em ociosidade se a TV ja estiver
  em standby ou sem resposta confiavel de estado.

- skip_if_art_on (booleano: true/false | ex.: true)
  Quando true, nao envia comando ao entrar em ociosidade se o Modo Arte
  (art_mode) estiver ativo ("on") ou indefinido.

================================================================================
SECAO [TRAY] - BANDEJA DO SISTEMA (SYSTEM TRAY)
================================================================================
Controla a exibicao do icone na bandeja do sistema ao lado do relogio.

- on_tray (booleano: true/false | ex.: true)
  Quando true, exibe o icone na bandeja do sistema com o menu
  ("Editar ini", "Gerar token" e "Sair").
  Quando false, nao exibe o icone no tray e evita carregar recursos
  graficos do tray.

- icon_path (caminho de arquivo | ex.: mocio.ico)
  Caminho do icone .ico (relativo a pasta do executavel/script ou absoluto).
  Se nao existir, usa um icone simples de contingencia.

- name (texto | ex.: mocio)
  Nome exibido na identificacao do icone e no texto ao passar o mouse
  (tooltip).

================================================================================
SECAO [LOCK] - CONTROLE DE INSTANCIA UNICA
================================================================================
Impede que multiplas instancias do programa rodem simultaneamente.

- enabled (booleano: true/false | ex.: true)
  Ativa ou desativa o bloqueio de instancia unica.

- file (caminho de arquivo | ex.: mocio.lock)
  Nome ou caminho do arquivo de trava usado para manter o bloqueio exclusivo
  enquanto o processo esta ativo.

================================================================================
MODELO DE REFERENCIA (mocio.ini)
================================================================================

[MONITOR]
time = 600
poll_interval = 2.0
return_tolerance = 3.0
cooldown_seg = 5.0
enable_power_on_return = false

[TV]
ip = 192.168.15.26
mac =
port = 8002
nome_app = PCMS-Control
token =
timeout_ws = 2.0
key_power = KEY_POWER
skip_if_standby = true
skip_if_art_on = true

[TRAY]
on_tray = true
icon_path = mocio.ico
name = mocio

[LOCK]
file = mocio.lock
enabled = true