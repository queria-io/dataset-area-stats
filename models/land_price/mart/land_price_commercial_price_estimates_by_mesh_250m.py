"""商業地の 1㎡ あたりの価格の推計値。1 行が 250m メッシュ 1 つ (推計のしかたは estimates/commercial_price.py)"""

from estimates.commercial_price import estimate


def model(dbt, session):
    dbt.config(materialized="table")
    return estimate(
        points=dbt.ref("int_land_price_point").df(),
        meshes=dbt.ref("int_commercial_mesh_250m").df(),
        cells=dbt.ref("int_mesh_250m").df(),
        stations=dbt.ref("int_station").df(),
    )
