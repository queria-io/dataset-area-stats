{# 取引の地区 (大字・町) ごとの代表点。取引は位置を地区までしか持たないので、地区の中で人口の一番多い 250m メッシュの中心を
   地区の場所とみなす。中心が入るメッシュに人口が無い地区は、一番広い小地域の重心。
   同じ名前の大字・町が市区町村に複数あるときは、どちらの取引か決められないので使わない。
   用途地域と容積率は、代表点が入る区域のもの (重なるときは容積率の高いほう) #}

with district_area as (
    select distinct city_code, district_name, key_code
    from {{ ref('stg_japan_address_code_trade_district_small_area') }}
    where town_code is not null and larger_section_town_count = 1
),

area as (
    select d.city_code, d.district_name, s.geometry
    from district_area d
    join {{ ref('stg_e_stat_small_area') }} s using (key_code)
    where s.geometry is not null
),

-- メッシュコード (10 桁) を、南と西から数えたメッシュの番号に戻す (macros/mesh_250m_code.sql の逆)
mesh_index as (
    select
        population,
        mesh_code,
        left(mesh_code, 2)::bigint * 320 + substr(mesh_code, 5, 1)::bigint * 40 + substr(mesh_code, 7, 1)::bigint * 4
            + (substr(mesh_code, 9, 1)::bigint - 1) // 2 * 2 + (substr(mesh_code, 10, 1)::bigint - 1) // 2 as row_index,
        (substr(mesh_code, 3, 2)::bigint + 100) * 320 + substr(mesh_code, 6, 1)::bigint * 40 + substr(mesh_code, 8, 1)::bigint * 4
            + (substr(mesh_code, 9, 1)::bigint - 1) % 2 * 2 + (substr(mesh_code, 10, 1)::bigint - 1) % 2 as column_index
    from {{ ref('int_mesh_250m') }}
    where population > 0
),

mesh as (
    select mesh_code, population, (row_index + 0.5) / 480 as latitude, (column_index + 0.5) / 320 as longitude
    from mesh_index
),

populated as (
    select
        a.city_code,
        a.district_name,
        arg_max(m.latitude, (m.population, m.mesh_code)) as latitude,
        arg_max(m.longitude, (m.population, m.mesh_code)) as longitude
    from area a
    join mesh m on st_contains(a.geometry, st_point(m.longitude, m.latitude))
    group by a.city_code, a.district_name
),

widest as (
    select
        city_code,
        district_name,
        arg_max(st_y(st_centroid(geometry)), st_area(geometry)) as latitude,
        arg_max(st_x(st_centroid(geometry)), st_area(geometry)) as longitude
    from area
    group by city_code, district_name
),

site as (
    select
        w.city_code,
        w.district_name,
        coalesce(p.latitude, w.latitude) as latitude,
        coalesce(p.longitude, w.longitude) as longitude
    from widest w
    left join populated p using (city_code, district_name)
),

zone as (
    select
        s.city_code,
        s.district_name,
        arg_max(z.use_district_code, z.floor_area_ratio) as use_district_code,
        max(z.floor_area_ratio) as floor_area_ratio
    from site s
    join {{ ref('stg_reinfolib_use_district') }} z on st_intersects(z.geom, st_point(s.longitude, s.latitude))
    group by all
)

select s.city_code, s.district_name, s.latitude, s.longitude, z.use_district_code, z.floor_area_ratio
from site s
left join zone z using (city_code, district_name)
order by s.city_code, s.district_name
