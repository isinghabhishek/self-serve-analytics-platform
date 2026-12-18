-- Silver layer staging model for marketing orders
-- Sources: bronze.crm_db_orders
-- Deduplicates on order_id using ROW_NUMBER() window function

with source as (
    select * from {{ source('bronze', 'crm_db_orders') }}
),

-- Deduplicate on order_id, keeping the most recent record
deduplicated as (
    select *,
        row_number() over (
            partition by order_id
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
        cast(order_id as varchar) as order_id,
        cast(customer_id as varchar) as customer_id,
        cast(order_date as date) as order_date,
        cast(coalesce(revenue_usd, '0') as numeric(12, 2)) as revenue_usd,
        cast(coalesce(status, 'unknown') as varchar) as status,
        cast(_ingestion_date as date) as _ingestion_date,
        cast(_source_name as varchar) as _source_name,
        cast(_ingested_at as timestamp) as _ingested_at
    from filtered
)

select * from final