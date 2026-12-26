"""住宅地の更地の取引の 1㎡ あたりの単価の推計値。1 行が町 (key_code の先頭 9 桁) 1 つ (推計のしかたは estimates/residential_trade_price.py)"""

from estimates.residential_trade_price import estimate


def model(dbt, session):
    dbt.config(materialized="table")
    districts = estimate(
        points=dbt.ref("int_land_price_point").df(),
        districts=dbt.ref("int_trade_district").df(),
        trades=dbt.ref("int_residential_trade").df(),
        cells=dbt.ref("int_mesh_250m").df(),
        stations=dbt.ref("int_station").df(),
    )
    # 推計は取引の地区 (大字・町) ごと。地区の町すべてに同じ値を入れる
    towns = dbt.ref("int_trade_district_town").df().merge(districts, on=["city_code", "district_name"])
    columns = ["town_code", "prefecture_code", *[c for c in towns.columns if c != "town_code"]]
    return towns.assign(prefecture_code=towns.city_code.str[:2])[columns].sort_values("town_code")
