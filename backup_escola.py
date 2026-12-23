#!/usr/bin/env python3
"""Backup CRIPTOGRAFADO de conteúdo da SB Idiomas, para auditoria e recuperação parcial.

NÃO é um backup integral da plataforma. Exporta só os registros das tabelas
do esquema public. Ficam de fora:
  - Auth: usuários, senhas, fatores de 2FA e sessões (esquema auth);
  - Storage: fotos, anexos e áudios;
  - o esquema private e qualquer outro esquema fora de public;
  - a estrutura do banco: tabelas, tipos, funções, gatilhos, sequências e índices;
  - políticas de acesso (RLS), permissões (GRANT) e papéis;
  - configurações do projeto: captcha, e-mail/SMTP, chaves, URLs, Edge Functions,
    Workers e segredos.

Criptografia
  - Os dados passam direto da memória para o `age`, cifrados para DOIS
    destinatários públicos (a chave da escola e a de recuperação). Só o texto
    cifrado toca o disco: o temporário, o arquivo final e os incompletos.
  - Formato suportado: SOMENTE destinatários X25519 clássicos (age1 + 58
    caracteres). Destinatários pós-quânticos (age1pq1…), de plugins
    (age1<plugin>1…) e chaves SSH são recusados antes de qualquer consulta,
    sem conversão e sem alternativa. Atenção: o age-keygen 1.2.x gera X25519
    por padrão, mas o age-keygen 1.4.x gera chaves pós-quânticas por padrão;
    nele, gere chaves clássicas com `age-keygen -pq=false`. O suporte
    pós-quântico pode ser avaliado numa intervenção futura e independente.
  - Não existe caminho que grave os dados em texto aberto. Se a criptografia
    falhar, nada é gravado.
  - As chaves privadas ficam só com a escola. Este script nunca lê, recebe nem
    guarda chave privada; uma linha de chave privada na configuração faz o
    script parar antes de qualquer consulta.

Condições obrigatórias (verificadas ANTES de chamar o conector; se uma falhar,
o script para com código 2 sem consultar o banco):
  - `age` executável, versão 1.1 ou mais nova;
  - exatamente dois destinatários distintos, validados pelo próprio `age`
    (codificação e checksum);
  - swap comprovadamente protegida: sem swap, swap só em zram SEM
    armazenamento de apoio em disco, ou swap em dm-crypt comprovado pela
    tabela do device-mapper (o que normalmente exige root). Partição ou arquivo
    de swap comum, ou qualquer caso que não dê para comprovar, impede a
    execução. Não existe opção para contornar;
      * swap gerenciada pelo anfitrião de uma máquina virtual (disco virtual
        ou arquivo de apoio fora do alcance do sistema convidado) é tratada
        como NÃO VERIFICÁVEL e recusada. Só uma garantia formal da
        infraestrutura, seguida de uma mudança revisada neste script, poderia
        mudar isso;
      * criptografia do diretório pessoal ou de outros volumes (por exemplo,
        LUKS2 no /home) NÃO comprova a criptografia da swap e não é considerada;
  - memória suficiente, medida a cada execução: o menor valor entre
    MemAvailable e o que sobra no cgroup (memory.max − memory.current, em toda
    a hierarquia) precisa ser de pelo menos SB_BACKUP_MIN_MEMORIA_MB (padrão e
    mínimo: 160 MB). Pressão de memória alta (PSI "full avg10" ≥ 5%) também
    impede a execução;
  - pasta de destino própria (dono = usuário atual), sem link simbólico, fora
    de repositório Git, com espaço livre mínimo;
  - nenhuma outra execução em andamento.

Proteções do processo
  - Core dumps impedidos: RLIMIT_CORE = 0 (herdado pelos subprocessos) e
    PR_SET_DUMPABLE = 0 no processo principal.
  - Subprocessos (conector e age) recebem SIGKILL se o processo principal
    morrer (PR_SET_DEATHSIG) e são encerrados em qualquer erro ou sinal.
  - Memória limitada: cada resposta do conector é lida com teto de bytes
    (SB_BACKUP_MAX_RESPOSTA_MB). Se passar, o script usa páginas menores.
    Cada tabela é cifrada e descartada antes da próxima.
  - O processamento por partes NÃO resolve a exposição na swap: só reduz a
    quantidade de texto aberto na memória de cada vez. Por isso a proteção da
    swap é obrigatória.

Consistência (limitações)
  - Até LIMITE_INSTANTANEO registros, e se a resposta couber no teto de
    memória, todas as tabelas vêm numa única consulta (um só instantâneo,
    consistente entre tabelas).
  - Caso contrário, uma consulta por tabela: cada tabela é consistente em si,
    mas tabelas diferentes podem refletir instantes diferentes (um registro
    filho pode apontar para um pai inserido depois).
  - Tabelas grandes vêm em páginas pela chave primária, cada página num
    instante diferente. A contagem antes e depois detecta inserções e
    exclusões durante a exportação, mas NÃO detecta atualizações de registros
    já lidos. Uma tabela paginada que muda faz o backup sair INCOMPLETO.

Integridade (três hashes distintos, sem dependência circular)
  - sha256_conteudo: só os bytes do objeto "tabelas" dentro do texto
    (posições informadas no próprio rodapé). Vai no rodapé e no comprovante.
  - sha256_claro: o arquivo descriptografado completo (inclui o rodapé).
    Vai só no comprovante.
  - sha256_cifrado: o arquivo .age como está no disco. Vai só no comprovante
    e é recalculado na rotação.

Arquivos
  - backup-AAAA-MM-DDTHH-MM-SSZ-<id>[-INCOMPLETO].json.age   (600)
  - <arquivo>.verificado.json: comprovante (600), só para backups completos;
    não contém dados, só hashes, contagens e as impressões das chaves.
    O comprovante atesta que o arquivo cifrado está íntegro e foi gerado de
    uma exportação completa. NÃO garante que a restauração funcione: isso só
    o teste de restauração comprova.
  - Se o processo falhar entre a criação do .age e a do comprovante, o .age
    fica SEM comprovante: nunca é considerado válido nem entra na rotação.
  - Gravação temporária (.tmp, já cifrada) + link atômico: nunca sobrescreve.
  - Rotação DESLIGADA por padrão: nada é apagado. Com SB_BACKUP_ROTACAO=N,
    mantém os N backups .age comprovados (hash do cifrado conferido) e os N
    incompletos mais recentes. Arquivos sem comprovante, backups antigos em
    .json e qualquer outro arquivo nunca são apagados.

Variáveis de ambiente
  SB_BACKUP_DIR             pasta de destino (obrigatória; fora do repositório).
  SB_AGE_BIN                caminho do age (padrão: `age` no PATH).
  SB_AGE_RECIPIENTS_FILE    arquivo com as duas chaves públicas age1…, uma por
                            linha (obrigatório).
  SB_SUPABASE_API           caminho do conector (padrão: o do ambiente do Muse).
  SB_BACKUP_ROTACAO         número de backups a manter (padrão: rotação desligada).
  SB_BACKUP_MAX_RESPOSTA_MB teto de cada resposta do conector (padrão 8).
  SB_BACKUP_MIN_LIVRE_MB    espaço livre mínimo na pasta (padrão 200).
  SB_BACKUP_MIN_MEMORIA_MB  memória mínima disponível (padrão e mínimo 160; só
                            pode ser aumentada).

Códigos de saída: 0 completo; 1 incompleto ou falha durante a exportação;
2 condição obrigatória não atendida (nada consultado); 3 outra execução em andamento.
"""
import ctypes
import datetime
import hashlib
import json
import os
import pathlib
import re
import resource
import select
import shutil
import signal
import stat
import subprocess
import sys
import time
import uuid

