{# 250m メッシュの人口・世帯数・65 歳以上の割合 (国勢調査) と、店舗・施設の数。人口も店舗・施設も無いメッシュの行は無い。
   割合は、秘匿のメッシュと人口の無いメッシュでは NULL。店舗・施設は閉店と、営業許可の台帳に載っていない飲食店を除く #}

with census as (
    select
        mesh_code,
        max(value) filter (where item_code = '0010') as population,
        max(value) filter (where item_code = '0340') as households,
        max(value) filter (where item_code = '0190' and suppression <> '秘匿')
            / nullif(max(value) filter (where item_code = '0010'), 0) as aged_65_over_rate
    from {{ ref('stg_e_stat_population_mesh_250m') }}
    where item_code in ('0010', '0190', '0340')
    group by mesh_code
),

place as (
    select floor(latitude * 480)::bigint as row_index, floor(longitude * 320)::bigint as column_index, industry_code
    from {{ ref('stg_poi_place') }}
    where status <> 'closed'
        and not coalesce(registry_unlisted, false)
        and latitude between 20 and 46
        and longitude between 122 and 154
),

facility as (
    select
        {{ mesh_250m_code('row_index', 'column_index') }} as mesh_code,
        count(*) as facility_count,
        -- 飲食店 (76) と持ち帰り・配達の飲食 (77)
        count(*) filter (where industry_code in ('76', '77')) as food_count
    from place
    group by all
)

select mesh_code, population, households, aged_65_over_rate, facility_count, food_count
from census
full join facility using (mesh_code)
order by mesh_code
