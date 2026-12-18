-- Silver layer staging model for finance campaigns
-- Sources: bronze.finance_csv_campaigns
-- Deduplicates on campaign_id using ROW_NUMBER() window function

with source as (
    select * from {{ source('bronze', 'finance_csv_campaigns') }}
),

-- Deduplicate on campaign_id, keeping the most recent record
deduplicated as (
    select *,
        row_number() over (
            partition by campaign_id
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
        cast(campaign_id as varchar) as campaign_id,
        cast(name as varchar) as name,
        cast(channel as varchar) as channel,
        cast(start_date as date) as start_date,
        cast(_ingestion_date as date) as _ingestion_date,
        cast(_source_name as varchar) as _source_name,
        cast(_ingested_at as timestamp) as _ingested_at
    from filtered
)

select * from final