try:
    import fcntl
except ImportError:
    fcntl = None

REF = "mfwekcqnntgdhrmlrvna"
TABLES_RESERVA = ["profiles", "classes", "class_members", "lessons", "assignments", "submissions",
                  "class_diary", "oral_tests", "wall_posts", "attachments", "lesson_attendance",
                  "notifications", "audit_log"]
EXCLUIR = set()
LIMITE_INSTANTANEO = 50000
LIMITE_TABELA = 5000
PAGINA = 2000
PAGINA_MIN = 50
TENTATIVAS_TABELA = 2
TEMPO_CONSULTA = 120
TEMPO_AGE = 600
AGE_VERSAO_MIN = (1, 1, 0)
MAX_RESPOSTA_MB_PADRAO = 8
MIN_LIVRE_MB_PADRAO = 200
FORMATO = 3
TIPO = "backup de conteúdo para auditoria e recuperação parcial (não é backup integral da plataforma)"
NAO_INCLUI = [
    "Auth: usuários, senhas, fatores de 2FA e sessões (esquema auth)",
    "Storage: fotos, anexos e áudios",
    "esquema private e outros esquemas fora de public",
    "estrutura do banco: tabelas, tipos, funções, gatilhos, sequências e índices",
    "políticas de acesso (RLS), permissões (GRANT) e papéis",
    "configurações do projeto: captcha, e-mail/SMTP, chaves, URLs, Edge Functions, Workers e segredos",
]
# Caminhos do sistema consultados na verificação da swap.
PROC_SWAPS = "/proc/swaps"
SYS_BLOCK = "/sys/block"
DMSETUP = "/usr/sbin/dmsetup"
# Caminhos consultados na verificação da memória.
PROC_MEMINFO = "/proc/meminfo"
PROC_PRESSAO = "/proc/pressure/memory"
PROC_SELF_CGROUP = "/proc/self/cgroup"
CGROUP_RAIZ = "/sys/fs/cgroup"
# Pico medido nos testes (script + conector + age, dados fictícios de ~7 MB):
# ~68–71 MB com o teto padrão de 8 MB por resposta. O mínimo exigido é mais
# que o dobro, para cobrir variação, o processamento JSON e outros processos.
MIN_MEMORIA_MB = 160
PRESSAO_MAX_FULL_AVG10 = 5.0

SUFIXO_ARQUIVO = ".json.age"
SUFIXO_COMPROVANTE = ".verificado.json"
RE_ARQUIVO = re.compile(r"^backup-\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}Z-[0-9a-f]{12}(-INCOMPLETO)?\.json\.age$")
RE_TMP = re.compile(r"^backup-.+\.[0-9a-f]{32}\.tmp$")
RE_DESTINATARIO = re.compile(r"^age1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{58}$")
RE_TIPO_SQL = re.compile(r"^[a-z0-9 _(),.\[\]\"]+$")
CABECALHO_AGE = b"age-encryption.org/v1\n"


class FalhaConsulta(Exception):
    """Erro já sanitizado: a mensagem nunca traz conteúdo do banco nem credenciais."""


class RespostaGrande(FalhaConsulta):
    """A resposta passou do teto de memória."""


class FalhaCondicao(Exception):
    """Condição obrigatória não atendida (código 2). Mensagem sanitizada."""


class FalhaCripto(Exception):
    """Falha na criptografia ou na verificação do arquivo cifrado. Mensagem sanitizada."""


class Interrompido(Exception):
    pass


# ---------- Processo e subprocessos ----------

FILHOS = set()


def _libc():
    try:
        return ctypes.CDLL(None, use_errno=True)
    except OSError:
        return None


def endurecer_processo():
    """Impede core dumps do processo e dos filhos (RLIMIT_CORE é herdado)."""
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    libc = _libc()
    try:
        ok = libc is not None and libc.prctl(4, 0, 0, 0, 0) == 0  # PR_SET_DUMPABLE = 4
    except AttributeError:
        ok = False
    if not ok:
        raise FalhaCondicao("não consegui impedir core dumps (prctl)")


def _preparar_filho():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    libc = _libc()
    if libc is not None and hasattr(libc, "prctl"):
        libc.prctl(1, signal.SIGKILL, 0, 0, 0)  # PR_SET_PDEATHSIG: morre junto com o pai


def iniciar(cmd, **kw):
    p = subprocess.Popen(cmd, preexec_fn=_preparar_filho, close_fds=True, **kw)
    FILHOS.add(p)
    return p


def encerrar(p):
    try:
        if p.poll() is None:
            p.kill()
        p.wait(timeout=10)
    except Exception:
        pass
    FILHOS.discard(p)


def encerrar_filhos():
    for p in list(FILHOS):
        encerrar(p)


def _sinal(signum, _frame):
    raise Interrompido(signum)


# ---------- Configuração (antes de qualquer consulta) ----------

def versao_tupla(texto):
    m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", texto or "")
    return tuple(int(x) for x in m.groups()) if m else None


def localizar_age():
    caminho = os.environ.get("SB_AGE_BIN") or shutil.which("age")
    if not caminho:
        raise FalhaCondicao("age não encontrado (defina SB_AGE_BIN)")
    p = pathlib.Path(caminho)
    try:
        st = p.stat()
    except OSError:
        raise FalhaCondicao("age não encontrado no caminho configurado") from None
    if not stat.S_ISREG(st.st_mode) or not os.access(p, os.X_OK):
        raise FalhaCondicao("o caminho do age não é um executável")
    if st.st_mode & 0o022:
        raise FalhaCondicao("o executável do age pode ser alterado por outros usuários")
    try:
        r = subprocess.run([str(p), "--version"], capture_output=True, text=True, timeout=20,
                           preexec_fn=_preparar_filho)
    except (OSError, subprocess.TimeoutExpired):
        raise FalhaCondicao("não consegui executar o age") from None
    versao = versao_tupla(r.stdout + r.stderr)
    if r.returncode != 0 or versao is None:
        raise FalhaCondicao("não consegui ler a versão do age")
    if versao < AGE_VERSAO_MIN:
        raise FalhaCondicao("versão do age antiga demais (mínimo 1.1.0)")
    return str(p), "%d.%d.%d" % versao


