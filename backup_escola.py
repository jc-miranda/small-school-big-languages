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
  - Os REGISTROS ESCOLARES passam direto da memória para o `age`, cifrados para
    DOIS destinatários públicos (a chave da escola e a de recuperação). Eles
    só tocam o disco cifrados: no temporário, no arquivo final e nos incompletos.
  - Formato suportado: SOMENTE destinatários X25519 clássicos (age1 + 58
    caracteres). Destinatários pós-quânticos (age1pq1…), de plugins
    (age1<plugin>1…) e chaves SSH são recusados antes de qualquer consulta,
    sem conversão e sem alternativa. Atenção: o age-keygen 1.2.x gera X25519
    por padrão, mas o age-keygen 1.4.x gera chaves pós-quânticas por padrão;
    nele, gere chaves clássicas com `age-keygen -pq=false`. O suporte
    pós-quântico pode ser avaliado numa intervenção futura e independente.
  - Não existe caminho que grave os registros em texto aberto. Se a criptografia
    falhar, nada é publicado.

O que fica em TEXTO ABERTO (metadados operacionais, sem registros escolares)
  - O comprovante <arquivo>.verificado.json (600) e o temporário dele: nome do
    arquivo, id, data e hora, projeto, status, versão do age, impressões (12
    caracteres do SHA-256) das duas chaves públicas, os três hashes, tamanhos,
    nomes das tabelas e a quantidade de registros de cada uma, a descrição da
    consistência e as tabelas paginadas.
  - A trava .backup.lock (vazia).
  - Os logs (stdout/stderr): nomes de arquivos de backup, nomes das tabelas,
    contagens, categorias de erro, impressões das chaves, versão do age,
    memória e o diagnóstico da rotação (só nomes de arquivo). Nunca registros,
    chaves, tokens, a resposta do conector ou o stderr dos subprocessos.
  - Contagens e nomes de tabelas são metadados (revelam, por exemplo, quantos
    perfis existem): o comprovante e os logs também devem ficar em local
    protegido.
  - Fora deste script: os registros existem em texto aberto na memória do
    script, do conector e da conexão TLS durante a exportação (por isso a
    swap protegida é obrigatória) e, depois, sempre que a escola
    descriptografar um backup.
  - As chaves privadas ficam só com a escola. Este script nunca lê, recebe nem
    guarda chave privada; uma linha de chave privada na configuração faz o
    script parar antes de qualquer consulta.

Condições obrigatórias (verificadas ANTES de chamar o conector; se uma falhar,
o script para com código 2 sem consultar o banco):
  - `age` executável, versão 1.1 ou mais nova;
  - exatamente dois destinatários distintos, validados pelo próprio `age`
    (codificação e checksum);
  - caminhos confiáveis: a pasta de destino, o arquivo de destinatários, o
    `age`, o conector e o Python, e TODAS as pastas acima deles, precisam
    pertencer ao usuário atual ou ao root e não podem ser graváveis por outros
    usuários (exceções: pasta do root com sticky bit, como /tmp; pasta gravável
    só pelo grupo privado do próprio usuário). A pasta de destino e o arquivo de
    destinatários não aceitam link simbólico em nenhum ponto do caminho. Para o
    `age`, o conector e o Python, links são resolvidos componente por
    componente: cada pasta percorrida (inclusive a que contém o link) é
    validada e cada link precisa ser do usuário ou do root, de modo que links
    do sistema (como /bin -> usr/bin) passam e links em pastas que terceiros
    podem alterar não. O caminho real validado é o executado. O script nunca
    muda permissões de pastas acima da pasta de destino;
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
    MemAvailable e a folga dos cgroups de memória (v1 ou v2, em toda a
    hierarquia visível) precisa ser de pelo menos SB_BACKUP_MIN_MEMORIA_MB
    (padrão e mínimo: 160 MB). Pressão de memória alta (PSI "full avg10" ≥ 5%)
    também impede a execução. Um limite de cgroup que existe mas não pode ser
    medido (arquivo ilegível, controlador ativo sem arquivo, formato
    inesperado) impede a execução; ausência legítima de limite não.
    Limitação: dentro de um namespace de cgroup, só os limites visíveis no
    namespace são medidos; MemAvailable pode não refletir limites do anfitrião;
  - pasta de destino própria (dono = usuário atual), fora de repositório Git,
    com espaço livre mínimo;
  - nenhuma outra execução em andamento.

Proteções do processo
  - Core dumps impedidos: RLIMIT_CORE = 0 (herdado pelos subprocessos) e
    PR_SET_DUMPABLE = 0 no processo principal.
  - Cada subprocesso (conector e age) roda em seu próprio grupo de processos,
    com PR_SET_PDEATHSIG conferido (se a proteção falhar, o subprocesso não
    roda) e checagem de que o pai ainda é este processo. Em qualquer erro,
    sinal ou fim normal, o grupo inteiro recebe SIGKILL. Limitação: se ESTE
    processo for morto com SIGKILL, o conector e o age morrem pelo PDEATHSIG,
    mas eventuais netos criados pelo conector podem sobreviver até terminar.
  - Prazos efetivos: a escrita da consulta no conector, a leitura da resposta,
    a escrita no age (sem progresso por TEMPO_SEM_PROGRESSO) e a finalização
    têm prazo; ao estourar, o subprocesso é encerrado.
  - Memória limitada: cada resposta do conector é lida com teto de bytes
    (SB_BACKUP_MAX_RESPOSTA_MB); acima dele, páginas menores. Cada tabela é
    cifrada e descartada antes da próxima. A conferência de repetições na
    paginação guarda só um resumo de 8 bytes por chave, até
    MAX_CHAVES_PAGINACAO chaves por tabela; acima disso, a tabela sai
    INCOMPLETA (nunca grava chaves em disco).
  - Memória vigiada DURANTE a exportação: se a memória disponível cair abaixo
    de RESERVA_EXECUCAO_MB, ou se o processo e todos os seus descendentes
    passarem de ORCAMENTO_ARVORE_MB, a exportação é interrompida com
    segurança e nada é publicado. O piso inicial (160 MB) é diferente dessa
    reserva durante a execução.
  - O processamento por partes NÃO resolve a exposição na swap: só reduz a
    quantidade de texto aberto na memória de cada vez. Por isso a proteção da
    swap é obrigatória.

Consistência (limitações)
  - Até LIMITE_INSTANTANEO registros, e se a resposta couber no teto de
    memória, todas as tabelas vêm numa única consulta: um só instantâneo,
    consistente entre tabelas.
  - Caso contrário, consultas separadas: cada tabela pequena vem numa consulta
    única (consistente em si), mas tabelas diferentes refletem instantes
    diferentes (um registro filho pode apontar para um pai inserido depois).
  - Tabelas grandes vêm em páginas pela chave primária, cada página num
    instante diferente: a tabela paginada NÃO é consistente em si. Contagens
    iguais antes e depois NÃO comprovam ausência de alterações: inserções e
    exclusões compensatórias e atualizações de registros já lidos passam
    despercebidas. Só divergência de contagem ou chave repetida é detectada
    (e faz o backup sair INCOMPLETO). O rodapé e o comprovante registram as
    tabelas paginadas e essas limitações.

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
  - Todas as operações de arquivo são feitas relativas ao descritor da pasta
    de destino (aberta sem seguir links e conferida antes de publicar).
    Gravação temporária (já cifrada) + link atômico; se o sistema de arquivos
    não aceitar link, renameat2 com RENAME_NOREPLACE; se nenhum dos dois for
    possível, a publicação falha. Nunca sobrescreve um arquivo existente.
  - Rotação DESLIGADA por padrão: nada é apagado. Com SB_BACKUP_ROTACAO=N,
    mantém os N backups .age comprovados (hash do cifrado conferido) e os N
    incompletos mais recentes. Arquivos sem comprovante, backups antigos em
    .json e qualquer outro arquivo nunca são apagados.

