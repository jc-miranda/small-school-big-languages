#!/usr/bin/env python3
"""Backup de CONTEÚDO da SB Idiomas, para auditoria e recuperação parcial.

NÃO é um backup integral da plataforma. Exporta só os registros das tabelas
do esquema public para um arquivo JSON fora do Supabase. Ficam de fora:
  - Auth: usuários, senhas, fatores de 2FA e sessões (esquema auth);
  - Storage: fotos, anexos e áudios;
  - o esquema private e qualquer outro esquema fora de public;
  - a estrutura do banco: tabelas, tipos, funções, gatilhos, sequências e índices;
  - políticas de acesso (RLS), permissões (GRANT) e papéis;
  - configurações do projeto: captcha, e-mail/SMTP, chaves, URLs, Edge Functions,
    Workers e segredos.
Para restaurar a partir deste arquivo, é preciso recriar a estrutura antes e
reimportar os dados com cuidado. Um backup integral exige o dump completo do
banco (com o esquema auth), uma cópia do Storage e o registro das configurações.

Como funciona:
  - A lista de tabelas vem do próprio banco. Se a consulta falhar, as tabelas
    da lista antiga são exportadas só como tentativa de salvar algo: o backup
    sai marcado como INCOMPLETO e o código de saída é diferente de zero.
  - Cada consulta devolve uma única linha com os registros agregados em JSON
    (json_agg), junto da contagem feita na mesma consulta. Um limite de linhas
    da API não corta nada, e um corte no meio da resposta gera JSON inválido.
    As duas situações são detectadas.
  - Quando o total cabe em LIMITE_INSTANTANEO, todas as tabelas vêm numa única
    consulta (um só instantâneo do banco, consistente entre tabelas). Se não
    couber ou falhar, cada tabela vem na sua própria consulta, consistente
    dentro da tabela, mas não entre tabelas. Tabelas acima de LIMITE_TABELA
    vêm em páginas pela chave primária; se elas mudarem durante a exportação,
    o backup sai INCOMPLETO.
  - O arquivo é gravado num temporário e só depois ganha o nome final, sem
    sobrescrever nada. Só um backup completo ganha o comprovante
    "<arquivo>.verificado.json", com o SHA-256 do conteúdo.
  - A rotação mantém os MANTER_COMPLETOS backups comprovadamente completos
    (comprovante válido e hash conferido). Arquivos sem comprovante (antigos
    ou interrompidos) nunca contam na rotação e nunca são apagados.
    Backups incompletos nunca apagam backups completos.
  - Arquivos 600 e pasta 700. Só a pasta de backup e os arquivos de backup
    dentro dela têm as permissões ajustadas.
  - As mensagens de erro nunca trazem conteúdo do banco, credenciais nem a
    resposta do conector.

Variáveis de ambiente:
  SB_SUPABASE_API  caminho do conector (padrão: o do ambiente do Muse).
  SB_BACKUP_DIR    pasta de destino. Padrão: backups/ ao lado deste arquivo
                   (fora do Git pelo .gitignore). Recomendado: uma pasta
                   protegida fora do repositório.

Códigos de saída: 0 completo; 1 incompleto ou falha; 3 outra execução em andamento.
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import uuid

try:
    import fcntl
except ImportError:  # sistemas sem fcntl (Windows)
    fcntl = None

REF = "mfwekcqnntgdhrmlrvna"
# Lista antiga. Só é usada para tentar salvar algo quando a descoberta falha;
# nesse caso o backup sai sempre INCOMPLETO.
TABLES_RESERVA = ["profiles", "classes", "class_members", "lessons", "assignments", "submissions",
                  "class_diary", "oral_tests", "wall_posts", "attachments", "lesson_attendance",
                  "notifications", "audit_log"]
# Tabelas que ficam de fora de propósito (vazia: hoje tudo entra no backup).
EXCLUIR = set()
MANTER_COMPLETOS = 8
MANTER_INCOMPLETOS = 8
LIMITE_INSTANTANEO = 50000  # total de registros para exportar tudo numa única consulta
LIMITE_TABELA = 5000        # acima disso, a tabela vem em páginas pela chave primária
PAGINA = 2000
TENTATIVAS_TABELA = 2
TEMPO_CONSULTA = 120
TIPO = "backup de conteúdo para auditoria e recuperação parcial (não é backup integral da plataforma)"
NAO_INCLUI = [
    "Auth: usuários, senhas, fatores de 2FA e sessões (esquema auth)",
    "Storage: fotos, anexos e áudios",
    "esquema private e outros esquemas fora de public",
    "estrutura do banco: tabelas, tipos, funções, gatilhos, sequências e índices",
    "políticas de acesso (RLS), permissões (GRANT) e papéis",
    "configurações do projeto: captcha, e-mail/SMTP, chaves, URLs, Edge Functions, Workers e segredos",
]
SUFIXO_COMPROVANTE = ".verificado.json"
RE_ARQUIVO = re.compile(r"^backup-.+\.json$")
RE_TIPO_SQL = re.compile(r"^[a-z0-9 _(),.\[\]\"]+$")


class FalhaConsulta(Exception):
    """Erro já sanitizado: a mensagem nunca traz conteúdo do banco nem credenciais."""


# ---------- Consultas ----------

def caminho_conector():
    return os.environ.get("SB_SUPABASE_API") or str(
        pathlib.Path.home() / "workspace/custom-connectors/custom.supabase/bin/supabase_api.py")


def sql(consulta):
    try:
        p = subprocess.run([sys.executable, caminho_conector(), "POST",
                            f"/v1/projects/{REF}/database/query", "-"],
                           input=json.dumps({"query": consulta}), capture_output=True,
                           text=True, timeout=TEMPO_CONSULTA)
    except subprocess.TimeoutExpired:
        raise FalhaConsulta("tempo esgotado na consulta") from None
    except OSError:
        raise FalhaConsulta("não consegui executar o conector") from None
    # stdout e stderr do conector nunca são mostrados: podem conter dados ou credenciais.
    if p.returncode != 0:
        raise FalhaConsulta(f"o conector terminou com código {p.returncode}")
    try:
        dados = json.loads(p.stdout)
    except ValueError:
        raise FalhaConsulta("resposta do conector não é JSON válido (possivelmente cortada)") from None
    if not isinstance(dados, dict) or "result" not in dados:
        raise FalhaConsulta("resposta do conector sem o campo result (consulta recusada pelo banco)")
    if not isinstance(dados["result"], list):
        raise FalhaConsulta("campo result em formato inesperado")
    return dados["result"]


def ident(nome):
    return '"' + nome.replace('"', '""') + '"'


def tabela_sql(t):
    return '"public".' + ident(t)


def literal(valor):
    return "'" + str(valor).replace("'", "''") + "'"


def marca(**campos):
    # Comentário ignorado pelo banco; identifica a operação nos testes com conector falso.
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


def descobrir_tabelas():
    resultado = sql(marca(op="tabelas")
                    + "select c.relname as table_name from pg_catalog.pg_class c "
                      "join pg_catalog.pg_namespace n on n.oid = c.relnamespace "
                      "where n.nspname = 'public' and c.relkind in ('r', 'p') and not c.relispartition "
                      "order by c.relname;")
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


def contar(t):
    return inteiro(valor_unico(sql(marca(op="contar", t=hexa(t))
                                   + f"select count(*) as n from {tabela_sql(t)};"), "n"))


def bloco_sql(t):
    return (f"(select json_build_object('n', count(*), 'rows', coalesce(json_agg(x), '[]'::json)) "
            f"from {tabela_sql(t)} x)")


def validar_bloco(bloco):
    if not isinstance(bloco, dict) or not isinstance(bloco.get("rows"), list):
        raise FalhaConsulta("bloco de dados em formato inesperado")
    n = inteiro(bloco.get("n"))
    recebidos = len(bloco["rows"])
    if recebidos != n:
        raise FalhaConsulta(f"contagem divergente: o banco contou {n} e vieram {recebidos} (resultado truncado?)")
    return bloco["rows"]


def exportar_instantaneo(tabelas):
    colunas = ", ".join(f"{bloco_sql(t)} as c{i}" for i, t in enumerate(tabelas))
    resultado = sql(marca(op="instantaneo", ts=",".join(hexa(t) for t in tabelas))
                    + f"select {colunas};")
    if len(resultado) != 1 or not isinstance(resultado[0], dict):
        raise FalhaConsulta("resposta do instantâneo com formato inesperado")
    dados = {}
    for i, t in enumerate(tabelas):
        dados[t] = validar_bloco(valor_unico(resultado, f"c{i}"))
    return dados


def exportar_unica(t):
    return validar_bloco(valor_unico(sql(marca(op="tabela", t=hexa(t))
                                         + f"select {bloco_sql(t)} as d;"), "d"))


def chave_primaria(t):
    resultado = sql(marca(op="pk", t=hexa(t))
                    + "select a.attname as col, format_type(a.atttypid, a.atttypmod) as tipo "
                      "from pg_catalog.pg_index i join pg_catalog.pg_attribute a "
                      "on a.attrelid = i.indrelid and a.attnum = any(i.indkey) "
                      f"where i.indrelid = {literal(tabela_sql(t))}::regclass and i.indisprimary;")
    if len(resultado) != 1 or not isinstance(resultado[0], dict):
        raise FalhaConsulta("tabela grande sem chave primária simples: não dá para paginar com segurança")
    col, tipo = resultado[0].get("col"), resultado[0].get("tipo")
    if not isinstance(col, str) or not isinstance(tipo, str) or not RE_TIPO_SQL.match(tipo):
        raise FalhaConsulta("chave primária em formato inesperado")
    return col, tipo


def exportar_paginas(t):
    col, tipo = chave_primaria(t)
    antes = contar(t)
    linhas, vistos, ultimo = [], set(), None
    limite_paginas = antes // PAGINA + 1000
    for _ in range(limite_paginas):
        filtro = "" if ultimo is None else f" where {ident(col)} > {literal(ultimo)}::{tipo}"
        consulta = (marca(op="pagina", t=hexa(t), apos="" if ultimo is None else hexa(ultimo), lim=PAGINA)
                    + f"select coalesce(json_agg(x order by {ident(col)}), '[]'::json) as rows from "
                      f"(select * from {tabela_sql(t)}{filtro} order by {ident(col)} limit {PAGINA}) x;")
        pagina = valor_unico(sql(consulta), "rows")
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
        linhas.extend(pagina)
        ultimo = pagina[-1][col]
    else:
        raise FalhaConsulta("paginação não terminou (limite de páginas)")
    depois = contar(t)
    if antes != depois or len(linhas) != depois:
        raise FalhaConsulta(f"tabela mudou durante a exportação ou contagem divergente "
                            f"(antes {antes}, depois {depois}, exportados {len(linhas)})")
    return linhas


# ---------- Arquivos ----------

def posix():
    return os.name == "posix"


def pasta_destino():
    return pathlib.Path(os.environ.get("SB_BACKUP_DIR")
                        or (pathlib.Path(__file__).resolve().parent / "backups"))


def dentro_de_repositorio(pasta):
    for p in [pasta, *pasta.parents]:
        if (p / ".git").exists():
            return True
    return False


def preparar_pasta(pasta):
    """Cria a pasta e restringe as permissões SÓ dela e dos arquivos de backup dentro dela."""
    avisos = []
    if pasta.is_symlink():
        raise OSError("a pasta de backup é um link simbólico")
    pasta.mkdir(parents=True, exist_ok=True)
    if posix():
        if pasta.stat().st_mode & 0o077:
            os.chmod(pasta, 0o700)
            avisos.append("permissões da pasta de backup ajustadas para 700")
        ajustados = 0
        for f in pasta.iterdir():
            if f.is_symlink() or not f.is_file():
                continue
            if RE_ARQUIVO.match(f.name) or f.name.endswith(".tmp") or f.name == ".backup.lock":
                if f.stat().st_mode & 0o077:
                    os.chmod(f, 0o600)
                    ajustados += 1
        if ajustados:
            avisos.append(f"permissões de {ajustados} arquivo(s) de backup ajustadas para 600")
    if dentro_de_repositorio(pasta):
        avisos.append("a pasta de backup está dentro de um repositório Git; recomendado definir "
                      "SB_BACKUP_DIR para uma pasta protegida fora do repositório")
    return avisos


def travar(pasta):
    caminho = pasta / ".backup.lock"
    if fcntl is not None:
        fd = os.open(caminho, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return None
        return ("flock", fd, caminho)
    try:
        fd = os.open(caminho, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return None
    return ("excl", fd, caminho)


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


def fsync_pasta(pasta):
    if not posix():
        return
    fd = os.open(pasta, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def gravar_atomico(destino, conteudo):
    """Grava num temporário exclusivo e só então cria o nome final, sem sobrescrever."""
    tmp = destino.with_name(f"{destino.name}.{uuid.uuid4().hex}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(conteudo)
            f.flush()
            os.fsync(f.fileno())
        try:
            os.link(tmp, destino)  # falha se o destino já existir: nunca sobrescreve
        except FileExistsError:
            raise
        except OSError:
            if destino.exists():
                raise FileExistsError(str(destino.name)) from None
            os.replace(tmp, destino)
        fsync_pasta(destino.parent)
    finally:
        if tmp.exists():
            tmp.unlink()


def limpar_temporarios(pasta):
    # Temporários sobram só de execuções interrompidas e nunca são backups válidos.
    n = 0
    for f in pasta.glob("backup-*.tmp"):
        if f.is_file() and not f.is_symlink():
            f.unlink()
            n += 1
    return n


def sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for parte in iter(lambda: f.read(1 << 20), b""):
            h.update(parte)
    return h.hexdigest()


def comprovado(arquivo):
    """Completo só com comprovante válido E hash conferido. Nunca presume pelo nome."""
    comp = arquivo.with_name(arquivo.name + SUFIXO_COMPROVANTE)
    try:
        if not comp.is_file() or comp.is_symlink() or arquivo.is_symlink():
            return None
        dados = json.loads(comp.read_text(encoding="utf-8"))
        if (not isinstance(dados, dict) or dados.get("status") != "completo"
                or dados.get("arquivo") != arquivo.name or "INCOMPLETO" in arquivo.name
                or not isinstance(dados.get("sha256"), str)
                or dados.get("bytes") != arquivo.stat().st_size
                or sha256_arquivo(arquivo) != dados["sha256"]):
            return None
        return dados
    except (OSError, ValueError):
        return None


def confirmado_incompleto(arquivo):
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        return isinstance(dados, dict) and dados.get("status") == "incompleto"
    except (OSError, ValueError):
        return False


def rotacionar(pasta, completo_agora):
    principais = sorted(f for f in pasta.iterdir()
                        if f.is_file() and not f.is_symlink() and RE_ARQUIVO.match(f.name)
                        and not f.name.endswith(SUFIXO_COMPROVANTE))
    validos, incompletos, sem_confirmacao = [], [], []
    for f in principais:
        dados = comprovado(f)
        if dados is not None:
            validos.append((str(dados.get("gerado_em", "")), f))
        elif "INCOMPLETO" in f.name and confirmado_incompleto(f):
            incompletos.append(f)
        else:
            sem_confirmacao.append(f)
    apagados = 0
    # Só uma execução completa apaga backups completos antigos.
    if completo_agora:
        validos.sort()
        for _, f in validos[:-MANTER_COMPLETOS]:
            f.unlink()
            f.with_name(f.name + SUFIXO_COMPROVANTE).unlink()
            apagados += 1
    for f in sorted(incompletos)[:-MANTER_INCOMPLETOS]:
        f.unlink()
    return {"validos": min(len(validos), MANTER_COMPLETOS) if completo_agora else len(validos),
            "apagados": apagados, "sem_confirmacao": len(sem_confirmacao)}


# ---------- Execução ----------

def exportar(erros):
    """Devolve (tabelas, dados, consistencia, descoberta_ok). Erros vão para `erros`."""
    try:
        tabelas = descobrir_tabelas()
        descoberta_ok = True
    except FalhaConsulta as e:
        erros["(descoberta das tabelas)"] = str(e)
        tabelas = [t for t in TABLES_RESERVA if t not in EXCLUIR]
        descoberta_ok = False
    if descoberta_ok:
        try:
            total = sum(contar(t) for t in tabelas)
        except FalhaConsulta:
            total = None
        if total is not None and total <= LIMITE_INSTANTANEO:
            try:
                return tabelas, exportar_instantaneo(tabelas), "instantâneo único (todas as tabelas numa só consulta)", True
            except FalhaConsulta:
                pass  # continua tabela por tabela
    dados = {}
    for t in tabelas:
        for _ in range(TENTATIVAS_TABELA):
            try:
                n = contar(t)
                dados[t] = exportar_unica(t) if n <= LIMITE_TABELA else exportar_paginas(t)
                erros.pop(t, None)
                break
            except FalhaConsulta as e:
                erros[t] = str(e)
            except Exception as e:  # nunca mostra a mensagem: pode conter dados
                erros[t] = f"erro interno ({type(e).__name__})"
    return tabelas, dados, "por tabela (cada tabela consistente; o conjunto não é um instantâneo único)", descoberta_ok


def executar(pasta):
    agora = datetime.datetime.now(datetime.timezone.utc)
    bid = uuid.uuid4().hex[:12]
    removidos = limpar_temporarios(pasta)
    if removidos:
        print(f"aviso: {removidos} arquivo(s) temporário(s) de execução interrompida removido(s)", file=sys.stderr)
    erros = {}
    tabelas, dados, consistencia, descoberta_ok = exportar(erros)
    completo = descoberta_ok and not erros and set(dados) == set(tabelas)
    contagens = {t: len(dados[t]) for t in tabelas if t in dados}
    saida = {
        "tipo": TIPO, "nao_inclui": NAO_INCLUI, "formato": 2, "id": bid,
        "gerado_em": agora.isoformat(), "projeto": REF,
        "status": "completo" if completo else "incompleto",
        "consistencia": consistencia,
        "tabelas_descobertas": tabelas if descoberta_ok else None,
        "contagens": contagens, "erros": erros, "tabelas": dados,
    }
    nome = f"backup-{agora:%Y-%m-%dT%H-%M-%SZ}-{bid}" + ("" if completo else "-INCOMPLETO") + ".json"
    conteudo = json.dumps(saida, ensure_ascii=False, indent=1, default=str).encode("utf-8")
    gravar_atomico(pasta / nome, conteudo)
    if completo:
        comprovante = {"arquivo": nome, "status": "completo", "sha256": hashlib.sha256(conteudo).hexdigest(),
                       "bytes": len(conteudo), "id": bid, "gerado_em": agora.isoformat(),
                       "contagens": contagens}
        gravar_atomico(pasta / (nome + SUFIXO_COMPROVANTE),
                       json.dumps(comprovante, ensure_ascii=False, indent=1).encode("utf-8"))
    rot = rotacionar(pasta, completo)
    print(nome, "|", saida["status"], "|", consistencia)
    print("registros por tabela:", contagens)
    if erros:
        print("falhas:", erros, file=sys.stderr)
    print(f"backups completos comprovados: {rot['validos']} | completos antigos apagados: {rot['apagados']}"
          f" | arquivos sem comprovante mantidos (não contam): {rot['sem_confirmacao']}")
    return 0 if completo else 1


def main():
    if posix():
        os.umask(0o077)
    pasta = pasta_destino()
    try:
        for aviso in preparar_pasta(pasta):
            print("aviso:", aviso, file=sys.stderr)
    except OSError:
        print("erro: não consegui preparar a pasta de backup", file=sys.stderr)
        return 1
    trava = travar(pasta)
    if trava is None:
        print("outra execução do backup está em andamento; nada foi feito", file=sys.stderr)
        return 3
    try:
        return executar(pasta)
    except Exception as e:  # nunca mostra a mensagem: pode conter dados
        print(f"erro: o backup não terminou ({type(e).__name__}); nenhum backup válido foi apagado", file=sys.stderr)
        return 1
    finally:
        liberar(trava)


if __name__ == "__main__":
    sys.exit(main())