def arquivo_privado_seguro(caminho, nome):
    """Arquivo comum, sem link simbólico, do usuário atual (ou root), sem escrita por outros."""
    p = pathlib.Path(caminho)
    try:
        st = os.lstat(p)
    except OSError:
        raise FalhaCondicao(f"{nome} não encontrado") from None
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise FalhaCondicao(f"{nome} precisa ser um arquivo comum (sem link simbólico)")
    if st.st_uid not in (os.getuid(), 0):
        raise FalhaCondicao(f"{nome} pertence a outro usuário")
    if st.st_mode & 0o022:
        raise FalhaCondicao(f"{nome} pode ser alterado por outros usuários")
    return p


def impressao(destinatario):
    return hashlib.sha256(destinatario.encode("ascii")).hexdigest()[:12]


def ler_destinatarios(age_bin):
    caminho = os.environ.get("SB_AGE_RECIPIENTS_FILE")
    if not caminho:
        raise FalhaCondicao("defina SB_AGE_RECIPIENTS_FILE com as duas chaves públicas")
    p = arquivo_privado_seguro(caminho, "arquivo de destinatários")
    try:
        bruto = p.read_bytes()
    except OSError:
        raise FalhaCondicao("não consegui ler o arquivo de destinatários") from None
    if len(bruto) > 16384:
        raise FalhaCondicao("arquivo de destinatários grande demais")
    try:
        texto = bruto.decode("utf-8")  # comentários podem ter acento; as chaves são conferidas em ASCII estrito abaixo
    except UnicodeDecodeError:
        raise FalhaCondicao("arquivo de destinatários com caracteres inválidos") from None
    if "secret-key" in texto.lower():
        # Nunca mostra o conteúdo: só avisa.
        raise FalhaCondicao("o arquivo de destinatários contém uma CHAVE PRIVADA; remova-a e guarde-a com a escola")
    linhas = [ln.strip() for ln in texto.splitlines()]
    linhas = [ln for ln in linhas if ln and not ln.startswith("#")]
    if len(linhas) != 2:
        raise FalhaCondicao(f"são exigidos exatamente 2 destinatários (encontrados {len(linhas)})")
    if linhas[0] == linhas[1]:
        raise FalhaCondicao("os 2 destinatários são iguais; use duas chaves distintas")
    for i, ln in enumerate(linhas, 1):
        if RE_DESTINATARIO.match(ln):
            continue
        # Nunca mostra a chave recebida; só explica o formato aceito.
        if ln.lower().startswith("age1pq1"):
            raise FalhaCondicao(f"destinatário {i} é PÓS-QUÂNTICO (age1pq1…): esta versão do backup aceita "
                                "SOMENTE destinatários X25519 clássicos; gere chaves com `age-keygen -pq=false` "
                                "(age 1.4+) ou `age-keygen` (age 1.2)")
        if re.fullmatch(r"age1[a-z0-9]+1[a-z0-9]+", ln.lower()) or ln.startswith(("ssh-", "sk-ssh-", "ecdsa-")):
            raise FalhaCondicao(f"destinatário {i} em formato NÃO SUPORTADO (plugin ou SSH): esta versão do backup "
                                "aceita SOMENTE destinatários X25519 clássicos (age1…)")
        raise FalhaCondicao(f"destinatário {i} com formato inválido: esta versão do backup aceita "
                            "SOMENTE destinatários X25519 clássicos (age1…)")
    # Validação pelo próprio age: codificação bech32 e checksum de cada chave.
    for i, ln in enumerate(linhas, 1):
        try:
            r = subprocess.run([age_bin, "-e", "-r", ln], input=b"", stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=30, preexec_fn=_preparar_filho)
        except (OSError, subprocess.TimeoutExpired):
            raise FalhaCondicao("não consegui validar os destinatários com o age") from None
        if r.returncode != 0:
            raise FalhaCondicao(f"o age recusou o destinatário {i} (codificação ou checksum inválidos)")
    return linhas


def verificar_swap():
    """Comprova que nenhum dado da memória pode parar em disco sem criptografia."""
    try:
        with open(PROC_SWAPS, encoding="ascii") as f:
            linhas = f.read().splitlines()
    except (OSError, UnicodeDecodeError):
        raise FalhaCondicao("não consegui ler a configuração da swap; proteção não comprovada") from None
    if not linhas or not linhas[0].startswith("Filename"):
        raise FalhaCondicao("formato inesperado da configuração da swap; proteção não comprovada")
    dispositivos = []
    for ln in linhas[1:]:
        if not ln.strip():
            continue
        partes = ln.split()
        if len(partes) < 2:
            raise FalhaCondicao("linha de swap inesperada; proteção não comprovada")
        nome, tipo = partes[0].replace("\\040", " "), partes[1]
        if tipo != "partition":
            if not os.path.exists(nome):
                raise FalhaCondicao("há swap em arquivo de apoio inacessível a este sistema (gerenciada "
                                    "externamente); a proteção não pode ser verificada")
            raise FalhaCondicao("há swap em ARQUIVO; desligue-a ou proteja-a antes do backup")
        base = os.path.basename(os.path.realpath(nome)) if nome.startswith("/dev/") else ""
        if not base or "/" in base:
            raise FalhaCondicao("dispositivo de swap não identificado; proteção não comprovada")
        if re.fullmatch(r"zram\d+", base):
            apoio = pathlib.Path(SYS_BLOCK, base, "backing_dev")
            try:
                valor = apoio.read_text(encoding="ascii").strip()
            except (OSError, UnicodeDecodeError):
                raise FalhaCondicao("não consegui confirmar que a zram não tem disco de apoio") from None
            if valor != "none":
                raise FalhaCondicao("a zram tem disco de apoio (writeback); proteção não comprovada")
            dispositivos.append("zram")
        elif re.fullmatch(r"dm-\d+", base):
            verificar_dm_crypt(base)
            dispositivos.append("dm-crypt")
        elif re.fullmatch(r"(vd|xvd|hd)[a-z]+\d*", base):
            raise FalhaCondicao("há swap em disco virtual (provavelmente gerenciada pelo anfitrião); "
                                "a criptografia não pode ser verificada por este sistema")
        else:
            raise FalhaCondicao("há swap em partição de disco sem criptografia comprovada; "
                                "desligue-a ou criptografe-a antes do backup")
    return ["swap: " + (", ".join(dispositivos) or "nenhuma")]


