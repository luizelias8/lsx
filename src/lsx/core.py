"""
Funções para listagem de arquivos. Toda lógica fica aqui,
separada da interface de linha de comando.
"""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class EntradaArquivo:
    nome: str
    caminho: Path
    is_dir: bool
    tamanho: int          # bytes
    modificado_em: datetime
    permissoes: str       # ex: 'drwxr-xr-x'


class DiretorioNaoEncontradoError(Exception):
    pass


def _permissoes(modo: int, is_dir: bool) -> str:
    """
    Converte o modo numérico de um arquivo em string no estilo Unix.

    >>> _permissoes(0o755, True)
    'drwxr-xr-x'
    >>> _permissoes(0o644, False)
    '-rw-r--r--'
    """
    tipo = 'd' if is_dir else '-'

    bits = [
        (stat.S_IRUSR, 'r'), (stat.S_IWUSR, 'w'), (stat.S_IXUSR, 'x'),
        (stat.S_IRGRP, 'r'), (stat.S_IWGRP, 'w'), (stat.S_IXGRP, 'x'),
        (stat.S_IROTH, 'r'), (stat.S_IWOTH, 'w'), (stat.S_IXOTH, 'x'),
    ]

    return tipo + ''.join(c if modo & bit else '-' for bit, c in bits)


def _tamanho_legivel(bytes: int) -> str:
    """
    Converte tamanho em bytes para formato legível.

    >>> _tamanho_legivel(1024)
    '1.0 KB'
    >>> _tamanho_legivel(500)
    '500 B'
    """
    for unidade in ('B', 'KB', 'MB', 'GB'):
        if bytes < 1024:
            return f'{bytes:.0f} {unidade}' if unidade == 'B' else f'{bytes:.1f} {unidade}'
        bytes /= 1024
    return f'{bytes:.1f} TB'


def _criar_entrada(item: Path) -> EntradaArquivo | None:
    """
    Cria um EntradaArquivo a partir de um Path.
    Retorna None se não for possível acessar os metadados.
    """
    try:
        st = item.stat()
    except PermissionError:
        return None

    return EntradaArquivo(
        nome=item.name,
        caminho=item,
        is_dir=item.is_dir(),
        tamanho=st.st_size,
        modificado_em=datetime.fromtimestamp(st.st_mtime),
        permissoes=_permissoes(st.st_mode, item.is_dir()),
    )


def _ordenar(entradas: list[EntradaArquivo], criterio: str) -> list[EntradaArquivo]:
    """
    Ordena a lista de entradas pelo critério informado.

    Critérios válidos: 'nome', 'tamanho', 'data'.
    """
    if criterio == 'tamanho':
        return sorted(entradas, key=lambda e: e.tamanho)
    if criterio == 'data':
        return sorted(entradas, key=lambda e: e.modificado_em)
    # padrão: nome — diretórios primeiro, depois por nome (case-insensitive)
    return sorted(entradas, key=lambda e: (not e.is_dir, e.nome.lower()))


def listar_arquivos(
    caminho: str | Path = '.',
    mostrar_ocultos: bool = False,
    filtro: str = 'tudo',
    ordenar_por: str = 'nome',
    recursivo: bool = False,
) -> list[EntradaArquivo]:
    """
    Lista arquivos e diretórios de um caminho.

    Parâmetros:
        caminho: diretório a listar (padrão: '.')
        mostrar_ocultos: inclui entradas que começam com '.'
        filtro: 'tudo', 'arquivos' ou 'dirs'
        ordenar_por: 'nome', 'tamanho' ou 'data'
        recursivo: percorre subdiretórios com os.walk

    Levanta DiretorioNaoEncontradoError se o caminho não existir ou não for diretório.
    """
    path = Path(caminho)

    if not path.exists():
        raise DiretorioNaoEncontradoError(f"caminho não encontrado: '{caminho}'")

    if not path.is_dir():
        raise DiretorioNaoEncontradoError(f"não é um diretório: '{caminho}'")

    entradas = []

    if recursivo:
        for root, dirs, files in os.walk(path):
            # controla ocultos dentro do os.walk modificando dirs in-place
            if not mostrar_ocultos:
                dirs[:] = [d for d in dirs if not d.startswith('.')]

            if filtro in ('tudo', 'dirs'):
                for d in dirs:
                    entrada = _criar_entrada(Path(root) / d)
                    if entrada:
                        entradas.append(entrada)

            if filtro in ('tudo', 'arquivos'):
                for f in files:
                    item = Path(root) / f
                    if not mostrar_ocultos and item.name.startswith('.'):
                        continue
                    entrada = _criar_entrada(item)
                    if entrada:
                        entradas.append(entrada)
    else:
        for item in path.iterdir():
            if not mostrar_ocultos and item.name.startswith('.'):
                continue

            if filtro == 'arquivos' and item.is_dir():
                continue
            if filtro == 'dirs' and not item.is_dir():
                continue

            entrada = _criar_entrada(item)
            if entrada:
                entradas.append(entrada)

    return _ordenar(entradas, ordenar_por)


def formatar_simples(entradas: list[EntradaArquivo]) -> str:
    """
    Formato padrão: apenas os nomes, um por linha.
    Diretórios aparecem com '/' no final.
    """
    linhas = []
    for e in entradas:
        nome = e.nome + '/' if e.is_dir else e.nome
        linhas.append(nome)
    return '\n'.join(linhas)


def formatar_longo(entradas: list[EntradaArquivo]) -> str:
    """
    Formato longo (-l): permissões, tamanho, data e nome.

    Exemplo de saída:
        drwxr-xr-x    4.0 KB  2025-04-10 14:23  src/
        -rw-r--r--    1.2 KB  2025-04-10 14:23  README.md
    """
    if not entradas:
        return ''

    # calcula a largura máxima do tamanho para alinhar colunas
    tamanhos = [_tamanho_legivel(e.tamanho) for e in entradas]
    largura = max(len(t) for t in tamanhos)

    linhas = []
    for e, tamanho_str in zip(entradas, tamanhos):
        data = e.modificado_em.strftime('%Y-%m-%d %H:%M')
        nome = e.nome + '/' if e.is_dir else e.nome
        linhas.append(
            f'{e.permissoes}  {tamanho_str:>{largura}}  {data}  {nome}'
        )

    return '\n'.join(linhas)
