import argparse
import json
import logging
import os

from sqlalchemy import create_engine

from platform_app.db import engine_for
from platform_app.lake import export_delta
from platform_app.pipeline import ingest
from platform_app.sources import ingest_postgres, read_api, read_file
from platform_app.telemetry import configure


def main():
    parser = argparse.ArgumentParser(description="Data quality and medallion pipeline")
    commands = parser.add_subparsers(dest="command", required=True)
    file = commands.add_parser("ingest-file")
    file.add_argument("path")
    file.add_argument("--source", default="orders-file")
    api = commands.add_parser("ingest-api")
    api.add_argument("url")
    api.add_argument("--allow-host", action="append", required=True)
    api.add_argument("--source", default="orders-api")
    commands.add_parser("ingest-postgres")
    commands.add_parser("export-delta")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    configure()
    engine = engine_for()
    try:
        if args.command == "ingest-file":
            result = ingest(engine, read_file(args.path), args.source)
        elif args.command == "ingest-api":
            result = ingest(engine, read_api(args.url, set(args.allow_host)), args.source)
        elif args.command == "ingest-postgres":
            source = create_engine(os.environ["SOURCE_DATABASE_URL"])
            try:
                result = ingest_postgres(engine, source)
            finally:
                source.dispose()
        else:
            result = export_delta(engine, os.getenv("LAKE_PATH", "./var/lake"))
        print(json.dumps(result, indent=2))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