def verificar_dm_crypt(base):
    """O uuid CRYPT- sozinho não basta: exige a tabela do device-mapper só com alvos crypt."""
    pasta = pathlib.Path(SYS_BLOCK, base, "dm")
    try:
        dm_uuid = (pasta / "uuid").read_text(encoding="ascii").strip()
        dm_nome = (pasta / "name").read_text(encoding="ascii").strip()
    except (OSError, UnicodeDecodeError):
        raise FalhaCondicao("swap em device-mapper sem identificação legível; proteção não comprovada") from None
    if not dm_uuid.startswith("CRYPT-") or not re.fullmatch(r"[A-Za-z0-9_.+-]+", dm_nome):
        raise FalhaCondicao("swap em device-mapper que não é dm-crypt; proteção não comprovada")
    try:
        r = subprocess.run([DMSETUP, "table", "--", dm_nome], capture_output=True, text=True, timeout=20,
                           preexec_fn=_preparar_filho)
    except (OSError, subprocess.TimeoutExpired):
        raise FalhaCondicao("não consegui consultar a tabela do dm-crypt (exige root); proteção não comprovada") from None
    if r.returncode != 0 or not r.stdout.strip():
        raise FalhaCondicao("não consegui consultar a tabela do dm-crypt (exige root); proteção não comprovada")
    for ln in r.stdout.splitlines():
        campos = ln.split()
        if len(campos) < 5 or campos[2] != "crypt" or "null" in campos[3].lower():
            raise FalhaCondicao("a swap em device-mapper não está inteiramente cifrada; proteção não comprovada")


def _ler(caminho):
    with open(caminho, encoding="ascii") as f:
        return f.read()


def memoria_cgroup_livre():
    """Menor folga (memory.max − memory.current) na hierarquia do cgroup v2; None se não se aplica."""
    try:
        linhas = _ler(PROC_SELF_CGROUP).splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    caminho = next((ln[3:] for ln in linhas if ln.startswith("0::")), None)
    if caminho is None:
        return None
    folgas = []
    atual = pathlib.PurePosixPath(caminho)
    while True:
        pasta = pathlib.Path(CGROUP_RAIZ) / str(atual).lstrip("/")
        try:
            maximo = _ler(pasta / "memory.max").strip()
            usado = int(_ler(pasta / "memory.current").strip())
            if maximo != "max":
                folgas.append(max(0, int(maximo) - usado))
        except (OSError, ValueError, UnicodeDecodeError):
            pass
        if str(atual) in ("/", ""):
            break
        atual = atual.parent
    return min(folgas) if folgas else None


def verificar_memoria():
    """Recusa a execução se a memória disponível AGORA não for suficiente."""
    exigido = inteiro_env("SB_BACKUP_MIN_MEMORIA_MB", MIN_MEMORIA_MB, MIN_MEMORIA_MB)
    try:
        disponivel = None
        for ln in _ler(PROC_MEMINFO).splitlines():
            if ln.startswith("MemAvailable:"):
                disponivel = int(ln.split()[1]) * 1024
        if disponivel is None:
            raise ValueError
    except (OSError, ValueError, UnicodeDecodeError, IndexError):
        raise FalhaCondicao("não consegui medir a memória disponível") from None
    cg = memoria_cgroup_livre()
    efetiva = disponivel if cg is None else min(disponivel, cg)
    efetiva_mb = efetiva // (1024 * 1024)
    if efetiva_mb < exigido:
        origem = "limite do cgroup" if cg is not None and cg < disponivel else "memória do sistema"
        raise FalhaCondicao(f"memória disponível insuficiente agora ({efetiva_mb} MB; mínimo {exigido} MB; "
                            f"medida pelo {origem})")
    try:
        for ln in _ler(PROC_PRESSAO).splitlines():
            if ln.startswith("full "):
                avg10 = float(dict(c.split("=") for c in ln.split()[1:])["avg10"])
                if avg10 >= PRESSAO_MAX_FULL_AVG10:
                    raise FalhaCondicao(f"pressão de memória alta agora (PSI full avg10 = {avg10:.1f}%)")
    except FalhaCondicao:
        raise
    except (OSError, ValueError, KeyError, UnicodeDecodeError):
        pass  # PSI indisponível: a verificação de MemAvailable e do cgroup continua valendo
    return efetiva_mb


def dentro_de_repositorio(pasta):
    for p in [pasta, *pasta.parents]:
        if (p / ".git").exists():
            return True
    return False


def preparar_pasta():
    """Verifica caminho, dono, permissões e links ANTES de criar qualquer arquivo."""
    bruto = os.environ.get("SB_BACKUP_DIR")
    if not bruto:
        raise FalhaCondicao("defina SB_BACKUP_DIR com uma pasta protegida fora do repositório")
    pasta = pathlib.Path(os.path.abspath(bruto))
    if os.path.realpath(pasta) != str(pasta):
        raise FalhaCondicao("o caminho da pasta de backup contém link simbólico")
    if dentro_de_repositorio(pasta):
        raise FalhaCondicao("a pasta de backup está dentro de um repositório Git")
    avisos = []
    uid = os.getuid()
    try:
        st = os.lstat(pasta)
        existe = True
    except FileNotFoundError:
        existe = False
    if not existe:
        mae = pasta.parent
        try:
            stm = os.lstat(mae)
        except OSError:
            raise FalhaCondicao("a pasta mãe da pasta de backup não existe") from None
        inseguro = bool(stm.st_mode & 0o022) and not (stm.st_mode & stat.S_ISVTX)
        if not stat.S_ISDIR(stm.st_mode) or stm.st_uid not in (uid, 0) or inseguro:
            raise FalhaCondicao("a pasta mãe da pasta de backup não é segura")
        os.mkdir(pasta, 0o700)
        st = os.lstat(pasta)
        avisos.append("pasta de backup criada com permissão 700")
    if not stat.S_ISDIR(st.st_mode):
        raise FalhaCondicao("SB_BACKUP_DIR não é uma pasta")
    if st.st_uid != uid:
        raise FalhaCondicao("a pasta de backup pertence a outro usuário")
    if st.st_mode & 0o077:
        os.chmod(pasta, 0o700)
        avisos.append("permissões da pasta de backup ajustadas para 700")
    ajustados = 0
    for f in pasta.iterdir():
        try:
            sf = os.lstat(f)
        except OSError:
            continue
        if stat.S_ISLNK(sf.st_mode) or not stat.S_ISREG(sf.st_mode) or sf.st_uid != uid:
            continue
        if (RE_ARQUIVO.match(f.name) or f.name.endswith(SUFIXO_COMPROVANTE) or RE_TMP.match(f.name)
                or f.name == ".backup.lock") and sf.st_mode & 0o077:
            os.chmod(f, 0o600)
            ajustados += 1
    if ajustados:
        avisos.append(f"permissões de {ajustados} arquivo(s) de backup ajustadas para 600")
    try:
        vfs = os.statvfs(pasta)
    except OSError:
        raise FalhaCondicao("não consegui medir o espaço livre") from None
    livre_mb = vfs.f_bavail * vfs.f_frsize // (1024 * 1024)
    minimo = inteiro_env("SB_BACKUP_MIN_LIVRE_MB", MIN_LIVRE_MB_PADRAO, 1)
    if livre_mb < minimo:
        raise FalhaCondicao(f"espaço livre insuficiente na pasta de backup ({livre_mb} MB; mínimo {minimo} MB)")
    return pasta, avisos


