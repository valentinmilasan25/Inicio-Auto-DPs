from __future__ import annotations

import argparse
import filecmp
import logging
import shutil
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Optional, Sequence, Tuple

LOGGER = logging.getLogger("inicio_auto_dps")
DEFAULT_FILENAMES: Tuple[str, ...] = tuple(
    f"DP{number:03d}G001.1.txt" for number in range(1, 16)
)
DEFAULT_SOURCE = Path(
    r"\\192.168.192.101\Archivos de programa\GEINSA\GnxServer\FindeDia"
)
DEFAULT_BACKUP_ROOT = Path(
    r"\\srvfile01\Departaments\Informatica\QuadresGenerals\Tancaments Diaris\Resum_Rayons\DPs\backup"
)
DEFAULT_DESTINATION = Path(
    r"\\srvfile01\Departaments\Informatica\QuadresGenerals\Tancaments Diaris\Resum_Rayons\DPs"
)


@dataclass(frozen=True)
class Config:
    source_dir: Path
    backup_root: Path
    destination_dir: Path
    filenames: Tuple[str, ...] = DEFAULT_FILENAMES


def source_files(config: Config) -> Tuple[Path, ...]:
    return tuple(config.source_dir / filename for filename in config.filenames)


def validate_sources(config: Config) -> Tuple[Path, ...]:
    files = source_files(config)
    missing = [str(path) for path in files if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Faltan archivos de origen: " + ", ".join(missing)
        )
    return files


def backup_name(source: Path, run_date: date) -> str:
    return f"{source.stem}.{run_date:%Y%m%d}{source.suffix}"


def copy_verified(source: Path, target: Path, dry_run: bool) -> None:
    if dry_run:
        LOGGER.info("Copia simulada: %s -> %s", source, target)
        return
    shutil.copy2(source, target)
    if not filecmp.cmp(source, target, shallow=False):
        raise IOError(f"El archivo copiado no coincide con el original: {target}")


def run_process(
    config: Config,
    run_date: Optional[date] = None,
    dry_run: bool = False,
) -> None:
    current_date = run_date or date.today()
    files = validate_sources(config)
    backup_dir = config.backup_root / str(current_date.year)

    if dry_run:
        for source in files:
            copy_verified(
                source,
                backup_dir / backup_name(source, current_date),
                True,
            )
            copy_verified(source, config.destination_dir / source.name, True)
        LOGGER.info("Simulación completada; no se han copiado archivos")
        return

    backup_dir.mkdir(parents=True, exist_ok=True)
    config.destination_dir.mkdir(parents=True, exist_ok=True)

    if current_date.month == 12 and current_date.day == 31:
        next_year_dir = config.backup_root / str(current_date.year + 1)
        next_year_dir.mkdir(parents=True, exist_ok=True)
        LOGGER.info(
            "Directorio de backup del próximo año preparado: %s",
            next_year_dir,
        )

    for source in files:
        target = backup_dir / backup_name(source, current_date)
        copy_verified(source, target, False)
        LOGGER.info("Backup copiado: %s", target)

    for source in files:
        target = config.destination_dir / source.name
        copy_verified(source, target, False)
        LOGGER.info("Archivo copiado: %s", target)

    LOGGER.info("Copias completadas: %d archivos de origen", len(files))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Copia los archivos DPs a backup y destino con validación."
    )
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--backup-root", type=Path, default=DEFAULT_BACKUP_ROOT)
    parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION)
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path("inicio_auto_dps.log"),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra las copias que se harían sin modificar archivos.",
    )
    return parser


def configure_logging(log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        configure_logging(args.log_file)
    except OSError as exc:
        print(f"No se puede abrir el archivo de registro: {exc}", file=sys.stderr)
        return 1

    config = Config(
        source_dir=args.source,
        backup_root=args.backup_root,
        destination_dir=args.destination,
    )
    LOGGER.info("Inicio del proceso")
    try:
        run_process(config, dry_run=args.dry_run)
    except Exception:
        LOGGER.exception("El proceso ha fallado")
        return 1

    LOGGER.info("Proceso terminado correctamente")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
