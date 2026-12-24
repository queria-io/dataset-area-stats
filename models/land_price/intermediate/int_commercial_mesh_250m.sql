{# 推計する 250m メッシュ。商業地域・近隣商業地域がメッシュの 5% 以上を占めるメッシュと、商業地の地点があるメッシュ。
   値はメッシュの中心で見積もるので、用途地域と容積率も中心が入る区域のもの (重なるときは容積率の高いほう)。
   row_index・column_index は南と西から数えたメッシュの番号 (緯度 1/480 度、経度 1/320 度ごと) #}

with zone as (
    select use_district_code, floor_area_ratio, unnest(st_dump(geom)).geom as geom
    from {{ ref('stg_reinfolib_use_district') }}
),

commercial_zone as (
    select
        st_makevalid(geom) as geom,
        unnest(range(floor(st_ymin(geom) * 480)::bigint, floor(st_ymax(geom) * 480)::bigint + 1)) as row_index
    from zone
    where use_district_code in (9, 10)
),

commercial_zone_cell as (
    select
        geom,
        row_index,
        unnest(range(floor(st_xmin(geom) * 320)::bigint, floor(st_xmax(geom) * 320)::bigint + 1)) as column_index
    from commercial_zone
),

in_commercial_zone as (
    select row_index, column_index
    from commercial_zone_cell
    group by all
    having sum(st_area(st_intersection(
        geom,
        st_makeenvelope(column_index / 320, row_index / 480, (column_index + 1) / 320, (row_index + 1) / 480)
    ))) >= 0.05 / (320 * 480)
),

cell as (
    select row_index, column_index from in_commercial_zone
    union
    select floor(latitude * 480)::bigint, floor(longitude * 320)::bigint
    from {{ ref('int_land_price_point') }}
    where use_category = '商業地'
),

mesh as (
    select
        {{ mesh_250m_code('row_index', 'column_index') }} as mesh_code,
        (row_index + 0.5) / 480 as latitude,
        (column_index + 0.5) / 320 as longitude,
        st_point((column_index + 0.5) / 320, (row_index + 0.5) / 480) as center,
        st_makeenvelope(column_index / 320, row_index / 480, (column_index + 1) / 320, (row_index + 1) / 480) as envelope
    from cell
),

mesh_zone as (
    select m.mesh_code, arg_max(z.use_district_code, z.floor_area_ratio) as use_district_code, max(z.floor_area_ratio) as floor_area_ratio
    from mesh m
    join zone z on st_intersects(z.geom, m.center)
    group by m.mesh_code
),

small_area as (
    select prefecture_code || city_code as city_code, geometry
    from {{ ref('stg_e_stat_small_area') }}
    where city_code is not null
),

-- 中心を含む町丁目の市区町村。中心が海や川に落ちるメッシュは、重なる町丁目のうち中心に一番近いもの
mesh_city as (
    select m.mesh_code, arg_min(s.city_code, (st_distance(s.geometry, m.center), s.city_code)) as city_code
    from mesh m
    join small_area s on st_intersects(s.geometry, m.envelope)
    group by m.mesh_code
)

select m.mesh_code, c.city_code, m.latitude, m.longitude, z.use_district_code, z.floor_area_ratio
from mesh m
left join mesh_zone z using (mesh_code)
left join mesh_city c using (mesh_code)
order by m.mesh_code
