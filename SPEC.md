# SPEC — recon-cli (v0.1)

## 1. Objetivo
Ferramenta de linha de comando em Python (3.10+) que recebe um host (IPv4, IPv6 ou domínio) e uma lista/intervalo de portas TCP, informando o status de cada porta testada.

## 2. Uso no Terminal (CLI)
Exemplo de chamada esperada:
```text
python recon.py <alvo> [-p <portas>] [-t <timeout>] [-a | -s <status>]
```

- `<alvo>`: endereço IPv4, IPv6 ou domínio (ex.: `127.0.0.1`, `::1` ou `scanme.nmap.org`).
- `-p / --ports`: portas TCP no intervalo `1–65535`. Aceita:
  - porta única (ex.: `80`);
  - lista separada por vírgula (ex.: `22,80,443`);
  - intervalo inclusivo (ex.: `1-1000`);
  - combinações (ex.: `22,80,8000-8010`).
  - Duplicatas são removidas e as portas são escaneadas em ordem crescente.
  - Quando omitido, usa a lista padrão de 14 portas comuns: `21, 22, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080, 8443`.
- `-t / --timeout`: tempo máximo de espera por porta em segundos; número decimal positivo (`> 0`, padrão: `1.0`).
- `-a / --all`: exibe o status de todas as portas testadas (`[OPEN]`, `[CLOSED]` ou `[FILTERED]`). Quando omitida (e sem `-s`), exibe apenas portas `[OPEN]`.
- `-s / --status`: filtra os estados exibidos usando uma lista separada por vírgula entre `open`, `closed` e `filtered` (case-insensitive, ex.: `-s open,filtered`). Mutuamente exclusivo com `-a / --all`.

## 3. Como funciona (Comportamento)
- Usa apenas a biblioteca padrão do Python (`socket`, `argparse`, `errno`, `sys`).
- Resolve o `<alvo>` uma única vez antes de iniciar a varredura usando `socket.getaddrinfo(alvo, None, type=socket.SOCK_STREAM)`, suportando IPv4 (`AF_INET`) e IPv6 (`AF_INET6`).
- Utiliza o primeiro endereço resolvido (`family` e `sockaddr`, preservando `flowinfo` e `scopeid` em IPv6) para testar cada porta sequencialmente via TCP Connect (`socket.connect_ex`) com o timeout configurado.
- Mapeamento dos estados de cada porta:
  - Conexão estabelecida (`0`) -> `[OPEN]`
  - Conexão recusada (`ECONNREFUSED`) -> `[CLOSED]`
  - Tempo esgotado (`TimeoutError` / `EAGAIN` / `ETIMEDOUT`) ou rede/host inacessível (`EHOSTUNREACH` / `ENETUNREACH`) -> `[FILTERED]`
- Exibição dos resultados:
  - Padrão (sem `-a` e sem `-s`): exibe somente portas `[OPEN]`.
  - Com `-a / --all`: exibe todas as portas testadas (`[OPEN]`, `[CLOSED]` e `[FILTERED]`).
  - Com `-s / --status`: exibe somente as portas cujo estado corresponda aos filtros informados.

## 4. Exemplos de Saída

### Modo padrão (alvo IP)
```text
Escaneando 127.0.0.1...
[OPEN] 22/tcp
[OPEN] 80/tcp
Concluído: 2 portas abertas encontradas.
```

### Modo `-a / --all` (alvo domínio)
```text
Escaneando scanme.nmap.org (45.33.32.156)...
[CLOSED] 21/tcp
[OPEN] 22/tcp
[FILTERED] 25/tcp
[OPEN] 80/tcp
Concluído: 2 portas abertas encontradas (4 testadas).
```

### Modo `-s / --status open,filtered` (alvo domínio)
```text
Escaneando scanme.nmap.org (45.33.32.156)...
[OPEN] 22/tcp
[FILTERED] 25/tcp
[OPEN] 80/tcp
Concluído: 2 portas abertas encontradas (4 testadas).
```

> Nota: ajustar concordância para `0 portas abertas encontradas` e `1 porta aberta encontrada`.

## 5. Erros e Códigos de Saída
Mensagens de erro devem ser escritas em `stderr`, enquanto os resultados da varredura vão para `stdout`.

### Erros tratados
- **Falha de DNS / domínio inexistente**: exibe mensagem amigável em `stderr` e encerra sem traceback.
- **Porta ou especificação `-p` inválida**: porta fora de `1–65535`, texto não numérico, sintaxe malformada (ex.: `80,,443`, `80-`) ou intervalo invertido (ex.: `100-50`).
- **Timeout `-t` inválido**: valor menor ou igual a zero (`<= 0`) ou não numérico.
- **Filtro `-s / --status` inválido ou conflito com `-a`**: valor fora de `open`, `closed`, `filtered`, lista vazia (ex.: `-s ""` ou `-s open,`), ou uso simultâneo de `-a` e `-s`.
- **Interrupção via `Ctrl+C` (`KeyboardInterrupt`)**: encerra de forma limpa sem traceback, informando que o scan foi interrompido e quantas portas abertas foram encontradas até o momento.

### Códigos de saída (*exit codes*)
- `0`: varredura concluída com sucesso (mesmo quando `0` portas abertas forem encontradas).
- `1`: erro em tempo de execução (ex.: falha de resolução DNS).
- `2`: erro de uso ou argumentos inválidos (`argparse` / validação de `-p`, `-t`, `-s` ou conflito `-a` + `-s`).
- `130`: execução interrompida pelo usuário via `Ctrl+C`.

## 6. Fora de escopo na v0.1 (Futuras versões)
- Threads / concorrência
- Banner grabbing e recon HTTP
- Saída em JSON / salvar em arquivo
- UDP scan

## 7. Critérios de Aceite (v0.1)
- [ ] Escanear `127.0.0.1` sem `-p` testa exatamente as 14 portas padrão (`21, 22, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080, 8443`) e lista apenas portas `[OPEN]`.
- [ ] Escanear alvo IPv6 (ex.: `::1`) executa via `AF_INET6` sem erros.
- [ ] Executar com `-a / --all` exibe corretamente `[OPEN]`, `[CLOSED]` e `[FILTERED]` conforme o retorno do TCP Connect.
- [ ] Executar com `-s / --status` (ex.: `-s open,filtered` ou `-s CLOSED`) exibe somente os estados selecionados.
- [ ] Executar com `-p` combinado (ex.: `-p 80,22,80,8000-8002`) remove duplicatas e testa em ordem crescente (`22, 80, 8000, 8001, 8002`).
- [ ] Passar domínio válido exibe `<domínio> (<IP>)` no cabeçalho e resolve o DNS apenas uma vez.
- [ ] Passar domínio inexistente retorna código `1` com mensagem clara em `stderr`.
- [ ] Passar `-p` inválido (`0`, `70000`, `abc`, `100-50`), `-t` inválido (`0`, `-1`, `abc`), `-s` inválido (`foo`, `open,`) ou combinar `-a` com `-s` retorna código `2` em `stderr`.
- [ ] Pressionar `Ctrl+C` durante a varredura encerra de forma limpa com código `130`.
