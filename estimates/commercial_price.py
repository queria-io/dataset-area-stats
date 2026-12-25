"""地価公示・地価調査の地点から、商業地の 1㎡ あたりの価格を 250m メッシュごとに見積もる。

近くの地点の価格・用途地域・人口・店舗の数・駅から価格を当てるモデル (LightGBM) を、すべての用途の地点で学習する。
値の幅は、地点を 5 組に分けて 1 組ずつ隠して当てたときの、実際の価格と推計値の比から決める。
"""

import logging
from concurrent.futures import ThreadPoolExecutor

import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.spatial import KDTree

EARTH_M = 6_371_000
USES = ("住宅地", "商業地")
COMMERCIAL = USES.index("商業地")
FOLDS = 5
# 値の幅を分けて決める、一番近い商業地の地点までの距離 (m) の区切り
DISTANCE_BINS = [250, 500, 1000, 2000]
# 精度を分けて確かめる、地点の価格 (円/㎡) の区切り
PRICE_BINS = [100_000, 300_000, 1_000_000, 3_000_000]
ROUNDS = 1200
# スレッドの数で足し算の順が変わると値が変わるので、1 スレッドに固定する
PARAMS = dict(objective="l2", learning_rate=0.05, num_leaves=63, min_data_in_leaf=20, feature_fraction=0.8,
              bagging_fraction=0.8, bagging_freq=1, seed=0, verbose=-1, num_threads=1, deterministic=True, force_row_wise=True)

log = logging.getLogger(__name__)


def unit_vectors(df):
    lat, lon = np.radians(df.latitude.values), np.radians(df.longitude.values)
    return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def nearest(q, pool, k):
    """q の各行から近い k 件までの距離 (m) と、pool での位置。近い順"""
    chord, i = KDTree(unit_vectors(pool)).query(unit_vectors(q), k=k)
    return 2 * EARTH_M * np.arcsin(chord / 2), i


def grid_key(latitude, longitude):
    """250m メッシュの通し番号。緯度 1/480 度、経度 1/320 度ごと"""
    return np.floor(latitude * 480).astype(np.int64) * 100_000 + np.floor(longitude * 320).astype(np.int64)


def key_of_code(code):
    """4 分の 1 地域メッシュのコード (10 桁) から grid_key と同じ番号を求める"""
    d = np.array([list(c) for c in code], dtype=np.int64)
    row = (d[:, 0] * 10 + d[:, 1]) * 320 + d[:, 4] * 40 + d[:, 6] * 4 + (d[:, 8] - 1) // 2 * 2 + (d[:, 9] - 1) // 2
    column = (d[:, 2] * 10 + d[:, 3] + 100) * 320 + d[:, 5] * 40 + d[:, 7] * 4 + (d[:, 8] - 1) % 2 * 2 + (d[:, 9] - 1) % 2
    return row * 100_000 + column


def mesh_features(q, cells):
    """q が入るメッシュの人口や店舗・施設の数と、まわり 5×5・13×13 メッシュの合計"""
    cells = cells.set_index(key_of_code(cells.mesh_code)).drop(columns="mesh_code").astype(float)
    key = grid_key(q.latitude.values, q.longitude.values)
    counts = cells[["population", "facility_count", "food_count"]].fillna(0)

    def around(r):
        steps = range(-r, r + 1)
        total = sum(counts.reindex(key + dy * 100_000 + dx, fill_value=0).values for dy in steps for dx in steps)
        return pd.DataFrame(total, index=q.index, columns=[f"{c}_r{r}" for c in counts])

    return pd.concat([cells.reindex(key).set_axis(q.index), around(2), around(6)], axis=1)


def station_features(q, stations):
    d, i = nearest(q, stations, 10)
    n = np.nan_to_num(stations.passenger_count.values.astype(float))[i]
    return pd.DataFrame({
        "station_m": d[:, 0],
        "station_passengers": np.log1p(n[:, 0]),
        "station_access": np.log1p((n * np.exp(-d / 800)).sum(1)),
        "station_max_3km": np.log1p(np.where(d < 3000, n, 0).max(1)),
    }, index=q.index)


def nearby_prices(q, pool, prefix, k=8):
    """近くの k 地点の価格。q に place があれば、同じ場所の地点 (自分と、地価調査との共通地点) は使わない"""
    d, i = nearest(q, pool, k + 6)
    if "place" in q:
        d = np.where(pool.place.values[i] == q.place.values[:, None], np.inf, d)
        o = np.argsort(d, axis=1, kind="stable")
        d, i = np.take_along_axis(d, o, 1), np.take_along_axis(i, o, 1)
    d, price = d[:, :k], np.log(pool.price.values)[i[:, :k]]
    w = 1 / np.maximum(d, 50) ** 2
    return pd.DataFrame({
        f"{prefix}_nearest": price[:, 0],
        f"{prefix}_nearest_m": d[:, 0],
        f"{prefix}_idw": (w * price).sum(1) / w.sum(1),
        f"{prefix}_sd": price.std(1),
        f"{prefix}_kth_m": d[:, -1],
    }, index=q.index)


def price_features(q, pool):
    by_use = [nearby_prices(q, pool[pool.use_category == u], f"use{k}") for k, u in enumerate(USES)]
    return pd.concat([nearby_prices(q, pool, "all"), *by_use], axis=1)