Variáveis de ambiente
  SB_BACKUP_DIR             pasta de destino (obrigatória; fora do repositório).
  SB_AGE_BIN                caminho do age (padrão: `age` no PATH).
  SB_AGE_RECIPIENTS_FILE    arquivo com as duas chaves públicas age1…, uma por
                            linha (obrigatório; até 16 KB).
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
import errno
import grp
import hashlib
import json
import os
import pathlib
import pwd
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
TEMPO_CONSULTA = 120          # escrita da consulta + leitura da resposta + fim do conector
TEMPO_AGE = 600               # finalização do age
TEMPO_SEM_PROGRESSO = 60      # escrita no age sem nenhum byte aceito
TEMPO_CURTO = 30              # versão e validação com o age, dmsetup
AGE_VERSAO_MIN = (1, 1, 0)
MAX_RESPOSTA_MB_PADRAO = 8
MIN_LIVRE_MB_PADRAO = 200
MAX_DESTINATARIOS_BYTES = 16384
# Até 250.000 chaves por tabela paginada: ~12 MB para os resumos de 8 bytes.
MAX_CHAVES_PAGINACAO = 250000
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
LIMITACAO_PAGINACAO = ("tabelas paginadas não são consistentes em si: cada página é um instante diferente; contagens "
                       "iguais antes e depois não comprovam ausência de alterações (inserções e exclusões "
                       "compensatórias e atualizações de registros já lidos passam despercebidas)")
LIMITACAO_SEPARADAS = ("tabelas exportadas em consultas separadas refletem instantes diferentes; o conjunto não é "
                       "um instantâneo único")
# Caminhos do sistema consultados na verificação da swap.
PROC_SWAPS = "/proc/swaps"
SYS_BLOCK = "/sys/block"
DMSETUP = "/usr/sbin/dmsetup"
# Caminhos consultados na verificação da memória.
PROC_MEMINFO = "/proc/meminfo"
PROC_PRESSAO = "/proc/pressure/memory"
PROC_SELF_CGROUP = "/proc/self/cgroup"
CGROUP_RAIZ = "/sys/fs/cgroup"
# Pico medido nos testes (script + conector + age + JSON, ~7 MB de dados
# fictícios): 58–72 MB. O piso inicial é mais que o dobro, para cobrir
# variação e outros processos. Durante a exportação, a memória disponível não
# pode cair abaixo da reserva, e a árvore de processos não pode passar do
# orçamento (mais de 3x o pico medido).
MIN_MEMORIA_MB = 160
RESERVA_EXECUCAO_MB = 64
ORCAMENTO_ARVORE_MB = 256
INTERVALO_VIGIA = 0.5
PRESSAO_MAX_FULL_AVG10 = 5.0

SUFIXO_ARQUIVO = ".json.age"
SUFIXO_COMPROVANTE = ".verificado.json"
RE_ARQUIVO = re.compile(r"^backup-\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}Z-[0-9a-f]{12}(-INCOMPLETO)?\.json\.age$")
RE_TMP = re.compile(r"^backup-.+\.[0-9a-f]{32}\.tmp$")
RE_DESTINATARIO = re.compile(r"^age1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{58}$")
RE_TIPO_SQL = re.compile(r"^[a-z0-9 _(),.\[\]\"]+$")
CABECALHO_AGE = b"age-encryption.org/v1\n"
O_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
O_CLOEXEC = getattr(os, "O_CLOEXEC", 0)
O_DIRECTORY = getattr(os, "O_DIRECTORY", 0)


class FalhaConsulta(Exception):
    """Erro já sanitizado: a mensagem nunca traz conteúdo do banco nem credenciais."""


class RespostaGrande(FalhaConsulta):
    """A resposta passou do teto de memória."""


class FalhaCondicao(Exception):
    """Condição obrigatória não atendida (código 2). Mensagem sanitizada."""


class FalhaCripto(Exception):
    """Falha na criptografia, na publicação ou na verificação do arquivo cifrado. Mensagem sanitizada."""


class FalhaMemoria(Exception):
    """Memória insuficiente durante a exportação: interrompe tudo com segurança."""


class Interrompido(Exception):
    pass


class FalhaRotacao(Exception):
    """Inventário inconsistente ou retenção não confirmada: a rotação para sem apagar mais nada."""


# Estado real da execução, para mensagens de falha exatas (R36).
ESTADO = {"etapa": "preparacao", "arquivo": None, "temporario": None, "temporario_removido": None,
          "completo": None, "apagados": 0}


# ---------- Processo e subprocessos ----------

FILHOS = set()
PID_PRINCIPAL = os.getpid()
# Caminhos reais já validados (R40): são os executados, nunca o caminho original.
PYTHON_EXEC = None
CONECTOR_EXEC = None


def _libc():
    try:
        return ctypes.CDLL(None, use_errno=True)
    except OSError:
        return None


def endurecer_processo():
    """Impede core dumps do processo e dos filhos (RLIMIT_CORE é herdado)."""
    global PID_PRINCIPAL
    PID_PRINCIPAL = os.getpid()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    libc = _libc()
    try:
        ok = libc is not None and libc.prctl(4, 0, 0, 0, 0) == 0  # PR_SET_DUMPABLE = 4
    except AttributeError:
        ok = False
    if not ok:
        raise FalhaCondicao("não consegui impedir core dumps (prctl)")


def _preparar_filho():
    """Roda no filho, antes do exec. Qualquer falha impede o filho de rodar."""
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    libc = _libc()
    if libc is None or not hasattr(libc, "prctl") or libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0:
        raise OSError("PR_SET_PDEATHSIG indisponível")  # PR_SET_PDEATHSIG = 1
    if os.getppid() != PID_PRINCIPAL:
        os._exit(125)  # o pai morreu antes da proteção: não roda


def iniciar(cmd, **kw):
    try:
        p = subprocess.Popen(cmd, preexec_fn=_preparar_filho, close_fds=True, start_new_session=True, **kw)
    except subprocess.SubprocessError:
        raise OSError("proteção obrigatória do subprocesso falhou") from None
    FILHOS.add(p)
    return p


