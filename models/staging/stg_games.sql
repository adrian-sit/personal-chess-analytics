SELECT
    id AS game_record_id,

    game_data->>'source_file' AS source_file,

    game_data->'headers'->>'Event' AS event,
    game_data->'headers'->>'Site' AS site,
    game_data->'headers'->>'Date' AS played_at,

    game_data->'headers'->>'White' AS white_player,
    game_data->'headers'->>'Black' AS black_player,

    CASE
        WHEN game_data->'headers'->>'WhiteElo' ~ '^[0-9]+$'
        THEN (game_data->'headers'->>'WhiteElo')::INTEGER
        ELSE NULL
    END AS white_elo,

    CASE
        WHEN game_data->'headers'->>'BlackElo' ~ '^[0-9]+$'
        THEN (game_data->'headers'->>'BlackElo')::INTEGER
        ELSE NULL
    END AS black_elo,

    game_data->'headers'->>'Result' AS result,
    game_data->'headers'->>'TimeControl' AS time_control,
    game_data->'headers'->>'Termination' AS termination,

    game_data->'headers'->>'ECO' AS eco,
    game_data->'headers'->>'Opening' AS opening,

    game_data->'moves_san' AS moves_san,

    game_data->'parse_errors' AS parse_errors

FROM {{ source('chess', 'games') }}