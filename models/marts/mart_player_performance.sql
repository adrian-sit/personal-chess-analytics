WITH player_stats AS (
    SELECT
        player,

        COUNT(*) AS games_played,

        COUNT(*) FILTER (
            WHERE outcome = 'Win'
        ) AS wins,

        COUNT(*) FILTER (
            WHERE outcome = 'Loss'
        ) AS losses,

        COUNT(*) FILTER (
            WHERE outcome = 'Draw'
        ) AS draws,

        COUNT(*) FILTER (
            WHERE outcome = 'Unknown'
        ) AS unknown_results,

        ROUND(
            AVG(player_rating),
            0
        ) AS average_rating

    FROM {{ ref('int_player_games') }}

    GROUP BY player
)

SELECT
    *,

    ROUND(
        100.0 * wins / NULLIF(games_played, 0),
        2
    ) AS win_rate,

    ROUND(
        100.0 * (wins + draws * 0.5)
        / NULLIF(games_played - unknown_results, 0),
        2
    ) AS score_rate

FROM player_stats