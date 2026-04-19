from __future__ import annotations

import argparse
import sys

from lsx import __version__
from lsx.core import (
    DiretorioNaoEncontradoError,
    formatar_longo,
    formatar_simples,
    listar_arquivos,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='lsx',
        description='Lista arquivos e diretórios',
        epilog='Exemplo: lsx src/ -la',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {__version__}',
    )

    # nargs='?' → aceita zero ou um valor
    # sem argumento: usa default='.'  (diretório atual)
    # com argumento: usa o caminho informado
    parser.add_argument(
        'path',
        nargs='?',
        default='.',
        metavar='CAMINHO',
        help='Diretório a listar (padrão: diretório atual)',
    )

    parser.add_argument(
        '-a', '--all',
        action='store_true',
        dest='mostrar_ocultos',
        help='Inclui arquivos e diretórios ocultos (começam com .)',
    )

    parser.add_argument(
        '-l',
        action='store_true',
        dest='formato_longo',
        help='Formato longo: permissões, tamanho, data e nome',
    )

    parser.add_argument(
        '-f', '--filter',
        choices=['tudo', 'arquivos', 'dirs'],
        default='tudo',
        dest='filtro',
        metavar='TIPO',
        help='Filtrar por tipo: tudo (padrão), arquivos ou dirs',
    )

    parser.add_argument(
        '-s', '--sort',
        choices=['nome', 'tamanho', 'data'],
        default='nome',
        dest='ordenar_por',
        metavar='CRITÉRIO',
        help='Ordenar por: nome (padrão), tamanho ou data',
    )

    parser.add_argument(
        '-r', '--recursive',
        action='store_true',
        dest='recursivo',
        help='Lista subdiretórios de forma recursiva',
    )

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        entradas = listar_arquivos(
            args.path,
            mostrar_ocultos=args.mostrar_ocultos,
            filtro=args.filtro,
            ordenar_por=args.ordenar_por,
            recursivo=args.recursivo,
        )
    except DiretorioNaoEncontradoError as e:
        print(f'Erro: {e}', file=sys.stderr)
        sys.exit(1)

    if not entradas:
        return

    if args.formato_longo:
        print(formatar_longo(entradas))
    else:
        print(formatar_simples(entradas))


if __name__ == '__main__':
    main()
