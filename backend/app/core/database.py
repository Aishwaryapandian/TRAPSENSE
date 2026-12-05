
from typing import AsyncGenerator, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings
from app.core.logging import logger


class Base(DeclarativeBase):
    pass


_engine: Optional[AsyncEngine] = None
_session_maker: Optional[async_sessionmaker[AsyncSession]] = None


def get_engine() -> Optional[AsyncEngine]:
    global _engine

    if _engine is None and settings.DATABASE_URL:
        try:
            connect_args = {}

            if settings.DATABASE_URL.startswith("sqlite"):
                connect_args = {"check_same_thread": False}

            _engine = create_async_engine(
                settings.DATABASE_URL,
                echo=False,
                future=True,
                connect_args=connect_args,
            )

        except Exception as exc:
            logger.warning(
                "Database engine initialization failed: %s",
                exc,
            )
            return None

    return _engine


def get_session_maker() -> Optional[async_sessionmaker[AsyncSession]]:
    global _session_maker

    if _session_maker is None:
        engine = get_engine()

        if engine:
            _session_maker = async_sessionmaker(
                bind=engine,
                class_=AsyncSession,
                expire_on_commit=False,
            )

    return _session_maker


async def _migrate_sqlite_attacker_profiles(
    engine: AsyncEngine,
) -> None:
    """Rebuild SQLite profiles and remove legacy placeholder profiles."""

    from app.models.attacker_behavior import AttackerBehaviorProfile

    table_name = "attacker_behavior_profiles"

    async with engine.begin() as conn:
        table_check = await conn.execute(
            text(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name = :table_name
                """
            ),
            {"table_name": table_name},
        )

        if table_check.scalar_one_or_none() is None:
            return

        result = await conn.execute(
            text(f"PRAGMA table_info({table_name})")
        )
        old_columns = {row[1] for row in result.fetchall()}

        index_result = await conn.execute(
            text(f"PRAGMA index_list({table_name})")
        )

        has_old_unique_constraint = False

        for index in index_result.fetchall():
            index_name = index[1]
            is_unique = index[2]

            if not is_unique:
                continue

            safe_index_name = index_name.replace('"', '""')

            index_columns_result = await conn.execute(
                text(f'PRAGMA index_info("{safe_index_name}")')
            )

            index_columns = [
                row[2]
                for row in index_columns_result.fetchall()
            ]

            if index_columns == ["source_ip"]:
                has_old_unique_constraint = True
                break

        needs_rebuild = (
            "decoy_id" not in old_columns
            or has_old_unique_constraint
        )

        if not needs_rebuild:
            result = await conn.execute(
                text(
                    """
                    DELETE FROM attacker_behavior_profiles
                    WHERE decoy_id = 'legacy-mixed'
                       OR decoy_id IS NULL
                       OR decoy_id = ''
                    """
                )
            )

            logger.info(
                "SQLite legacy profiles removed: %s",
                result.rowcount,
            )
            return

        logger.warning(
            "Rebuilding SQLite attacker profile table "
            "for per-decoy profiles."
        )

        old_rows_result = await conn.execute(
            text(f"SELECT * FROM {table_name}")
        )
        old_rows = [
            dict(row)
            for row in old_rows_result.mappings().all()
        ]

        await conn.execute(
            text(f"DROP TABLE {table_name}")
        )

        await conn.run_sync(
            lambda sync_conn: AttackerBehaviorProfile.__table__.create(
                sync_conn,
                checkfirst=False,
            )
        )

        new_columns_result = await conn.execute(
            text(f"PRAGMA table_info({table_name})")
        )
        new_columns = [
            row[1]
            for row in new_columns_result.fetchall()
        ]

        if old_rows:
            insert_columns = [
                column
                for column in new_columns
                if column in old_columns
            ]

            if "decoy_id" in insert_columns:
                valid_rows = [
                    row for row in old_rows
                    if row.get("decoy_id")
                    and row["decoy_id"] != "legacy-mixed"
                ]

                if valid_rows:
                    quoted_columns = ", ".join(
                        f'"{column}"' for column in insert_columns
                    )
                    placeholders = ", ".join(
                        f":{column}" for column in insert_columns
                    )

                    insert_statement = text(
                        f"""
                        INSERT INTO {table_name}
                        ({quoted_columns})
                        VALUES ({placeholders})
                        """
                    )

                    restored_rows = [
                        {
                            column: row[column]
                            for column in insert_columns
                        }
                        for row in valid_rows
                    ]

                    await conn.execute(
                        insert_statement,
                        restored_rows,
                    )

                skipped = len(old_rows) - len(valid_rows)

            else:
                skipped = len(old_rows)

            logger.info(
                "SQLite migration preserved valid profiles and "
                "skipped %s profiles without a valid decoy ID.",
                skipped,
            )


async def _migrate_postgresql_attacker_profiles(
    engine: AsyncEngine,
) -> None:
    """Migrate PostgreSQL to per-decoy attacker profiles."""

    async with engine.begin() as conn:
        await conn.execute(
            text(
                """
                ALTER TABLE attacker_behavior_profiles
                ADD COLUMN IF NOT EXISTS decoy_id VARCHAR(128)
                NOT NULL DEFAULT 'legacy-mixed'
                """
            )
        )

        # Remove the default so new profiles must provide a real decoy ID.
        await conn.execute(
            text(
                """
                ALTER TABLE attacker_behavior_profiles
                ALTER COLUMN decoy_id DROP DEFAULT
                """
            )
        )

        # Remove old placeholder profiles.
        result = await conn.execute(
            text(
                """
                DELETE FROM attacker_behavior_profiles
                WHERE decoy_id = 'legacy-mixed'
                   OR decoy_id IS NULL
                   OR decoy_id = ''
                """
            )
        )

        logger.info(
            "PostgreSQL legacy profiles removed: %s",
            result.rowcount,
        )

        await conn.execute(
            text(
                """
                ALTER TABLE attacker_behavior_profiles
                DROP CONSTRAINT IF EXISTS
                attacker_behavior_profiles_source_ip_key
                """
            )
        )

        await conn.execute(
            text(
                """
                DROP INDEX IF EXISTS
                ix_attacker_behavior_profiles_source_ip
                """
            )
        )

        await conn.execute(
            text(
                """
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1
                        FROM pg_constraint
                        WHERE conname = 'uq_attacker_profile_ip_decoy'
                          AND conrelid =
                              'attacker_behavior_profiles'::regclass
                    ) THEN
                        ALTER TABLE attacker_behavior_profiles
                        ADD CONSTRAINT uq_attacker_profile_ip_decoy
                        UNIQUE (source_ip, decoy_id);
                    END IF;
                END
                $$;
                """
            )
        )

        logger.info(
            "PostgreSQL per-decoy attacker profile migration completed."
        )


async def _migrate_attacker_profiles(
    engine: AsyncEngine,
) -> None:
    """Run database-specific attacker profile migrations."""

    if engine.dialect.name == "sqlite":
        await _migrate_sqlite_attacker_profiles(engine)

    elif engine.dialect.name == "postgresql":
        await _migrate_postgresql_attacker_profiles(engine)


async def init_db() -> None:
    engine = get_engine()

    if engine:
        from app.models.attacker_behavior import AttackerBehaviorProfile
        from app.models.decoy_interaction import DecoyInteraction

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        await _migrate_attacker_profiles(engine)

        logger.info(
            "Database tables initialized and migrations checked."
        )


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    session_maker = get_session_maker()

    if session_maker is None:
        raise RuntimeError(
            "Database engine is not initialized."
        )

    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