def inteiro_env(nome, padrao, minimo):
    bruto = os.environ.get(nome)
    if bruto is None or bruto == "":
        return padrao
    if not bruto.isdigit() or int(bruto) < minimo:
        raise FalhaCondicao(f"{nome} precisa ser um número inteiro ≥ {minimo}")
    return int(bruto)


def travar(pasta):
    caminho = pasta / ".backup.lock"
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
    if fcntl is None:
        try:
            fd = os.open(caminho, flags | os.O_EXCL, 0o600)
        except FileExistsError:
            return None
        return ("excl", fd, caminho)
    fd = os.open(caminho, flags, 0o600)
    if os.fstat(fd).st_uid != os.getuid():
        os.close(fd)
        raise FalhaCondicao("arquivo de trava pertence a outro usuário")
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return ("flock", fd, caminho)


def liberar(trava):
    modo, fd, caminho = trava
    try:
        if modo == "flock":
            fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    finally:
        if modo == "excl":
            try:
                os.unlink(caminho)
            except OSError:
                pass


# ---------- Consultas ----------

def caminho_conector():
    return os.environ.get("SB_SUPABASE_API") or str(
        pathlib.Path.home() / "workspace/custom-connectors/custom.supabase/bin/supabase_api.py")


def sql(consulta, limite):
    """Executa uma consulta pelo conector, lendo no máximo `limite` bytes da resposta."""
    try:
        p = iniciar([sys.executable, caminho_conector(), "POST", f"/v1/projects/{REF}/database/query", "-"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        raise FalhaConsulta("não consegui executar o conector") from None
    try:
        try:
            p.stdin.write(json.dumps({"query": consulta}).encode("utf-8"))
            p.stdin.close()
        except (BrokenPipeError, OSError):
            pass
        buf = bytearray()
        fd = p.stdout.fileno()
        prazo = time.monotonic() + TEMPO_CONSULTA
        while True:
            resta = prazo - time.monotonic()
            if resta <= 0:
                raise FalhaConsulta("tempo esgotado na consulta")
            prontos, _, _ = select.select([fd], [], [], min(resta, 1.0))
            if not prontos:
                continue
            parte = os.read(fd, 1 << 16)
            if not parte:
                break
            buf += parte
            if len(buf) > limite:
                raise RespostaGrande("resposta acima do teto de memória")
        try:
            rc = p.wait(timeout=max(1, prazo - time.monotonic()))
        except subprocess.TimeoutExpired:
            raise FalhaConsulta("tempo esgotado na consulta") from None
        # stdout de erro e stderr do conector nunca são mostrados.
        if rc != 0:
            raise FalhaConsulta(f"o conector terminou com código {rc}")
        try:
            dados = json.loads(buf)
        except ValueError:
            raise FalhaConsulta("resposta do conector não é JSON válido (possivelmente cortada)") from None
        finally:
            del buf
        if not isinstance(dados, dict) or "result" not in dados:
            raise FalhaConsulta("resposta do conector sem o campo result (consulta recusada pelo banco)")
        if not isinstance(dados["result"], list):
            raise FalhaConsulta("campo result em formato inesperado")
        return dados["result"]
    finally:
        encerrar(p)


def ident(nome):
    return '"' + nome.replace('"', '""') + '"'


def tabela_sql(t):
    return '"public".' + ident(t)


def literal(valor):
    return "'" + str(valor).replace("'", "''") + "'"


def marca(**campos):
    return "/*sb:" + ";".join(f"{k}={v}" for k, v in campos.items()) + "*/ "


def hexa(texto):
    return str(texto).encode("utf-8").hex()


def inteiro(valor):
    if isinstance(valor, bool):
        raise FalhaConsulta("contagem em formato inesperado")
    if isinstance(valor, int):
        return valor
    if isinstance(valor, str) and valor.isdigit():
        return int(valor)
    raise FalhaConsulta("contagem em formato inesperado")


def valor_unico(resultado, coluna):
    if len(resultado) != 1 or not isinstance(resultado[0], dict) or coluna not in resultado[0]:
        raise FalhaConsulta("resposta com formato inesperado")
    valor = resultado[0][coluna]
    if isinstance(valor, str):
        try:
            valor = json.loads(valor)
        except ValueError:
            raise FalhaConsulta("valor JSON inválido na resposta (possivelmente cortado)") from None
    return valor


class Exportador:
    def __init__(self, limite):
        self.limite = limite
        self.pagina = PAGINA

    def descobrir_tabelas(self):
        resultado = sql(marca(op="tabelas")
                        + "select c.relname as table_name from pg_catalog.pg_class c "
                          "join pg_catalog.pg_namespace n on n.oid = c.relnamespace "
                          "where n.nspname = 'public' and c.relkind in ('r', 'p') and not c.relispartition "
                          "order by c.relname;", self.limite)
        nomes = []
        for r in resultado:
            if not isinstance(r, dict) or not isinstance(r.get("table_name"), str):
                raise FalhaConsulta("lista de tabelas em formato inesperado")
            if r["table_name"] not in EXCLUIR:
                nomes.append(r["table_name"])
        if not nomes:
            raise FalhaConsulta("o banco não devolveu nenhuma tabela")
        if len(set(nomes)) != len(nomes):
            raise FalhaConsulta("lista de tabelas com nomes repetidos")
        return nomes

    def contar(self, t):
        return inteiro(valor_unico(sql(marca(op="contar", t=hexa(t))
                                       + f"select count(*) as n from {tabela_sql(t)};", self.limite), "n"))

    @staticmethod
    def bloco_sql(t):
        return (f"(select json_build_object('n', count(*), 'rows', coalesce(json_agg(x), '[]'::json)) "
                f"from {tabela_sql(t)} x)")

    @staticmethod
    def validar_bloco(bloco):
        if not isinstance(bloco, dict) or not isinstance(bloco.get("rows"), list):
            raise FalhaConsulta("bloco de dados em formato inesperado")
        n = inteiro(bloco.get("n"))
        recebidos = len(bloco["rows"])
        if recebidos != n:
            raise FalhaConsulta(f"contagem divergente: o banco contou {n} e vieram {recebidos} (resultado truncado?)")
        return bloco["rows"]

    def instantaneo(self, tabelas):
        colunas = ", ".join(f"{self.bloco_sql(t)} as c{i}" for i, t in enumerate(tabelas))
        resultado = sql(marca(op="instantaneo", ts=",".join(hexa(t) for t in tabelas))
                        + f"select {colunas};", self.limite)
        if len(resultado) != 1 or not isinstance(resultado[0], dict):
            raise FalhaConsulta("resposta do instantâneo com formato inesperado")
        return {t: self.validar_bloco(valor_unico(resultado, f"c{i}")) for i, t in enumerate(tabelas)}

    def unica(self, t):
        return self.validar_bloco(valor_unico(sql(marca(op="tabela", t=hexa(t))
                                                  + f"select {self.bloco_sql(t)} as d;", self.limite), "d"))

    def chave_primaria(self, t):
        resultado = sql(marca(op="pk", t=hexa(t))
                        + "select a.attname as col, format_type(a.atttypid, a.atttypmod) as tipo "
                          "from pg_catalog.pg_index i join pg_catalog.pg_attribute a "
                          "on a.attrelid = i.indrelid and a.attnum = any(i.indkey) "
                          f"where i.indrelid = {literal(tabela_sql(t))}::regclass and i.indisprimary;", self.limite)
        if len(resultado) != 1 or not isinstance(resultado[0], dict):
            raise FalhaConsulta("tabela grande sem chave primária simples: não dá para paginar com segurança")
        col, tipo = resultado[0].get("col"), resultado[0].get("tipo")
        if not isinstance(col, str) or not isinstance(tipo, str) or not RE_TIPO_SQL.match(tipo):
            raise FalhaConsulta("chave primária em formato inesperado")
        return col, tipo

    def paginas(self, t):
        """Gera páginas (listas de registros) de uma tabela grande; valida no final."""
        col, tipo = self.chave_primaria(t)
        antes = self.contar(t)
        vistos, ultimo, total = set(), None, 0
        for _ in range(antes // PAGINA_MIN + 1000):
            filtro = "" if ultimo is None else f" where {ident(col)} > {literal(ultimo)}::{tipo}"
            while True:
                consulta = (marca(op="pagina", t=hexa(t), apos="" if ultimo is None else hexa(ultimo), lim=self.pagina)
                            + f"select coalesce(json_agg(x order by {ident(col)}), '[]'::json) as rows from "
                              f"(select * from {tabela_sql(t)}{filtro} order by {ident(col)} limit {self.pagina}) x;")
                try:
                    pagina = valor_unico(sql(consulta, self.limite), "rows")
                    break
                except RespostaGrande:
                    if self.pagina <= PAGINA_MIN:
                        raise FalhaConsulta("página mínima ainda acima do teto de memória") from None
                    self.pagina = max(PAGINA_MIN, self.pagina // 2)
            if not isinstance(pagina, list):
                raise FalhaConsulta("página em formato inesperado")
            if not pagina:
                break
            for r in pagina:
                if not isinstance(r, dict) or col not in r or r[col] is None:
                    raise FalhaConsulta("registro sem a chave primária na página")
                chave = json.dumps(r[col], sort_keys=True)
                if chave in vistos:
                    raise FalhaConsulta("registro repetido entre páginas")
                vistos.add(chave)
            total += len(pagina)
            ultimo = pagina[-1][col]
            yield pagina
        else:
            raise FalhaConsulta("paginação não terminou (limite de páginas)")
        depois = self.contar(t)
        if antes != depois or total != depois:
            raise FalhaConsulta(f"tabela mudou durante a exportação ou contagem divergente "
                                f"(antes {antes}, depois {depois}, exportados {total})")


# ---------- Criptografia ----------

class Cifrador:
    """Recebe o texto em pedaços e entrega ao age; só o cifrado vai para o disco."""

    def __init__(self, age_bin, destinatarios, tmp):
        self.tmp = tmp
        self.fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
        cmd = [age_bin, "-e"]
        for d in destinatarios:
            cmd += ["-r", d]
        try:
            self.p = iniciar(cmd, stdin=subprocess.PIPE, stdout=self.fd, stderr=subprocess.DEVNULL)
        except OSError:
            self.abortar()
            raise FalhaCripto("não consegui iniciar o age") from None
        self.h_claro = hashlib.sha256()
        self.h_conteudo = hashlib.sha256()
        self.bytes = 0
        self.conteudo_ini = None
        self.conteudo_fim = None
        self.no_conteudo = False

    def escrever(self, texto):
        dados = texto.encode("utf-8")
        self.h_claro.update(dados)
        if self.no_conteudo:
            self.h_conteudo.update(dados)
        self.bytes += len(dados)
        try:
            self.p.stdin.write(dados)
        except (BrokenPipeError, OSError, ValueError):
            raise FalhaCripto("o age encerrou durante a escrita") from None

    def inicio_conteudo(self):
        self.no_conteudo = True
        self.conteudo_ini = self.bytes

    def fim_conteudo(self):
        self.no_conteudo = False
        self.conteudo_fim = self.bytes

    def finalizar(self):
        try:
            self.p.stdin.close()
        except (BrokenPipeError, OSError):
            raise FalhaCripto("o age encerrou antes do fim") from None
        try:
            rc = self.p.wait(timeout=TEMPO_AGE)
        except subprocess.TimeoutExpired:
            raise FalhaCripto("o age não terminou a tempo") from None
        FILHOS.discard(self.p)
        if rc != 0:
            raise FalhaCripto(f"o age terminou com código {rc}")
        try:
            os.fsync(self.fd)
        except OSError:
            raise FalhaCripto("não consegui gravar o arquivo cifrado no disco") from None
        os.close(self.fd)
        self.fd = None

    def abortar(self):
        if getattr(self, "p", None) is not None:
            encerrar(self.p)
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None
        try:
            os.unlink(self.tmp)
        except OSError:
            pass


def conferir_cifrado(caminho, n_destinatarios):
    """Cabeçalho do age, número de destinatários, tamanho e SHA-256 do arquivo cifrado."""
    h = hashlib.sha256()
    tamanho = 0
    with open(caminho, "rb", opener=lambda p, fl: os.open(p, fl | getattr(os, "O_NOFOLLOW", 0))) as f:
        cab = f.read(4096)
        if not cab.startswith(CABECALHO_AGE):
            raise FalhaCripto("o arquivo cifrado não tem o cabeçalho do age")
        fim = cab.find(b"\n--- ")
        if fim < 0:
            raise FalhaCripto("cabeçalho do age incompleto")
        estrofes = [ln for ln in cab[:fim].split(b"\n") if ln.startswith(b"-> ")]
        x25519 = [ln for ln in estrofes if ln.startswith(b"-> X25519 ")]
        if len(estrofes) != n_destinatarios or len(x25519) != n_destinatarios:
            raise FalhaCripto("número de destinatários no arquivo cifrado diferente do esperado")
        h.update(cab)
        tamanho += len(cab)
        for parte in iter(lambda: f.read(1 << 20), b""):
            h.update(parte)
            tamanho += len(parte)
    if tamanho <= len(CABECALHO_AGE):
        raise FalhaCripto("arquivo cifrado vazio")
    return h.hexdigest(), tamanho


def fsync_pasta(pasta):
    fd = os.open(pasta, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publicar(tmp, destino):
    """Cria o nome final por link (nunca sobrescreve) e remove o temporário."""
    try:
        os.link(tmp, destino)
    except FileExistsError:
        raise FalhaCripto("já existe um arquivo com o nome final") from None
    except OSError:
        if os.path.lexists(destino):
            raise FalhaCripto("já existe um arquivo com o nome final") from None
        os.replace(tmp, destino)
    fsync_pasta(destino.parent)
    try:
        os.unlink(tmp)
    except FileNotFoundError:
        pass


def gravar_comprovante(destino, dados):
    tmp = destino.with_name(f"{destino.name}.{uuid.uuid4().hex}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(json.dumps(dados, ensure_ascii=False, indent=1).encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        publicar(tmp, destino)
    finally:
        if os.path.lexists(tmp):
            os.unlink(tmp)


# ---------- Rotação (desligada por padrão) ----------

def sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb", opener=lambda p, fl: os.open(p, fl | getattr(os, "O_NOFOLLOW", 0))) as f:
        for parte in iter(lambda: f.read(1 << 20), b""):
            h.update(parte)
    return h.hexdigest()


def comprovado(arquivo):
    comp = arquivo.with_name(arquivo.name + SUFIXO_COMPROVANTE)
    try:
        if os.path.islink(comp) or os.path.islink(arquivo) or not comp.is_file():
            return None
        d = json.loads(comp.read_text(encoding="utf-8"))
        if (not isinstance(d, dict) or d.get("status") != "completo" or d.get("arquivo") != arquivo.name
                or "INCOMPLETO" in arquivo.name or d.get("formato") != FORMATO
                or d.get("bytes_cifrado") != arquivo.stat().st_size
                or sha256_arquivo(arquivo) != d.get("sha256_cifrado")):
            return None
        return d
    except (OSError, ValueError):
        return None


def inventario(pasta):
    validos, incompletos, sem_confirmacao = [], [], []
    for f in sorted(pasta.iterdir()):
        if os.path.islink(f) or not f.is_file() or not RE_ARQUIVO.match(f.name):
            continue
        d = comprovado(f)
        if d is not None:
            validos.append((str(d.get("gerado_em", "")), f))
        elif f.name.endswith("-INCOMPLETO" + SUFIXO_ARQUIVO):
            incompletos.append(f)
        else:
            sem_confirmacao.append(f)
    outros = sum(1 for f in pasta.iterdir() if f.is_file() and f.name.startswith("backup-")
                 and not RE_ARQUIVO.match(f.name) and not f.name.endswith(SUFIXO_COMPROVANTE))
    return validos, incompletos, sem_confirmacao, outros


def rotacionar(pasta, completo_agora, manter):
    validos, incompletos, sem_confirmacao, outros = inventario(pasta)
    apagados = 0
    if manter is not None:
        if completo_agora:
            validos.sort()
            for _, f in validos[:-manter]:
                f.unlink()
                f.with_name(f.name + SUFIXO_COMPROVANTE).unlink()
                apagados += 1
        for f in sorted(incompletos)[:-manter]:
            f.unlink()
    return {"validos": len(validos) - apagados, "apagados": apagados,
            "sem_confirmacao": len(sem_confirmacao), "outros": outros}


def limpar_temporarios(pasta):
    n = 0
    for f in pasta.iterdir():
        if RE_TMP.match(f.name) and not os.path.islink(f) and f.is_file() and f.stat().st_uid == os.getuid():
            f.unlink()
            n += 1
    return n


# ---------- Execução ----------

def jd(obj):
    return json.dumps(obj, ensure_ascii=False, default=str, separators=(",", ":"))


def escrever_tabela(cif, primeira, t, linhas_ou_paginas):
    cif.escrever(("" if primeira else ",") + jd(t) + ":[")
    n = 0
    for pagina in linhas_ou_paginas:
        for r in pagina:
            cif.escrever(("," if n else "") + jd(r))
            n += 1
    cif.escrever("]")
    return n


def exportar_cifrado(cif, exp, cabecalho):
    erros, contagens, parciais = {}, {}, []
    cif.escrever("{" + ",".join(f"{jd(k)}:{jd(v)}" for k, v in cabecalho.items()) + ',"tabelas":{')
    cif.inicio_conteudo()
    try:
        tabelas = exp.descobrir_tabelas()
        descoberta_ok = True
    except FalhaConsulta as e:
        erros["(descoberta das tabelas)"] = str(e)
        tabelas = [t for t in TABLES_RESERVA if t not in EXCLUIR]
        descoberta_ok = False
    consistencia = "por tabela (cada tabela consistente; o conjunto não é um instantâneo único)"
    feito = False
    if descoberta_ok:
        try:
            total = sum(exp.contar(t) for t in tabelas)
        except FalhaConsulta:
            total = None
        if total is not None and total <= LIMITE_INSTANTANEO:
            try:
                dados = exp.instantaneo(tabelas)
            except FalhaConsulta:
                dados = None
            if dados is not None:
                for i, t in enumerate(tabelas):
                    contagens[t] = escrever_tabela(cif, i == 0, t, [dados.pop(t)])
                consistencia = "instantâneo único (todas as tabelas numa só consulta)"
                feito = True
            del dados
    if not feito:
        primeira = True
        for t in tabelas:
            try:
                n = exp.contar(t)
            except FalhaConsulta as e:
                erros[t] = str(e)
                continue
            if n <= LIMITE_TABELA:
                linhas = None
                for _ in range(TENTATIVAS_TABELA):
                    try:
                        linhas = exp.unica(t)
                        erros.pop(t, None)
                        break
                    except RespostaGrande:
                        linhas = None
                        break
                    except FalhaConsulta as e:
                        erros[t] = str(e)
                if linhas is not None:
                    contagens[t] = escrever_tabela(cif, primeira, t, [linhas])
                    primeira = False
                    del linhas
                    continue
                if t in erros:
                    continue
            # Tabela grande (ou resposta acima do teto): páginas cifradas uma a uma.
            # Sem nova tentativa: o que já foi cifrado não volta atrás.
            cif.escrever(("" if primeira else ",") + jd(t) + ":[")
            primeira = False
            n_escritos = 0
            try:
                for pagina in exp.paginas(t):
                    for r in pagina:
                        cif.escrever(("," if n_escritos else "") + jd(r))
                        n_escritos += 1
                    del pagina
                contagens[t] = n_escritos
            except FalhaConsulta as e:
                erros[t] = str(e)
                parciais.append(t)
            cif.escrever("]")
    cif.fim_conteudo()
    completo = descoberta_ok and not erros and set(contagens) == set(tabelas)
    rodape = {
        "status": "completo" if completo else "incompleto",
        "consistencia": consistencia,
        "tabelas_descobertas": tabelas if descoberta_ok else None,
        "contagens": contagens, "erros": erros, "tabelas_parciais": parciais,
        "sha256_conteudo": cif.h_conteudo.hexdigest(),
        "conteudo_bytes": [cif.conteudo_ini, cif.conteudo_fim],
        "nota_hashes": ("sha256_conteudo cobre só os bytes de conteudo_bytes (o objeto 'tabelas'); "
                        "o hash do arquivo descriptografado completo e o do arquivo cifrado ficam no comprovante"),
    }
    cif.escrever('},"rodape":' + jd(rodape) + "}")
    return completo, tabelas, contagens, erros, consistencia


def memoria_mb():
    eu = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    filhos = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(eu / 1024, 1), round(filhos / 1024, 1)


def executar(pasta, age_bin, age_versao, destinatarios, manter, limite, avisos_swap):
    agora = datetime.datetime.now(datetime.timezone.utc)
    bid = uuid.uuid4().hex[:12]
    removidos = limpar_temporarios(pasta)
    if removidos:
        print(f"aviso: {removidos} temporário(s) cifrado(s) de execução interrompida removido(s)", file=sys.stderr)
    base = f"backup-{agora:%Y-%m-%dT%H-%M-%SZ}-{bid}"
    tmp = pasta / f"{base}{SUFIXO_ARQUIVO}.{uuid.uuid4().hex}.tmp"
    cabecalho = {"formato": FORMATO, "tipo": TIPO, "nao_inclui": NAO_INCLUI, "id": bid,
                 "gerado_em": agora.isoformat(), "projeto": REF}
    cif = Cifrador(age_bin, destinatarios, tmp)
    try:
        completo, tabelas, contagens, erros, consistencia = exportar_cifrado(cif, Exportador(limite), cabecalho)
        cif.finalizar()
        sha_cifrado, bytes_cifrado = conferir_cifrado(tmp, len(destinatarios))
        nome = base + ("" if completo else "-INCOMPLETO") + SUFIXO_ARQUIVO
        publicar(tmp, pasta / nome)
    except BaseException:
        cif.abortar()
        raise
    if completo:
        gravar_comprovante(pasta / (nome + SUFIXO_COMPROVANTE), {
            "formato": FORMATO, "arquivo": nome, "status": "completo", "id": bid,
            "gerado_em": agora.isoformat(), "projeto": REF,
            "sha256_cifrado": sha_cifrado, "bytes_cifrado": bytes_cifrado,
            "sha256_claro": cif.h_claro.hexdigest(), "bytes_claro": cif.bytes,
            "sha256_conteudo": cif.h_conteudo.hexdigest(), "conteudo_bytes": [cif.conteudo_ini, cif.conteudo_fim],
            "destinatarios_impressao": [impressao(d) for d in destinatarios], "age_versao": age_versao,
            "consistencia": consistencia, "contagens": contagens,
            "observacao": ("atesta a integridade do arquivo cifrado e que a exportação terminou completa; "
                           "não garante que a restauração funcione (só o teste de restauração comprova)"),
            "limitacoes_consistencia": (None if consistencia.startswith("instantâneo") else
                                        "tabelas exportadas em consultas separadas (instantes diferentes); "
                                        "páginas detectam inserções e exclusões, mas não atualizações de "
                                        "registros já lidos"),
        })
    rot = rotacionar(pasta, completo, manter)
    eu, filhos = memoria_mb()
    print(nome, "|", "completo" if completo else "incompleto", "|", consistencia)
    print("registros por tabela:", contagens)
    if erros:
        print("falhas:", erros, file=sys.stderr)
    print(f"cifrado para 2 destinatários (impressões {', '.join(impressao(d) for d in destinatarios)}); "
          f"age {age_versao}; {'; '.join(avisos_swap)}")
    print(f"rotação: {'desligada' if manter is None else f'mantém {manter}'} | completos comprovados: {rot['validos']}"
          f" | apagados: {rot['apagados']} | sem comprovante (mantidos): {rot['sem_confirmacao']}"
          f" | outros arquivos de backup (mantidos): {rot['outros']}")
    print(f"memória (pico): processo {eu} MB; maior subprocesso {filhos} MB")
    return 0 if completo else 1


def main():
    os.umask(0o077)
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, _sinal)
    trava = None
    try:
        try:
            endurecer_processo()
            age_bin, age_versao = localizar_age()
            destinatarios = ler_destinatarios(age_bin)
            protecao = verificar_swap()
            memoria_ok = verificar_memoria()
            manter = inteiro_env("SB_BACKUP_ROTACAO", None, 1)
            limite = inteiro_env("SB_BACKUP_MAX_RESPOSTA_MB", MAX_RESPOSTA_MB_PADRAO, 1) * 1024 * 1024
            pasta, avisos = preparar_pasta()
            for a in avisos:
                print("aviso:", a, file=sys.stderr)
            trava = travar(pasta)
        except FalhaCondicao as e:
            print(f"erro: {e}. Nada foi consultado nem gravado.", file=sys.stderr)
            return 2
        except OSError as e:
            print(f"erro: falha ao preparar o backup ({type(e).__name__}). Nada foi consultado nem gravado.",
                  file=sys.stderr)
            return 2
        if trava is None:
            print("outra execução do backup está em andamento; nada foi feito", file=sys.stderr)
            return 3
        return executar(pasta, age_bin, age_versao, destinatarios, manter, limite,
                        protecao + [f"memória disponível no início: {memoria_ok} MB"])
    except FalhaCripto as e:
        print(f"erro: {e}. Nenhum arquivo foi gravado e nenhum backup válido foi apagado.", file=sys.stderr)
        return 1
    except Interrompido:
        print("erro: backup interrompido; nenhum arquivo foi gravado e nenhum backup válido foi apagado.",
              file=sys.stderr)
        return 1
    except Exception as e:
        print(f"erro: o backup não terminou ({type(e).__name__}); nenhum backup válido foi apagado.", file=sys.stderr)
        return 1
    finally:
        encerrar_filhos()
        if trava is not None:
            liberar(trava)


if __name__ == "__main__":
    sys.exit(main())
