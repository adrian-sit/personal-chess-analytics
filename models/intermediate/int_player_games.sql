WITH games AS (
    SELECT *
    FROM {{ ref('stg_games') }}
),

white_games AS (
    SELECT
        game_record_id,
        site,
        played_at,
        'White' AS player_color,

        white_player AS player,
        black_player AS opponent,

        white_elo AS player_rating,
        black_elo AS opponent_rating,

        CASE
            WHEN result = '1-0' THEN 'Win'
            WHEN result = '0-1' THEN 'Loss'
            WHEN result = '1/2-1/2' THEN 'Draw'
            ELSE 'Unknown'
        END AS outcome,

        eco,
        opening,
        time_control

    FROM games
),

black_games AS (
    SELECT
        game_record_id,
        site,
        played_at,
        'Black' AS player_color,

        black_player AS player,
        white_player AS opponent,

        black_elo AS player_rating,
        white_elo AS opponent_rating,

        CASE
            WHEN result = '0-1' THEN 'Win'
            WHEN result = '1-0' THEN 'Loss'
            WHEN result = '1/2-1/2' THEN 'Draw'
            ELSE 'Unknown'
        END AS outcome,

        eco,
        opening,
        time_control

    FROM games
)

SELECT * FROM white_games

UNION ALL

SELECT * FROM black_games