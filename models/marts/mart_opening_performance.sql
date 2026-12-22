
WITH games AS (
    SELECT
        game_record_id,
        eco,
        opening,
        result
    FROM {{ ref('stg_games') }}
    WHERE eco IS NOT NULL
      AND opening IS NOT NULL
),

opening_stats AS (
    SELECT
        eco,
        opening,

        COUNT(*) AS games_played,

        COUNT(*) FILTER (WHERE result = '1-0') AS white_wins,
        COUNT(*) FILTER (WHERE result = '0-1') AS black_wins,
        COUNT(*) FILTER (WHERE result = '1/2-1/2') AS draws,
        COUNT(*) FILTER (
            WHERE result NOT IN ('1-0', '0-1', '1/2-1/2')
               OR result IS NULL
        ) AS unknown_results

    FROM games
    GROUP BY eco, opening
),

total_games AS (
    SELECT COUNT(*) AS total
    FROM games
)

SELECT
    o.eco,
    o.opening,

    o.games_played,

    ROUND(
        100.0 * o.games_played / NULLIF(t.total, 0),
        2
    ) AS popularity_pct,

    o.white_wins,
    o.black_wins,
    o.draws,
    o.unknown_results,

    o.games_played - o.unknown_results AS games_with_known_results,

    ROUND(
        100.0 * o.white_wins
        / NULLIF(o.games_played - o.unknown_results, 0),
        2
    ) AS white_win_rate,

    ROUND(
        100.0 * o.black_wins
        / NULLIF(o.games_played - o.unknown_results, 0),
        2
    ) AS black_win_rate,

    ROUND(
        100.0 * o.draws
        / NULLIF(o.games_played - o.unknown_results, 0),
        2
    ) AS draw_rate,

    ROUND(
        100.0 * (o.white_wins + o.draws * 0.5)
        / NULLIF(o.games_played - o.unknown_results, 0),
        2
    ) AS white_score_rate,

    ROUND(
        100.0 * (o.black_wins + o.draws * 0.5)
        / NULLIF(o.games_played - o.unknown_results, 0),
        2
    ) AS black_score_rate

FROM opening_stats o
CROSS JOIN total_games t
