import aiosqlite


def _row_to_giveaway(row):
    return {
        "message_id": row[0],
        "channel_id": row[1],
        "prize": row[2],
        "winners_count": row[3],
        "end_timestamp": row[4],
        "is_active": row[5],
    }


async def init_db(db_path):
    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS giveaways (
                message_id INTEGER PRIMARY KEY,
                channel_id INTEGER NOT NULL,
                prize TEXT NOT NULL,
                winners_count INTEGER NOT NULL,
                end_timestamp INTEGER NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS giveaway_participants (
                message_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                PRIMARY KEY (message_id, user_id)
            )
            """
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_giveaways_end ON giveaways (end_timestamp)"
        )
        await conn.commit()


async def create_giveaway(db_path, message_id, channel_id, prize, winners_count, end_timestamp):
    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            """
            INSERT INTO giveaways (message_id, channel_id, prize, winners_count, end_timestamp, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (message_id, channel_id, prize, winners_count, end_timestamp),
        )
        await conn.commit()


async def add_participant(db_path, message_id, user_id):
    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            "INSERT OR IGNORE INTO giveaway_participants (message_id, user_id) VALUES (?, ?)",
            (message_id, user_id),
        )
        await conn.commit()
        return conn.total_changes > 0


async def list_participants(db_path, message_id):
    async with aiosqlite.connect(db_path) as conn:
        async with conn.execute(
            "SELECT user_id FROM giveaway_participants WHERE message_id = ?",
            (message_id,),
        ) as cursor:
            rows = await cursor.fetchall()
    return [row[0] for row in rows]


async def get_due_giveaways(db_path, now_ts):
    async with aiosqlite.connect(db_path) as conn:
        async with conn.execute(
            """
            SELECT message_id, channel_id, prize, winners_count, end_timestamp, is_active
            FROM giveaways
            WHERE is_active = 1 AND end_timestamp <= ?
            """,
            (now_ts,),
        ) as cursor:
            rows = await cursor.fetchall()
    return [_row_to_giveaway(row) for row in rows]


async def close_giveaway(db_path, message_id):
    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            "UPDATE giveaways SET is_active = 0 WHERE message_id = ?",
            (message_id,),
        )
        await conn.commit()


async def is_giveaway_active(db_path, message_id):
    async with aiosqlite.connect(db_path) as conn:
        async with conn.execute(
            "SELECT is_active FROM giveaways WHERE message_id = ?",
            (message_id,),
        ) as cursor:
            row = await cursor.fetchone()
    return bool(row and row[0] == 1)
