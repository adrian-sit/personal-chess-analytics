
WITH games AS (
    SELECT
        site,
        played_at,
        time_control,
        white_elo,
        black_elo
    FROM {{ ref('stg_games') }}
),

platform_stats AS (
    SELECT
        site,

        COUNT(*) AS total_games,

        COUNT(DISTINCT played_at) AS distinct_game_dates,

        ROUND(AVG(
            (COALESCE(white_elo, 0) + COALESCE(black_elo, 0))
            / NULLIF(
                (CASE WHEN white_elo IS NOT NULL THEN 1 ELSE 0 END)
                + (CASE WHEN black_elo IS NOT NULL THEN 1 ELSE 0 END),
                0
            )
        ), 0) AS average_player_rating,

        COUNT(*) FILTER (
            WHERE white_elo IS NOT NULL OR black_elo IS NOT NULL
        ) AS games_with_ratings,

        ROUND(AVG(white_elo), 0) AS average_white_rating,
        ROUND(AVG(black_elo), 0) AS average_black_rating

    FROM games
    GROUP BY site
)

SELECT *
FROM platform_stats
