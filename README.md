# mocio - Monitor de Ociosidade e Controlador de Tela

Utilitário em Python para Windows que monitora o tempo de ociosidade do computador (teclado e mouse) e controla a interação com a TV conforme as regras definidas em `mocio.ini`.

## Visão geral

* Toda a configuração fica centralizada no arquivo `mocio.ini`.
* O programa não grava estado de ociosidade no `.ini` durante a execução.
* A edição do arquivo é manual (ou aberta via **Edit ini** no menu do *tray*).
* O campo `token` na seção `[TV]` é atualizado apenas quando você aciona explicitamente **Get token** no menu do *tray*.
* Pode pausar o envio de comandos de energia quando o **Don't Sleep** estiver ativo (`by_enable=1` no `DontSleep.ini`), por meio do módulo `dont_sleep.py`.

## Seção `[MONITOR]` - Detecção de ociosidade e transições

Define quando o PC passa de `ATIVO` para `OCIOSO`, quando retorna a `ATIVO` e como o envio de comandos de energia é controlado.

* **`time`** *(número em segundos | ex.: `600`)*: tempo sem atividade de teclado ou mouse para considerar o PC ocioso. Usar `0` desativa a entrada automática em ociosidade.
* **`poll_interval`** *(número em segundos | ex.: `2.0`)*: intervalo entre cada verificação do tempo de ociosidade no loop. Valores menores aumentam a agilidade; valores maiores reduzem leituras.
* **`return_tolerance`** *(número em segundos | ex.: `3.0`)*: limite de ociosidade abaixo do qual o programa considera que o usuário voltou a ficar ativo após um período ocioso.
* **`cooldown_seg`** *(número em segundos | ex.: `5.0`)*: intervalo mínimo obrigatório entre ações de comando para evitar disparos repetidos em curto espaço de tempo.
* **`disable_power_on_idle`** *(booleano: `true`/`false` | ex.: `true`)*: quando `true`, impede o envio de comando de energia quando o PC entra no estado ocioso após ficar sem atividade pelo tempo configurado em `time`.
* **`enable_power_on_return`** *(booleano: `true`/`false` | ex.: `true`)*: define se deve tentar enviar comando de energia quando o PC sai do estado ocioso e volta a ficar ativo.
* **`dont_sleep_enabled`** *(booleano: `true`/`false` | ex.: `true`)*: quando `true`, verifica o estado do Don't Sleep antes de enviar comandos de energia e bloqueia o disparo se ele estiver habilitado.
* **`dont_sleep_exe`** *(nome ou caminho de executável | ex.: `DontSleep_x64_p.exe`)*: nome do executável (ou caminho completo) do processo do Don't Sleep verificado pelo módulo `dont_sleep.py`. Se o processo não estiver em execução, a verificação não bloqueia ações.
* **`dont_sleep_ini`** *(caminho de arquivo | ex.: `C:\Ferramentas\DontSleep\DontSleep.ini`)*: caminho completo para o arquivo `DontSleep.ini` monitorado pelo módulo `dont_sleep.py`. Se ficar vazio ou o arquivo não existir, a verificação não bloqueia ações.

## Seção `[TV]` - Conexão, identificação e regras da TV

Define os dados de rede da TV, autenticação e filtros de segurança antes do envio do comando de energia.

* **`ip`** *(texto / IPv4 | ex.: `192.0.2.50`)*: endereço IP local da TV na rede.
* **`mac`** *(texto / endereço MAC | ex.: `00:11:22:33:44:55`)*: endereço físico (`MAC`) da TV na rede, usado para identificação do aparelho e cenários de rede/despertar quando aplicável.
* **`port`** *(inteiro | ex.: `8002`)*: porta de comunicação WebSocket/API da TV (tipicamente `8002` em modelos Samsung recentes).
* **`nome_app`** *(texto | ex.: `PCMS-Control`)*: nome do cliente/aplicação informado à TV durante a conexão e pareamento.
* **`token`** *(texto | inicialmente vazio)*: token de autenticação obtido no pareamento com a TV, atualizado apenas ao clicar em **Get token** no menu do *tray*.
* **`timeout_ws`** *(número em segundos | ex.: `2.0`)*: tempo limite de espera para resposta de rede/WebSocket antes de abortar a tentativa.
* **`key_power`** *(texto | ex.: `KEY_POWER`)*: código da tecla remota enviada para controle de energia (padrão: `KEY_POWER`).
* **`skip_if_standby`** *(booleano: `true`/`false` | ex.: `true`)*: quando `true`, não envia comando ao entrar em ociosidade se a TV já estiver em *standby* ou sem resposta confiável de estado.
* **`skip_if_art_on`** *(booleano: `true`/`false` | ex.: `true`)*: quando `true`, não envia comando ao entrar em ociosidade se o Modo Arte (`art_mode`) estiver ativo (`"on"`) ou indefinido.

