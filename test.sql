COPY (
    SELECT 
        subs.subject_id AS id,
        subs.subject_name AS name,
        -- subs.target_hrs_per_day AS daily_target_hrs,
        logs.date,
        logs.topic_studied,
        logs.concept_still_unclear AS review,
        ROUND(logs.mins_spent / 60.0, 1) AS hrs_decimal
    FROM
        read_csv_auto('subjects.csv') AS subs
    LEFT JOIN read_csv_auto('daily_log.csv') AS logs
        ON subs.subject_id = logs.subject_id
) TO 'clean_log.json' (ARRAY true);
