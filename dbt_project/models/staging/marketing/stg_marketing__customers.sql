-- Silver layer staging model for marketing customers
-- Sources: bronze.marketing_csv_customers
-- Deduplicates on customer_id using ROW_NUMBER() window function

with source as (
    select * from {{ source('bronze', 'marketing_csv_customers') }}
),

-- Deduplicate on customer_id, keeping the most recent record
deduplicated as (
    select *,
        row_number() over (
            partition by customer_id
            order by _ingested_at desc
        ) as rn
    from source
),

filtered as (
    select * from deduplicated where rn = 1
),

-- Cast and coalesce columns
final as (
    select
        cast(customer_id as varchar) as customer_id,
        cast(first_seen_date as date) as first_seen_date,
        cast(coalesce(segment, 'unknown') as varchar) as segment,
        cast(_ingestion_date as date) as _ingestion_date,
        cast(_source_name as varchar) as _source_name,
        cast(_ingested_at as timestamp) as _ingested_at
    from filtered
)

select * from final