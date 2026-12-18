# Chess Analytics

A personal data engineering project exploring chess games from Chess.com and Lichess. The goal is to build a data pipeline that combines game data from multiple sources, standardizes it, and transforms it into structured datasets for chess performance analysis.

## Project Goals

- Collect and process chess game data from Chess.com and Lichess.
- Standardize differences between the two data sources.
- Store structured game records in PostgreSQL.
- Use dbt to transform raw data into analytics-ready models.
- Explore trends in player performance, opening strategies, and time controls.

## Planned Tech Stack

- **Python:** PGN parsing, data ingestion, and preprocessing.
- **PostgreSQL:** Structured data storage.
- **dbt:** Data transformation, modeling, and testing.
- **Git / GitHub:** Version control and project documentation.

## Planned Data Pipeline

1. **Data Ingestion:** Read PGN files from Chess.com and Lichess.
2. **Data Processing:** Parse game metadata and standardize fields across sources.
3. **Data Storage:** Load processed game records into PostgreSQL.
4. **Data Transformation:** Use dbt to create staging, intermediate, and analytical models.
5. **Analysis:** Explore chess trends using the resulting datasets.

## Planned Analytics

- Player performance and win rates.
- Opening popularity and performance.
- Performance across different rating ranges.
- Comparisons across time controls.
- Differences between Chess.com and Lichess game data.

## Project Structure

```text
chess-analytics/
├── data/
│   └── raw/
│       ├── chess_com/
│       └── lichess/
├── ingestion/
├── chess_analytics/
│   └── models/
├── tests/
├── .gitignore
└── README.md
```

## Current Status

- [ ] Inspect Chess.com and Lichess PGN datasets.
- [ ] Develop Python scripts to parse and standardize game data.
- [ ] Set up PostgreSQL database and load game records.
- [ ] Build dbt staging and intermediate models.
- [ ] Develop analytical marts and data quality tests.
- [ ] Explore and document analytical findings.