def encerrar(p):
    """Mata o grupo inteiro do subprocesso (inclui netos) e espera o fim."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        if p.poll() is None:
            p.kill()
        p.wait(timeout=10)
    except Exception:
        pass
    for f in (p.stdin, p.stdout, p.stderr):
        try:
            if f is not None:
                f.close()
        except Exception:
            pass
    FILHOS.discard(p)


def encerrar_filhos():
    for p in list(FILHOS):
        encerrar(p)


def _sinal(signum, _frame):
    raise Interrompido(signum)


def escrever_com_prazo(fd, dados, prazo_final, sem_progresso, erro, vigia=None):
    """Escreve tudo num pipe não bloqueante; falha se passar do prazo ou ficar sem progresso."""
    os.set_blocking(fd, False)
    vista = memoryview(dados)
    ultimo_progresso = time.monotonic()
    while vista:
        agora = time.monotonic()
        limite = min(prazo_final, ultimo_progresso + sem_progresso)
        if agora >= limite:
            raise erro("o subprocesso parou de consumir dados (prazo esgotado)")
        _, prontos, _ = select.select([], [fd], [], min(limite - agora, INTERVALO_VIGIA))
        if vigia is not None:
            vigia()
        if not prontos:
            continue
        try:
            n = os.write(fd, vista[:1 << 16])
        except BlockingIOError:
            continue
        except (BrokenPipeError, OSError):
            raise erro("o subprocesso encerrou durante a escrita") from None
        if n:
            vista = vista[n:]
            ultimo_progresso = time.monotonic()


def executar_curto(cmd, entrada=b""):
    """Executa um comando curto (age --version, validação, dmsetup) com proteção e prazo."""
    p = iniciar(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        out, err = p.communicate(input=entrada, timeout=TEMPO_CURTO)
        return p.returncode, out, err
    finally:
        encerrar(p)


# ---------- Vigia de memória durante a exportação (R34) ----------

def rss_arvore_mb(raiz_pid):
    """RSS (MB) do processo e de todos os descendentes, pelo /proc."""
    filhos = {}
    for nome in os.listdir("/proc"):
        if not nome.isdigit():
            continue
        try:
            with open(f"/proc/{nome}/stat", encoding="ascii", errors="replace") as f:
                ppid = int(f.read().rsplit(")", 1)[1].split()[1])
            filhos.setdefault(ppid, []).append(int(nome))
        except (OSError, IndexError, ValueError):
            continue
    total, pilha, vistos = 0, [raiz_pid], set()
    while pilha:
        pid = pilha.pop()
        if pid in vistos:
            continue
        vistos.add(pid)
        try:
            with open(f"/proc/{pid}/status", encoding="ascii", errors="replace") as f:
                for ln in f:
                    if ln.startswith("VmRSS:"):
                        total += int(ln.split()[1])
                        break
        except (OSError, ValueError, IndexError):
            pass
        pilha.extend(filhos.get(pid, []))
    return total / 1024


class Vigia:
    def __init__(self):
        self.proximo = 0.0
        self.pico_arvore = 0.0
        self.menor_disponivel = None

    def __call__(self, forcar=False):
        agora = time.monotonic()
        if not forcar and agora < self.proximo:
            return
        self.proximo = agora + INTERVALO_VIGIA
        try:
            disponivel = memoria_efetiva_mb()[0]
        except FalhaCondicao:
            raise FalhaMemoria("não consegui medir a memória durante a exportação") from None
        arvore = rss_arvore_mb(os.getpid())
        self.pico_arvore = max(self.pico_arvore, arvore)
        self.menor_disponivel = disponivel if self.menor_disponivel is None else min(self.menor_disponivel, disponivel)
        if disponivel < RESERVA_EXECUCAO_MB:
            raise FalhaMemoria(f"memória disponível caiu para {disponivel} MB durante a exportação "
                               f"(reserva mínima {RESERVA_EXECUCAO_MB} MB)")
        if arvore > ORCAMENTO_ARVORE_MB:
            raise FalhaMemoria(f"o backup e seus subprocessos passaram de {ORCAMENTO_ARVORE_MB} MB "
                               f"({arvore:.0f} MB)")


VIGIA = Vigia()


# ---------- Caminhos confiáveis (R28) ----------

def _grupo_privado(gid, uid):
    """Grupo que só contém o próprio usuário (grupo privado do Debian/Ubuntu)."""
    try:
        g = grp.getgrgid(gid)
        nome_usuario = pwd.getpwuid(uid).pw_name
    except KeyError:
        return False
    if any(m != nome_usuario for m in g.gr_mem):
        return False
    return all(u.pw_uid == uid for u in pwd.getpwall() if u.pw_gid == gid)


def _pasta_confiavel(st, uid):
    if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode):
        return False
    if st.st_uid not in (uid, 0):
        return False
    if st.st_mode & 0o002:
        return st.st_uid == 0 and bool(st.st_mode & stat.S_ISVTX)  # como /tmp
    if st.st_mode & 0o020:
        return bool(st.st_mode & stat.S_ISVTX and st.st_uid == 0) or _grupo_privado(st.st_gid, uid)
    return True


def verificar_hierarquia(caminho, nome):
    """Todas as pastas de / até `caminho` (inclusive): sem link, dono confiável, sem escrita por outros."""
    uid = os.getuid()
    p = pathlib.Path(caminho)
    for d in list(reversed(p.parents)) + [p]:
        try:
            st = os.lstat(d)
        except OSError:
            raise FalhaCondicao(f"{nome}: pasta inexistente ou inacessível no caminho") from None
        if stat.S_ISLNK(st.st_mode):
            raise FalhaCondicao(f"{nome}: o caminho contém link simbólico")
        if not _pasta_confiavel(st, uid):
            raise FalhaCondicao(f"{nome}: uma pasta do caminho pode ser alterada por outros usuários ou "
                                "pertence a outro usuário (ajuste manualmente; o backup não muda permissões "
                                "de pastas acima da pasta de backup)")


def resolver_confiavel(caminho, nome):
    """Resolve o caminho componente por componente. Cada pasta percorrida (inclusive a que contém um
    link simbólico) precisa ser confiável, e cada link precisa ser do usuário ou do root. Links do
    sistema em pastas do root (como /bin -> usr/bin) passam; links em pastas que terceiros podem
    alterar, não. Devolve o caminho real, que é o caminho usado depois."""
    uid = os.getuid()
    pendente = list(pathlib.PurePosixPath(os.path.abspath(caminho)).parts[1:])
    atual, saltos = "/", 0
    if not _pasta_confiavel(os.lstat("/"), uid):
        raise FalhaCondicao(f"{nome}: a pasta raiz não é confiável")
    while pendente:
        parte = pendente.pop(0)
        if parte in ("", "."):
            continue
        if parte == "..":
            atual = os.path.dirname(atual) or "/"
            continue
        prox = os.path.join(atual, parte)
        try:
            st = os.lstat(prox)
        except OSError:
            raise FalhaCondicao(f"{nome} não encontrado") from None
        if stat.S_ISLNK(st.st_mode):
            saltos += 1
            if saltos > 40:
                raise FalhaCondicao(f"{nome}: links simbólicos demais no caminho")
            if st.st_uid not in (uid, 0):
                raise FalhaCondicao(f"{nome}: o caminho passa por um link simbólico de outro usuário")
            alvo = os.readlink(prox)
            if alvo.startswith("/"):
                atual = "/"
            pendente = [x for x in pathlib.PurePosixPath(alvo).parts if x != "/"] + pendente
            continue
        if pendente and not _pasta_confiavel(st, uid):
            raise FalhaCondicao(f"{nome}: uma pasta do caminho pode ser alterada por outros usuários ou "
                                "pertence a outro usuário (ajuste manualmente; o backup não muda permissões "
                                "de pastas acima da pasta de backup)")
        atual = prox
    return atual


def arquivo_confiavel(caminho, nome, executavel=False):
    """Arquivo comum, do usuário ou do root, sem escrita por outros, num caminho confiável (R40)."""
    real = resolver_confiavel(caminho, nome)
    try:
        st = os.lstat(real)
    except OSError:
        raise FalhaCondicao(f"{nome} não encontrado") from None
    if not stat.S_ISREG(st.st_mode):
        raise FalhaCondicao(f"{nome} precisa ser um arquivo comum")
    if st.st_uid not in (os.getuid(), 0) or st.st_mode & 0o022:
        raise FalhaCondicao(f"{nome} pode ser alterado por outros usuários ou pertence a outro usuário")
    if executavel and not os.access(real, os.X_OK):
        raise FalhaCondicao(f"{nome} não é executável")
    return real


# ---------- Configuração (antes de qualquer consulta) ----------

def versao_tupla(texto):
    m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", texto or "")
    return tuple(int(x) for x in m.groups()) if m else None


def localizar_age():
    caminho = os.environ.get("SB_AGE_BIN") or shutil.which("age")
    if not caminho:
        raise FalhaCondicao("age não encontrado (defina SB_AGE_BIN)")
    if not os.path.lexists(caminho):
        raise FalhaCondicao("age não encontrado no caminho configurado")
    real = arquivo_confiavel(caminho, "o executável do age", executavel=True)
    try:
        rc, out, err = executar_curto([real, "--version"])
    except (OSError, subprocess.TimeoutExpired):
        raise FalhaCondicao("não consegui executar o age") from None
    versao = versao_tupla((out + err).decode("utf-8", "replace"))
    if rc != 0 or versao is None:
        raise FalhaCondicao("não consegui ler a versão do age")
    if versao < AGE_VERSAO_MIN:
        raise FalhaCondicao("versão do age antiga demais (mínimo 1.1.0)")
    return real, "%d.%d.%d" % versao


def impressao(destinatario):
    return hashlib.sha256(destinatario.encode("ascii")).hexdigest()[:12]


def ler_destinatarios(age_bin):
    caminho = os.environ.get("SB_AGE_RECIPIENTS_FILE")
    if not caminho:
        raise FalhaCondicao("defina SB_AGE_RECIPIENTS_FILE com as duas chaves públicas")
    abs_ = os.path.abspath(caminho)
    verificar_hierarquia(os.path.dirname(abs_), "arquivo de destinatários")
    try:
        fd = os.open(abs_, os.O_RDONLY | O_NOFOLLOW | O_CLOEXEC)
    except OSError:
        raise FalhaCondicao("arquivo de destinatários não encontrado ou é um link simbólico") from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise FalhaCondicao("arquivo de destinatários precisa ser um arquivo comum")
        if st.st_uid not in (os.getuid(), 0) or st.st_mode & 0o022:
            raise FalhaCondicao("arquivo de destinatários pode ser alterado por outros usuários ou pertence a outro usuário")
        bruto = b""
        while len(bruto) <= MAX_DESTINATARIOS_BYTES:  # lê no máximo 16.385 bytes (R30)
            parte = os.read(fd, MAX_DESTINATARIOS_BYTES + 1 - len(bruto))
            if not parte:
                break
            bruto += parte
    finally:
        os.close(fd)
    if len(bruto) > MAX_DESTINATARIOS_BYTES:
        raise FalhaCondicao("arquivo de destinatários grande demais (máximo 16 KB)")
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
            rc, _, _ = executar_curto([age_bin, "-e", "-r", ln])
        except (OSError, subprocess.TimeoutExpired):
            raise FalhaCondicao("não consegui validar os destinatários com o age") from None
        if rc != 0:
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
        rc, out, _ = executar_curto([DMSETUP, "table", "--", dm_nome])
    except (OSError, subprocess.TimeoutExpired):
        raise FalhaCondicao("não consegui consultar a tabela do dm-crypt (exige root); proteção não comprovada") from None
    texto = out.decode("ascii", "replace")
    if rc != 0 or not texto.strip():
        raise FalhaCondicao("não consegui consultar a tabela do dm-crypt (exige root); proteção não comprovada")
    for ln in texto.splitlines():
        campos = ln.split()
        if len(campos) < 5 or campos[2] != "crypt" or "null" in campos[3].lower():
            raise FalhaCondicao("a swap em device-mapper não está inteiramente cifrada; proteção não comprovada")


# ---------- Memória (R33, R34) ----------

def _ler(caminho):
    with open(caminho, encoding="ascii") as f:
        return f.read()


ILIMITADO_V1 = 1 << 60  # cgroup v1 usa ~9,2e18 como "sem limite"


def _folga_v2(pasta, eh_raiz):
    """Folga de um nível do cgroup v2: número, None (sem limite legítimo) ou FalhaCondicao."""
    arq_max = pasta / "memory.max"
    if not arq_max.exists():
        if eh_raiz:
            return None  # a raiz do cgroup v2 não tem memory.max: sem limite
        try:
            controle = _ler(pasta.parent / "cgroup.subtree_control").split()
        except (OSError, UnicodeDecodeError):
            raise FalhaCondicao("hierarquia de cgroup ilegível; limite de memória não comprovado") from None
        if "memory" in controle:
            raise FalhaCondicao("cgroup com controlador de memória ativo, mas sem limite legível; "
                                "restrição existente que não pode ser medida")
        return None  # controlador de memória não ativo neste nível: sem limite aqui
    try:
        maximo = _ler(arq_max).strip()
        usado = int(_ler(pasta / "memory.current").strip())
    except (OSError, ValueError, UnicodeDecodeError):
        raise FalhaCondicao("limite de memória do cgroup existe, mas não pode ser lido") from None
    if maximo == "max":
        return None
    if not maximo.isdigit():
        raise FalhaCondicao("formato inesperado no limite de memória do cgroup")
    return max(0, int(maximo) - usado)


def memoria_cgroup_livre():
    """(menor folga em bytes ou None, descrição). Restrição desconhecida nunca vira 'sem limite'."""
    try:
        linhas = [ln for ln in _ler(PROC_SELF_CGROUP).splitlines() if ln.strip()]
    except (OSError, UnicodeDecodeError):
        raise FalhaCondicao("não consegui ler o cgroup deste processo; limite de memória não comprovado") from None
    v2, v1 = None, None
    for ln in linhas:
        partes = ln.split(":", 2)
        if len(partes) != 3 or not partes[0].isdigit() or not partes[2].startswith("/"):
            raise FalhaCondicao("formato inesperado em /proc/self/cgroup; limite de memória não comprovado")
        if partes[0] == "0" and partes[1] == "":
            v2 = partes[2]
        elif "memory" in partes[1].split(","):
            v1 = partes[2]
    folgas = []
    if v1 is not None:
        atual = pathlib.PurePosixPath(v1)
        while True:
            pasta = pathlib.Path(CGROUP_RAIZ, "memory") / str(atual).lstrip("/")
            try:
                limite = int(_ler(pasta / "memory.limit_in_bytes").strip())
                usado = int(_ler(pasta / "memory.usage_in_bytes").strip())
            except (OSError, ValueError, UnicodeDecodeError):
                raise FalhaCondicao("cgroup v1 de memória ilegível; limite de memória não comprovado") from None
            if limite < ILIMITADO_V1:
                folgas.append(max(0, limite - usado))
            if str(atual) == "/":
                break
            atual = atual.parent
        desc = "cgroup v1"
    elif v2 is not None:
        atual = pathlib.PurePosixPath(v2)
        while True:
            pasta = pathlib.Path(CGROUP_RAIZ) / str(atual).lstrip("/")
            eh_raiz = str(atual) == "/"
            if not pasta.is_dir():
                raise FalhaCondicao("hierarquia de cgroup v2 ilegível; limite de memória não comprovado")
            f = _folga_v2(pasta, eh_raiz and not (pasta / "memory.max").exists())
            if f is not None:
                folgas.append(f)
            if eh_raiz:
                break
            atual = atual.parent
        desc = "cgroup v2" + (" (namespace: limites fora dele não são visíveis)" if v2 == "/" and folgas else "")
    else:
        return None, "sem cgroup de memória"
    return (min(folgas) if folgas else None), desc


def memoria_efetiva_mb():
    """(MB disponíveis agora, origem). MemAvailable limitado pela folga dos cgroups."""
    try:
        disponivel = None
        for ln in _ler(PROC_MEMINFO).splitlines():
            if ln.startswith("MemAvailable:"):
                disponivel = int(ln.split()[1]) * 1024
        if disponivel is None:
            raise ValueError
    except (OSError, ValueError, UnicodeDecodeError, IndexError):
        raise FalhaCondicao("não consegui medir a memória disponível") from None
    cg, desc = memoria_cgroup_livre()
    if cg is not None and cg < disponivel:
        return cg // (1024 * 1024), f"limite do {desc}"
    return disponivel // (1024 * 1024), f"memória do sistema ({desc})"


def verificar_memoria():
    """Recusa a execução se a memória disponível AGORA não for suficiente."""
    exigido = inteiro_env("SB_BACKUP_MIN_MEMORIA_MB", MIN_MEMORIA_MB, MIN_MEMORIA_MB)
    efetiva_mb, origem = memoria_efetiva_mb()
    if efetiva_mb < exigido:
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


# ---------- Pasta de destino (sempre por descritor) ----------

def dentro_de_repositorio(pasta):
    for p in [pasta, *pasta.parents]:
        if (p / ".git").exists():
            return True
    return False


def inteiro_env(nome, padrao, minimo):
    bruto = os.environ.get(nome)
    if bruto is None or bruto == "":
        return padrao
    if not bruto.isdigit() or int(bruto) < minimo:
        raise FalhaCondicao(f"{nome} precisa ser um número inteiro ≥ {minimo}")
    return int(bruto)


class Pasta:
    """Pasta de destino aberta sem seguir links; tudo é feito relativo ao descritor."""

    def __init__(self, caminho, fd):
        self.caminho = caminho
        self.fd = fd
        st = os.fstat(fd)
        self.id = (st.st_dev, st.st_ino)

    def abrir(self, nome, flags, modo=0o600):
        return os.open(nome, flags | O_NOFOLLOW | O_CLOEXEC, modo, dir_fd=self.fd)

    def lstat(self, nome):
        return os.stat(nome, dir_fd=self.fd, follow_symlinks=False)

    def listar(self):
        """Enumera por um descritor NOVO (aberto relativo à pasta validada), nunca pelo de vida longa:
        alguns sistemas de arquivos guardam a listagem associada a um descritor já lido."""
        fd = os.open(".", os.O_RDONLY | O_DIRECTORY | O_CLOEXEC, dir_fd=self.fd)
        try:
            return sorted(os.listdir(fd))
        finally:
            os.close(fd)

    def apagar(self, nome):
        os.unlink(nome, dir_fd=self.fd)

    def existe(self, nome):
        try:
            self.lstat(nome)
            return True
        except FileNotFoundError:
            return False

    def sincronizar(self):
        os.fsync(self.fd)

    def conferir(self):
        """A pasta no caminho ainda é a mesma que foi aberta e validada?"""
        try:
            st = os.stat(self.caminho, follow_symlinks=False)
        except OSError:
            raise FalhaCripto("a pasta de backup sumiu ou foi trocada durante a execução") from None
        if (st.st_dev, st.st_ino) != self.id or stat.S_ISLNK(st.st_mode):
            raise FalhaCripto("a pasta de backup foi trocada durante a execução; nada foi publicado")

    def fechar(self):
        try:
            os.close(self.fd)
        except OSError:
            pass


def preparar_pasta():
    """Verifica toda a hierarquia, dono, permissões e links ANTES de criar qualquer arquivo."""
    bruto = os.environ.get("SB_BACKUP_DIR")
    if not bruto:
        raise FalhaCondicao("defina SB_BACKUP_DIR com uma pasta protegida fora do repositório")
    caminho = pathlib.Path(os.path.abspath(bruto))
    if os.path.realpath(caminho) != str(caminho):
        raise FalhaCondicao("o caminho da pasta de backup contém link simbólico")
    if dentro_de_repositorio(caminho):
        raise FalhaCondicao("a pasta de backup está dentro de um repositório Git")
    verificar_hierarquia(caminho.parent, "pasta de backup")
    avisos = []
    uid = os.getuid()
    try:
        fd_mae = os.open(caminho.parent, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)
    except OSError:
        raise FalhaCondicao("não consegui abrir a pasta mãe da pasta de backup") from None
    try:
        try:
            os.mkdir(caminho.name, 0o700, dir_fd=fd_mae)
            avisos.append("pasta de backup criada com permissão 700")
        except FileExistsError:
            pass
        try:
            fd = os.open(caminho.name, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC, dir_fd=fd_mae)
        except OSError:
            raise FalhaCondicao("SB_BACKUP_DIR não é uma pasta (ou é um link simbólico)") from None
    finally:
        os.close(fd_mae)
    pasta = Pasta(caminho, fd)
    try:
        st = os.fstat(fd)
        if st.st_uid != uid:
            raise FalhaCondicao("a pasta de backup pertence a outro usuário")
        if st.st_mode & 0o077:
            os.fchmod(fd, 0o700)  # só a própria pasta de backup; nunca as pastas acima
            avisos.append("permissões da pasta de backup ajustadas para 700")
        ajustados = 0
        for nome in pasta.listar():
            if not (RE_ARQUIVO.match(nome) or nome.endswith(SUFIXO_COMPROVANTE) or RE_TMP.match(nome)
                    or nome == ".backup.lock"):
                continue
            try:
                sf = pasta.lstat(nome)
            except OSError:
                continue
            if stat.S_ISLNK(sf.st_mode) or not stat.S_ISREG(sf.st_mode) or sf.st_uid != uid or not sf.st_mode & 0o077:
                continue
            try:
                fd_arq = pasta.abrir(nome, os.O_RDONLY)
            except OSError:
                continue
            try:
                os.fchmod(fd_arq, 0o600)
                ajustados += 1
            finally:
                os.close(fd_arq)
        if ajustados:
            avisos.append(f"permissões de {ajustados} arquivo(s) de backup ajustadas para 600")
        try:
            vfs = os.statvfs(fd)
        except OSError:
            raise FalhaCondicao("não consegui medir o espaço livre") from None
        livre_mb = vfs.f_bavail * vfs.f_frsize // (1024 * 1024)
        minimo = inteiro_env("SB_BACKUP_MIN_LIVRE_MB", MIN_LIVRE_MB_PADRAO, 1)
        if livre_mb < minimo:
            raise FalhaCondicao(f"espaço livre insuficiente na pasta de backup ({livre_mb} MB; mínimo {minimo} MB)")
    except BaseException:
        pasta.fechar()
        raise
    return pasta, avisos


def travar(pasta):
    flags = os.O_RDWR | os.O_CREAT
    if fcntl is None:
        try:
            fd = pasta.abrir(".backup.lock", flags | os.O_EXCL)
        except FileExistsError:
            return None
        return ("excl", fd, pasta)
    try:
        fd = pasta.abrir(".backup.lock", flags)
    except OSError:
        raise FalhaCondicao("arquivo de trava inválido (link simbólico ou inacessível)") from None
    st = os.fstat(fd)
    if st.st_uid != os.getuid() or not stat.S_ISREG(st.st_mode):
        os.close(fd)
        raise FalhaCondicao("arquivo de trava pertence a outro usuário ou não é um arquivo comum")
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return ("flock", fd, pasta)


def liberar(trava):
    modo, fd, pasta = trava
    try:
        if modo == "flock":
            fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    finally:
        if modo == "excl":
            try:
                pasta.apagar(".backup.lock")
            except OSError:
                pass


# ---------- Consultas ----------

def caminho_conector():
    return os.environ.get("SB_SUPABASE_API") or str(
        pathlib.Path.home() / "workspace/custom-connectors/custom.supabase/bin/supabase_api.py")


def sql(consulta, limite):
    """Executa uma consulta pelo conector; o prazo cobre escrita, leitura e fim (R35)."""
    prazo = time.monotonic() + TEMPO_CONSULTA
    try:
        p = iniciar([PYTHON_EXEC or sys.executable, CONECTOR_EXEC or caminho_conector(), "POST",
                     f"/v1/projects/{REF}/database/query", "-"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        raise FalhaConsulta("não consegui executar o conector com as proteções obrigatórias") from None
    try:
        try:
            escrever_com_prazo(p.stdin.fileno(), json.dumps({"query": consulta}).encode("utf-8"), prazo,
                               TEMPO_CONSULTA, FalhaConsulta, VIGIA)
        except FalhaConsulta as e:
            if "encerrou" not in str(e):
                raise FalhaConsulta("tempo esgotado ao enviar a consulta ao conector") from None
        try:
            p.stdin.close()
        except OSError:
            pass
        buf = bytearray()
        fd = p.stdout.fileno()
        while True:
            resta = prazo - time.monotonic()
            if resta <= 0:
                raise FalhaConsulta("tempo esgotado na consulta")
            prontos, _, _ = select.select([fd], [], [], min(resta, INTERVALO_VIGIA))
            VIGIA()
            if not prontos:
                if p.poll() is not None:
                    # O conector terminou, mas um descendente pode manter a saída aberta:
                    # não espera o EOF; o grupo inteiro é encerrado logo depois.
                    break
                continue
            parte = os.read(fd, 1 << 16)
            if not parte:
                break
            buf += parte
            if len(buf) > limite:
                raise RespostaGrande("resposta acima do teto de memória")
        try:
            rc = p.wait(timeout=max(0.1, prazo - time.monotonic()))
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


def resumo_chave(valor):
    """Resumo de 8 bytes da chave primária (só para detectar repetição; nunca é gravado)."""
    return int.from_bytes(hashlib.blake2b(json.dumps(valor, sort_keys=True).encode("utf-8"),
                                          digest_size=8).digest(), "big")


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
            if len(vistos) + len(pagina) > MAX_CHAVES_PAGINACAO:
                raise FalhaConsulta(f"tabela grande demais para conferir repetições dentro do orçamento de memória "
                                    f"({MAX_CHAVES_PAGINACAO} chaves)")
            for r in pagina:
                if not isinstance(r, dict) or col not in r or r[col] is None:
                    raise FalhaConsulta("registro sem a chave primária na página")
                h = resumo_chave(r[col])
                if h in vistos:
                    # Repetição real (ou, com chance desprezível, colisão de resumo): nunca aceita.
                    raise FalhaConsulta("registro repetido entre páginas")
                vistos.add(h)
            total += len(pagina)
            ultimo = pagina[-1][col]
            VIGIA()
            yield pagina
        else:
            raise FalhaConsulta("paginação não terminou (limite de páginas)")
        depois = self.contar(t)
        if antes != depois or total != depois:
            raise FalhaConsulta(f"tabela mudou durante a exportação ou contagem divergente "
                                f"(antes {antes}, depois {depois}, exportados {total})")


# ---------- Criptografia ----------

class Cifrador:
    """Recebe os registros em pedaços e entrega ao age; só o cifrado vai para o disco."""

    def __init__(self, age_bin, destinatarios, pasta, tmp):
        self.pasta = pasta
        self.tmp = tmp
        self.p = None
        self.fd = pasta.abrir(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
        ESTADO.update(etapa="temporario", temporario=tmp)
        cmd = [age_bin, "-e"]
        for d in destinatarios:
            cmd += ["-r", d]
        try:
            self.p = iniciar(cmd, stdin=subprocess.PIPE, stdout=self.fd, stderr=subprocess.DEVNULL)
        except OSError:
            self.abortar()
            raise FalhaCripto("não consegui iniciar o age com as proteções obrigatórias") from None
        self.entrada = self.p.stdin.fileno()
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
        # Sem prazo total (a exportação pode ser longa), mas sem progresso por TEMPO_SEM_PROGRESSO = falha.
        escrever_com_prazo(self.entrada, dados, float("inf"), TEMPO_SEM_PROGRESSO, FalhaCripto, VIGIA)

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
        prazo = time.monotonic() + TEMPO_AGE
        while self.p.poll() is None:
            if time.monotonic() >= prazo:
                raise FalhaCripto("o age não terminou a tempo")
            VIGIA()
            time.sleep(0.05)
        rc = self.p.returncode
        encerrar(self.p)
        if rc != 0:
            raise FalhaCripto(f"o age terminou com código {rc}")
        try:
            os.fsync(self.fd)
        except OSError:
            raise FalhaCripto("não consegui gravar o arquivo cifrado no disco") from None
        os.close(self.fd)
        self.fd = None

    def abortar(self):
        if self.p is not None:
            encerrar(self.p)
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None
        try:
            self.pasta.apagar(self.tmp)
            ESTADO["temporario_removido"] = True
        except FileNotFoundError:
            ESTADO["temporario_removido"] = True
        except OSError:
            ESTADO["temporario_removido"] = False


def conferir_cifrado(pasta, nome, n_destinatarios):
    """Cabeçalho do age, número de destinatários, tamanho e SHA-256 do arquivo cifrado."""
    h = hashlib.sha256()
    tamanho = 0
    with os.fdopen(pasta.abrir(nome, os.O_RDONLY), "rb") as f:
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


def _renomear_sem_sobrescrever(pasta, origem, destino):
    """renameat2(RENAME_NOREPLACE). Devolve False se o sistema não oferecer a operação."""
    libc = _libc()
    fn = getattr(libc, "renameat2", None) if libc is not None else None
    if fn is None:
        return False
    fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    if fn(pasta.fd, os.fsencode(origem), pasta.fd, os.fsencode(destino), 1) == 0:  # RENAME_NOREPLACE = 1
        return True
    err = ctypes.get_errno()
    if err == errno.EEXIST:
        raise FalhaCripto("já existe um arquivo com o nome final; nada foi sobrescrito")
    if err in (errno.ENOSYS, errno.EINVAL, errno.EOPNOTSUPP):
        return False
    raise FalhaCripto("não consegui publicar o arquivo final") from None


def publicar(pasta, tmp, destino):
    """Cria o nome final sem nunca sobrescrever (R27): link atômico ou renameat2 NOREPLACE."""
    pasta.conferir()
    try:
        os.link(tmp, destino, src_dir_fd=pasta.fd, dst_dir_fd=pasta.fd, follow_symlinks=False)
        ligado = True
    except FileExistsError:
        raise FalhaCripto("já existe um arquivo com o nome final; nada foi sobrescrito") from None
    except OSError:
        ligado = False
    if ligado:
        try:
            pasta.apagar(tmp)
        except OSError:
            # O nome final já existe (mesmo arquivo, já cifrado); o temporário que sobrou nunca é
            # considerado válido e é removido na próxima execução. Não invalida a publicação.
            print("aviso: não consegui remover um temporário cifrado após publicar; ele será removido "
                  "na próxima execução", file=sys.stderr)
    elif not _renomear_sem_sobrescrever(pasta, tmp, destino):
        raise FalhaCripto("o sistema de arquivos não permite publicar sem risco de sobrescrever "
                          "(sem link e sem renameat2); nada foi publicado")
    pasta.sincronizar()


def gravar_comprovante(pasta, destino, dados):
    tmp = f"{destino}.{uuid.uuid4().hex}.tmp"
    fd = pasta.abrir(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(json.dumps(dados, ensure_ascii=False, indent=1).encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        publicar(pasta, tmp, destino)
    finally:
        try:
            if pasta.existe(tmp):
                pasta.apagar(tmp)
        except OSError:
            pass  # temporário do comprovante (sem dados): removido na próxima execução


# ---------- Rotação (desligada por padrão) ----------

def _sha256_nome(pasta_fd, nome):
    h = hashlib.sha256()
    with os.fdopen(os.open(nome, os.O_RDONLY | O_NOFOLLOW | O_CLOEXEC, dir_fd=pasta_fd), "rb") as f:
        for parte in iter(lambda: f.read(1 << 20), b""):
            h.update(parte)
    return h.hexdigest()


# Motivos que tornam o inventário inconfiável (impedem exclusões na rotação).
MOTIVOS_INCONSISTENCIA = ("falha de acesso", "desapareceu durante a validação")


def _avaliar_em(pasta_fd, nome):
    """(dados do comprovante ou None, motivo). O motivo não traz conteúdo, só a categoria:
    ok | sem comprovante | comprovante inválido (...) | cifrado não corresponde (...) |
    não é arquivo comum | falha de acesso | desapareceu durante a validação."""
    def _falha(e):
        return None, ("desapareceu durante a validação" if isinstance(e, FileNotFoundError) else "falha de acesso")
    comp = nome + SUFIXO_COMPROVANTE
    try:
        st_arq = os.stat(nome, dir_fd=pasta_fd, follow_symlinks=False)
    except OSError as e:
        return _falha(e)
    try:
        st_comp = os.stat(comp, dir_fd=pasta_fd, follow_symlinks=False)
    except FileNotFoundError:
        return None, "sem comprovante"
    except OSError as e:
        return _falha(e)
    if not stat.S_ISREG(st_arq.st_mode) or not stat.S_ISREG(st_comp.st_mode):
        return None, "não é arquivo comum"
    try:
        with os.fdopen(os.open(comp, os.O_RDONLY | O_NOFOLLOW | O_CLOEXEC, dir_fd=pasta_fd), "rb") as f:
            bruto = f.read(65536)
    except OSError as e:
        return _falha(e)
    try:
        d = json.loads(bruto.decode("utf-8"))
    except ValueError:
        return None, "comprovante inválido (JSON)"
    if not isinstance(d, dict) or d.get("formato") != FORMATO:
        return None, "comprovante inválido (formato)"
    if d.get("status") != "completo" or "INCOMPLETO" in nome:
        return None, "comprovante inválido (status)"
    if d.get("arquivo") != nome:
        return None, "comprovante inválido (nome)"
    if d.get("bytes_cifrado") != st_arq.st_size:
        return None, "cifrado não corresponde (tamanho)"
    try:
        if _sha256_nome(pasta_fd, nome) != d.get("sha256_cifrado"):
            return None, "cifrado não corresponde (hash)"
    except OSError as e:
        return _falha(e)
    return d, "ok"


def _comprovado_em(pasta_fd, nome):
    return _avaliar_em(pasta_fd, nome)[0]


def comprovado(arquivo, pasta=None):
    """Comprovante válido E hash do cifrado conferido; None caso contrário."""
    if pasta is not None:
        return _comprovado_em(pasta.fd, arquivo)
    arquivo = pathlib.Path(arquivo)
    fd = os.open(arquivo.parent, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)
    try:
        return _comprovado_em(fd, arquivo.name)
    finally:
        os.close(fd)


def inventario(pasta, motivos=None, erros=None):
    validos, incompletos, sem_confirmacao, outros = [], [], [], 0
    for nome in pasta.listar():
        try:
            st = pasta.lstat(nome)
        except OSError:
            if erros is not None and (RE_ARQUIVO.match(nome) or nome.endswith(SUFIXO_COMPROVANTE)):
                erros.append(nome)  # listado mas não consultável: inventário inconsistente
            continue
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            continue
        if not RE_ARQUIVO.match(nome):
            if nome.startswith("backup-") and not nome.endswith(SUFIXO_COMPROVANTE) and not RE_TMP.match(nome):
                outros += 1
            continue
        d, motivo = _avaliar_em(pasta.fd, nome)
        if motivos is not None and motivo not in ("ok", "sem comprovante", "comprovante inválido (status)"):
            motivos[motivo] = motivos.get(motivo, 0) + 1
        if motivo in MOTIVOS_INCONSISTENCIA:
            if erros is not None:
                erros.append(nome)  # validação interrompida por acesso: inventário inconfiável
            continue
        if d is not None:
            validos.append((str(d.get("gerado_em", "")), nome))
        elif nome.endswith("-INCOMPLETO" + SUFIXO_ARQUIVO):
            incompletos.append(nome)
        else:
            sem_confirmacao.append(nome)
    return validos, incompletos, sem_confirmacao, outros


def nomes_backup(pasta):
    return [n for n in pasta.listar() if RE_ARQUIVO.match(n)]


def rotacionar(pasta, completo_agora, manter, novo, diag):
    """Rotação com reconhecimento explícito do backup novo e conferência final independente."""
    if manter is None:
        # Rotação desligada (padrão): não recalcula hashes de backups antigos (R41). O backup novo já
        # foi conferido logo depois do comprovante, em executar().
        nomes = nomes_backup(pasta)
        return {"desligada": True, "arquivos_age": len(nomes)}
    motivos, erros = {}, []
    validos, incompletos, sem_confirmacao, outros = inventario(pasta, motivos, erros)
    nomes_validos = sorted(n for _, n in validos)
    diag["inventario_rotacao"] = {"comprovados": nomes_validos, "incompletos": sorted(incompletos),
                                  "sem_comprovante": sorted(sem_confirmacao), "nao_consultaveis": sorted(erros),
                                  "novo_presente": novo in nomes_validos or novo in incompletos}
    if erros:
        raise FalhaRotacao("inventário inconfiável antes das exclusões (arquivos que não puderam ser consultados "
                           "ou que sumiram durante a validação); nenhuma exclusão foi feita")
    if (completo_agora and novo not in nomes_validos) or (not completo_agora and novo not in incompletos):
        raise FalhaRotacao("o backup recém-publicado não aparece no inventário (listagem desatualizada?); "
                           "nenhuma exclusão foi feita")
    selecionados = []
    if completo_agora:
        antigos = [n for _, n in sorted(validos) if n != novo]  # o novo nunca é apagado
        selecionados += antigos[:max(0, len(validos) - manter)]
    sel_incompletos = [n for n in sorted(incompletos) if n != novo][:max(0, len(incompletos) - manter)]
    selecionados += sel_incompletos
    diag["selecionados"] = selecionados
    diag["removidos"] = []
    for nome in selecionados:
        pasta.apagar(nome)
        ESTADO["apagados"] += 1
        diag["removidos"].append(nome)
        if pasta.existe(nome + SUFIXO_COMPROVANTE):
            pasta.apagar(nome + SUFIXO_COMPROVANTE)
    # Conferência final por uma enumeração nova e independente (R39).
    erros_final = []
    final_validos, final_incompletos, final_sem, _ = inventario(pasta, None, erros_final)
    final_nomes = sorted(n for _, n in final_validos)
    presentes = set(final_nomes) | set(final_incompletos) | set(final_sem)
    esperado = min(manter, len(validos)) if completo_agora else len(validos)
    esperado_incompletos = len(incompletos) - len(sel_incompletos)
    preservados = (set(nomes_validos) | set(incompletos) | set(sem_confirmacao)) - set(selecionados)
    diag["inventario_final"] = {"comprovados": final_nomes, "incompletos": sorted(final_incompletos),
                                "sem_comprovante": sorted(final_sem), "nao_consultaveis": sorted(erros_final)}
    diag["retencao_efetiva"] = len(final_nomes)
    diag["retencao_esperada_nesta_execucao"] = esperado
    removidos = len(diag["removidos"])
    if erros_final:
        raise FalhaRotacao(f"conferência final inconfiável depois das exclusões ({removidos} arquivo(s) já "
                           "removido(s)); a retenção não pôde ser confirmada")
    divergencias = []
    if len(final_nomes) != esperado:
        divergencias.append(f"comprovados: esperados {esperado}, encontrados {len(final_nomes)}")
    if len(final_incompletos) != esperado_incompletos:
        divergencias.append(f"incompletos: esperados {esperado_incompletos}, encontrados {len(final_incompletos)}")
    if completo_agora and novo not in final_nomes:
        divergencias.append("backup novo ausente")
    if any(n in presentes for n in diag["removidos"]):
        divergencias.append("arquivo removido ainda presente")
    if not preservados <= presentes:
        divergencias.append(f"{len(preservados - presentes)} arquivo(s) que deveriam ser preservados não foram encontrados")
    if divergencias:
        raise FalhaRotacao(f"retenção não confirmada depois das exclusões ({removidos} arquivo(s) removido(s)): "
                           + "; ".join(divergencias))
    return {"desligada": False, "validos": len(final_nomes), "apagados": removidos, "sem_confirmacao": len(final_sem),
            "outros": outros, "rejeitados": motivos}


def limpar_temporarios(pasta):
    n = 0
    for nome in pasta.listar():
        if not RE_TMP.match(nome):
            continue
        try:
            st = pasta.lstat(nome)
        except OSError:
            continue
        if stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid():
            pasta.apagar(nome)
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
    erros, contagens, parciais, paginadas = {}, {}, [], []
    cif.escrever("{" + ",".join(f"{jd(k)}:{jd(v)}" for k, v in cabecalho.items()) + ',"tabelas":{')
    cif.inicio_conteudo()
    try:
        tabelas = exp.descobrir_tabelas()
        descoberta_ok = True
    except FalhaConsulta as e:
        erros["(descoberta das tabelas)"] = str(e)
        tabelas = [t for t in TABLES_RESERVA if t not in EXCLUIR]
        descoberta_ok = False
    instantaneo = False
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
                instantaneo = True
            del dados
    if not instantaneo:
        primeira = True
        for t in tabelas:
            VIGIA()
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
            paginadas.append(t)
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
    if instantaneo:
        consistencia = "instantâneo único (todas as tabelas numa só consulta)"
        limitacoes = None
    else:
        consistencia = ("consultas separadas: sem instantâneo único" +
                        ("; com tabelas paginadas (não consistentes em si)" if paginadas else ""))
        limitacoes = LIMITACAO_SEPARADAS + ("; " + LIMITACAO_PAGINACAO if paginadas else "")
    rodape = {
        "status": "completo" if completo else "incompleto",
        "consistencia": consistencia,
        "limitacoes_consistencia": limitacoes,
        "tabelas_paginadas": paginadas,
        "tabelas_descobertas": tabelas if descoberta_ok else None,
        "contagens": contagens, "erros": erros, "tabelas_parciais": parciais,
        "sha256_conteudo": cif.h_conteudo.hexdigest(),
        "conteudo_bytes": [cif.conteudo_ini, cif.conteudo_fim],
        "nota_hashes": ("sha256_conteudo cobre só os bytes de conteudo_bytes (o objeto 'tabelas'); "
                        "o hash do arquivo descriptografado completo e o do arquivo cifrado ficam no comprovante"),
    }
    cif.escrever('},"rodape":' + jd(rodape) + "}")
    return completo, tabelas, contagens, erros, consistencia, limitacoes, paginadas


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
    tmp = f"{base}{SUFIXO_ARQUIVO}.{uuid.uuid4().hex}.tmp"
    cabecalho = {"formato": FORMATO, "tipo": TIPO, "nao_inclui": NAO_INCLUI, "id": bid,
                 "gerado_em": agora.isoformat(), "projeto": REF}
    VIGIA(forcar=True)
    cif = Cifrador(age_bin, destinatarios, pasta, tmp)
    try:
        completo, tabelas, contagens, erros, consistencia, limitacoes, paginadas = exportar_cifrado(
            cif, Exportador(limite), cabecalho)
        cif.finalizar()
        sha_cifrado, bytes_cifrado = conferir_cifrado(pasta, tmp, len(destinatarios))
        nome = base + ("" if completo else "-INCOMPLETO") + SUFIXO_ARQUIVO
        diag = {"id_novo": bid, "novo_backup": nome, "retencao_configurada": manter,
                "antes_da_publicacao": nomes_backup(pasta)}
        publicar(pasta, tmp, nome)
    except BaseException:
        cif.abortar()
        raise
    ESTADO.update(etapa="publicado", arquivo=nome, completo=completo, temporario=None)
    if completo:
        gravar_comprovante(pasta, nome + SUFIXO_COMPROVANTE, {
            "formato": FORMATO, "arquivo": nome, "status": "completo", "id": bid,
            "gerado_em": agora.isoformat(), "projeto": REF,
            "sha256_cifrado": sha_cifrado, "bytes_cifrado": bytes_cifrado,
            "sha256_claro": cif.h_claro.hexdigest(), "bytes_claro": cif.bytes,
            "sha256_conteudo": cif.h_conteudo.hexdigest(), "conteudo_bytes": [cif.conteudo_ini, cif.conteudo_fim],
            "destinatarios_impressao": [impressao(d) for d in destinatarios], "age_versao": age_versao,
            "consistencia": consistencia, "contagens": contagens, "tabelas_paginadas": paginadas,
            "observacao": ("atesta a integridade do arquivo cifrado e que a exportação terminou completa; "
                           "não garante que a restauração funcione (só o teste de restauração comprova)"),
            "limitacoes_consistencia": limitacoes,
        })
        d_novo, motivo_novo = _avaliar_em(pasta.fd, nome)
        if d_novo is None:
            raise FalhaCripto(f"o comprovante do backup novo não foi confirmado ({motivo_novo})")
        ESTADO["etapa"] = "comprovado"
    diag["depois_do_comprovante"] = nomes_backup(pasta)
    diag["novo_presente_depois"] = nome in diag["depois_do_comprovante"]
    ESTADO["etapa"] = "rotacao"
    ESTADO["diagnostico"] = diag
    rot = rotacionar(pasta, completo, manter, nome, diag)
    ESTADO["etapa"] = "fim"
    eu, filhos = memoria_mb()
    print(nome, "|", "completo" if completo else "incompleto", "|", consistencia)
    print("registros por tabela:", contagens)
    if erros:
        print("falhas:", erros, file=sys.stderr)
    print(f"cifrado para 2 destinatários (impressões {', '.join(impressao(d) for d in destinatarios)}); "
          f"age {age_versao}; {'; '.join(avisos_swap)}")
    if rot["desligada"]:
        print(f"rotação: desligada | arquivos .age na pasta: {rot['arquivos_age']} (backups antigos não são "
              "reverificados com a rotação desligada; o novo foi conferido)")
    else:
        print(f"rotação: mantém {manter} | completos comprovados: {rot['validos']} | apagados: {rot['apagados']}"
              f" | sem comprovante (mantidos): {rot['sem_confirmacao']} | outros arquivos de backup (mantidos): {rot['outros']}"
              + (f" | comprovante presente mas recusado: {rot['rejeitados']}" if rot["rejeitados"] else ""))
    if manter is not None:
        print("diagnóstico da rotação:", json.dumps(diag, ensure_ascii=False))
    print(f"memória (pico): processo {eu} MB; maior subprocesso {filhos} MB; árvore inteira {VIGIA.pico_arvore:.1f} MB; "
          f"menor disponível durante a execução {VIGIA.menor_disponivel} MB")
    return 0 if completo else 1


def descrever_falha():
    """Mensagem exata sobre o que ficou no disco (R36)."""
    e = ESTADO
    apagados = e["apagados"]
    nada_apagado = ("nenhum arquivo foi apagado pela rotação" if apagados == 0 else
                    f"a rotação já tinha apagado {apagados} arquivo(s) antigo(s) antes da falha")
    if e["etapa"] in ("preparacao",):
        return "nenhum arquivo de backup foi produzido; " + nada_apagado
    if e["etapa"] == "temporario":
        if e["temporario_removido"]:
            return "nenhum arquivo de backup foi produzido (o temporário cifrado foi removido); " + nada_apagado
        return (f"ficou um temporário CIFRADO ({e['temporario']}); ele nunca é considerado válido e é removido "
                "na próxima execução; " + nada_apagado)
    if e["etapa"] == "publicado":
        if e["completo"]:
            return (f"o arquivo cifrado {e['arquivo']} foi gravado, mas SEM comprovante válido: não é um backup "
                    "válido e não entra na rotação; " + nada_apagado)
        return f"{e['arquivo']} é um backup INCOMPLETO cifrado (sem comprovante); " + nada_apagado
    if e["etapa"] in ("comprovado", "rotacao"):
        return (f"o backup {e['arquivo']} foi gravado{' e comprovado' if e['completo'] else ' (incompleto)'}, "
                f"mas a rotação falhou; {nada_apagado}")
    return nada_apagado


def main():
    os.umask(0o077)
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, _sinal)
    trava = None
    pasta = None
    try:
        try:
            endurecer_processo()
            global PYTHON_EXEC, CONECTOR_EXEC
            PYTHON_EXEC = arquivo_confiavel(sys.executable, "o interpretador Python", executavel=True)
            CONECTOR_EXEC = arquivo_confiavel(caminho_conector(), "o conector")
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
    except FalhaRotacao as e:
        print(f"erro: {e}. {descrever_falha()}.", file=sys.stderr)
        if ESTADO.get("diagnostico") is not None:
            print("diagnóstico da rotação:", json.dumps(ESTADO["diagnostico"], ensure_ascii=False), file=sys.stderr)
        return 1
    except (FalhaCripto, FalhaMemoria) as e:
        print(f"erro: {e}. {descrever_falha()}.", file=sys.stderr)
        return 1
    except Interrompido:
        print(f"erro: backup interrompido. {descrever_falha()}.", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"erro: o backup não terminou ({type(e).__name__}). {descrever_falha()}.", file=sys.stderr)
        return 1
    finally:
        encerrar_filhos()
        if trava is not None:
            liberar(trava)
        if pasta is not None:
            pasta.fechar()


if __name__ == "__main__":
    sys.exit(main())