## Seção `[TRAY]` - Bandeja do sistema (*System Tray*)

Controla a exibição do ícone na bandeja do sistema ao lado do relógio.

* **`on_tray`** *(booleano: `true`/`false` | ex.: `true`)*: quando `true`, exibe o ícone na bandeja do sistema com o menu (**Edit ini**, **Get token** e **Exit**). Quando `false`, não exibe o ícone no *tray* e evita carregar recursos gráficos do *tray*.
* **`icon_path`** *(caminho de arquivo | ex.: `mocio.ico`)*: caminho do ícone `.ico` (relativo à pasta do executável/script ou absoluto). Se não existir, usa um ícone simples de contingência.
* **`name`** *(texto | ex.: `mocio`)*: nome exibido na identificação do ícone e no texto ao passar o mouse (*tooltip*).

## Seção `[LOCK]` - Controle de instância única

Impede que múltiplas instâncias do programa rodem simultaneamente.

* **`enabled`** *(booleano: `true`/`false` | ex.: `true`)*: ativa ou desativa o bloqueio de instância única.
* **`file`** *(caminho de arquivo | ex.: `mocio.lock`)*: nome ou caminho do arquivo de trava usado para manter o bloqueio exclusivo enquanto o processo está ativo.

## Seção `[LOG]` - Registro de eventos para análise

Controla a gravação de eventos relevantes em arquivo com retenção por quantidade de registros.

* **`enabled`** *(booleano: `true`/`false` | ex.: `true`)*: ativa ou desativa a gravação do arquivo de log.
* **`file`** *(caminho de arquivo | ex.: `mocio.log`)*: nome ou caminho do arquivo de log (relativo à pasta do executável/script ou absoluto).
* **`max_entries`** *(inteiro | ex.: `500`)*: quantidade máxima de linhas mantidas no arquivo de log, descartando os registros mais antigos ao ultrapassar o limite.

## Compatibilidade atual

Hoje o **mocio** está configurado e validado para **TVs Samsung** na rede local (comunicação via WebSocket na porta `8002`, pareamento por `token` e verificações de estado / Modo Arte), sem suporte nativo testado para outras marcas de TV.

* **TVs Samsung:** foco atual do projeto, com ajustes em `[TV]` (`port`, `token`, `key_power`, `skip_if_standby` e `skip_if_art_on`).
* **Outras marcas de TV:** não há garantia de funcionamento sem adaptar a camada de controle.
* **Variações por modelo e firmware:** alguns comandos ou comportamentos (como Modo Arte ou estado de energia) podem variar conforme o ano e o firmware da TV Samsung.

## Compilação

Para compilar o executável (`mocio.exe`) no Windows a partir da pasta raiz do projeto usando **PyInstaller** com o `.venv` ativo, execute no PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pyinstaller --onefile --noconsole --clean --icon mocio.ico --name mocio --hidden-import tv_ctrl --hidden-import tray_ui --hidden-import dont_sleep --hidden-import logger_util --hidden-import pystray --hidden-import PIL --hidden-import samsungtvws --exclude-module tkinter --exclude-module unittest --exclude-module pydoc --exclude-module sqlite3 mocio.py
```

Notas sobre os parâmetros:

* **Imports ocultos (`--hidden-import`):** inclui `tv_ctrl`, `tray_ui`, `dont_sleep`, `logger_util`, `pystray`, `PIL` e `samsungtvws`.
* **Exclusões (`--exclude-module`):** remove módulos não utilizados (`tkinter`, `unittest`, `pydoc`, `sqlite3`) para manter o binário mais enxuto.
* **Limpeza e saída (`--clean --onefile --noconsole`):** limpa o cache antes de gerar o executável único sem janela de console em `dist\mocio.exe`.
* **Opcional: usar `--onedir` ao invés de `--onefile`:** gera o executável menor com dependências em pasta `dist\mocio\mocio.exe` ao invés de só um arquivo.

## Modelo de referência (`mocio.example.ini`)

```ini
[MONITOR]
time = 600
poll_interval = 2.0
return_tolerance = 3.0
cooldown_seg = 5.0
disable_power_on_idle = true
enable_power_on_return = false
dont_sleep_enabled = false
dont_sleep_exe = DontSleep_x64_p.exe
dont_sleep_ini = C:\path\DontSleep.ini

[TV]
ip = 192.0.2.50
mac = 00:11:22:33:44:55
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

[LOG]
enabled = true
file = mocio.log
max_entries = 500
```

## Licença

Este projeto é distribuído sob a licença **GNU General Public License v3.0 (GPLv3)**. Veja o arquivo `LICENSE` para o texto completo.