def place_features(q, cells, stations):
    """場所だけで決まる手がかり。地点にもメッシュにも同じように付ける"""
    own = q[["latitude", "longitude", "use_district_code", "floor_area_ratio"]].astype(float)
    return pd.concat([mesh_features(q, cells), station_features(q, stations), own], axis=1)


def fit(x, log_price):
    return lgb.train(PARAMS, lgb.Dataset(x, log_price, categorical_feature=["use", "use_district_code"]), num_boost_round=ROUNDS)


def hide_and_predict(points, x):
    """地点を場所ごとに 5 組に分け、1 組ずつ隠して当てた値と、見えている一番近い商業地の地点までの距離"""
    truth = np.log(points.price.values)
    folds = np.random.default_rng(0).integers(0, FOLDS, points.place.max() + 1)[points.place.values]

    def one(k):
        hidden = folds == k
        pool = points[~hidden]
        near = price_features(points[hidden], pool)
        model = fit(x[~hidden].join(price_features(pool, pool)), truth[~hidden])
        return pd.DataFrame({"fold": k, "predicted": model.predict(x[hidden].join(near)), "log_price": truth[hidden],
                             "nearest": near[f"use{COMMERCIAL}_nearest"], "distance_m": near[f"use{COMMERCIAL}_nearest_m"]},
                            index=points.index[hidden])

    with ThreadPoolExecutor(4) as pool:
        return pd.concat(pool.map(one, range(FOLDS))).sort_index()


def limits(hidden):
    """実際の価格 ÷ 推計値の 10% 点と 90% 点。距離の区分ごと"""
    ratio = np.exp(hidden.log_price - hidden.predicted)
    return ratio.groupby(np.digitize(hidden.distance_m, DISTANCE_BINS)).quantile([0.1, 0.9]).unstack()


def accuracy(hidden):
    """推計の誤差の中央値 (%) などを、最寄りの商業地の地点の価格をそのまま使ったときと比べる"""
    def median_error(column, rows=hidden):
        return round(float(np.median(np.abs(np.exp(rows[column] - rows.log_price) - 1))) * 100, 1)

    # 幅の当たり具合は、4 組で決めた幅を残りの 1 組に当てて数える
    def inside(k):
        rows = hidden[hidden.fold == k]
        low, high = limits(hidden[hidden.fold != k]).loc[np.digitize(rows.distance_m, DISTANCE_BINS)].values.T
        return pd.Series(np.exp(rows.log_price - rows.predicted)).between(low, high)

    def by(bins):
        """区分ごとの地点の数、誤差の中央値、推計値 ÷ 実際の価格の中央値、幅に入る割合 (%)"""
        return {int(b): (len(rows), median_error("predicted", rows),
                         round(float(np.exp(np.median(rows.predicted - rows.log_price))), 2),
                         round(float(covered[rows.index].mean()) * 100, 1))
                for b, rows in hidden.groupby(bins)}

    covered = pd.concat(map(inside, range(FOLDS)))
    return {
        "points": len(hidden),
        "median_error_pct": median_error("predicted"),
        "nearest_point_median_error_pct": median_error("nearest"),
        "by_distance": by(np.digitize(hidden.distance_m, DISTANCE_BINS)),
        "by_price": by(np.digitize(np.exp(hidden.log_price), PRICE_BINS)),
        "range_coverage_pct": round(float(covered.mean()) * 100, 1),
    }


def estimate(points, meshes, cells, stations):
    # 地価公示と地価調査の共通地点は、2 つの行で座標が少しずれることがある。約 60m のます目で同じ場所とみなす
    place = np.round(points.latitude * 2000) * 1_000_000 + np.round(points.longitude * 1600)
    points = points.assign(place=pd.factorize(place)[0])
    use = points.use_category.map({u: k for k, u in enumerate(USES)}).fillna(len(USES))
    x = place_features(points, cells, stations).assign(use=use)

    # 採点は地価公示の商業地、幅を決めるのは地価調査も入れた商業地
    hidden = hide_and_predict(points, x)[(points.use_category == USES[COMMERCIAL]).values]
    log.info("地点を隠して当てた精度: %s", accuracy(hidden[(points.land_price_type[hidden.index] == 0).values]))

    model = fit(x.join(price_features(points, points)), np.log(points.price.values))
    near = price_features(meshes, points)
    xm = place_features(meshes, cells, stations).assign(use=float(COMMERCIAL)).join(near)
    price = np.exp(model.predict(xm[model.feature_name()]))
    distance = near[f"use{COMMERCIAL}_nearest_m"]
    low, high = limits(hidden).loc[np.digitize(distance, DISTANCE_BINS)].values.T

    def yen(values):
        """上から 3 桁に丸めた円"""
        unit = 10.0 ** (np.floor(np.log10(values)) - 2)
        return (np.round(values / unit) * unit).astype("int64")

    return pd.DataFrame({
        "mesh_code": meshes.mesh_code,
        "prefecture_code": meshes.city_code.str[:2],
        "city_code": meshes.city_code,
        "year": int(points.year.max()),
        "estimated_price_yen_per_m2": yen(price),
        "estimated_price_low_yen_per_m2": yen(price * low),
        "estimated_price_high_yen_per_m2": yen(price * high),
        "nearest_commercial_point_distance_m": distance.round().astype("int64"),
        "latitude": meshes.latitude.round(6),
        "longitude": meshes.longitude.round(6),
    })
