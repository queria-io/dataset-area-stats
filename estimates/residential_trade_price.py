"""住宅地の更地の取引の 1㎡ あたりの単価を、取引の地区 (大字・町) ごとに見積もる。

取引は位置を地区までしか持たないので、地区の代表点の手がかり (近くの地価公示・地価調査の地点の価格、用途地域、人口、店舗の数、駅) と、
前の 8 四半期のまわりの地区とその地区の取引の中央値から、次の 8 四半期の取引の単価を当てるモデル (LightGBM) を学習する。
土地の広さや前の道路の幅は使わないので、値はその地区でよく売買される土地の単価の目安になる。
値の幅は、8 四半期前までの取引で学習して直近の 8 四半期を当てたときの、地区の取引の中央値と推計値の比から決める。
"""

import logging

import lightgbm as lgb
import numpy as np
import pandas as pd

from estimates.commercial_price import PARAMS, nearby_prices, place_features, price_features

WINDOW = 8
# 精度を確かめる地区の、当てる期間の取引の数
MIN_TRADES = 5
# 値の幅を分けて決める、前の期間のその地区の取引の数の区切り
TRADE_COUNT_BINS = [1, 5]
ROUNDS = 700
TRADE_PARAMS = {**PARAMS, "objective": "l1", "learning_rate": 0.08}

log = logging.getLogger(__name__)


def window(trades, end):
    """end の四半期までの WINDOW 四半期の取引"""
    return trades[(trades.period > end - WINDOW) & (trades.period <= end)]


def trade_features(sites, pool):
    """まわりの地区の取引の中央値と、その地区自身の取引の中央値・件数"""
    by = pool.groupby("district").log_price
    own = pd.DataFrame({"own": by.median(), "own_count": by.size()})
    around = nearby_prices(sites, sites.join(np.exp(own.own).rename("price"), how="inner"), "trade")
    return around.join(own).fillna({"own_count": 0})


def rows(features, trades):
    return features.loc[trades.district].set_axis(trades.index).assign(period=trades.period)


def fit(x, log_price):
    return lgb.train(TRADE_PARAMS, lgb.Dataset(x, log_price, categorical_feature=["use_district_code"]), num_boost_round=ROUNDS)


def learn(place, sites, trades, end):
    """end までの WINDOW 四半期の取引を、その前の WINDOW 四半期の取引から当てるモデル"""
    target = window(trades, end)
    return fit(rows(place.join(trade_features(sites, window(trades, end - WINDOW))), target), target.log_price)


def backtest(place, sites, trades, nearest_point):
    """直近の WINDOW 四半期を見ずに学習して、その取引の地区ごとの中央値を当てる"""
    end = trades.period.max()
    model = learn(place, sites, trades, end - WINDOW)
    features = trade_features(sites, window(trades, end - WINDOW))
    test = window(trades, end)
    predicted = pd.Series(model.predict(rows(place.join(features), test)[model.feature_name()]), index=test.index)
    by = test.assign(predicted=predicted).groupby("district")
    d = pd.DataFrame({"trades": by.size(), "actual": by.log_price.median(), "predicted": by.predicted.median()})
    d = d[d.trades >= MIN_TRADES].join(features[["own", "own_count"]]).join(nearest_point)
    # その地区の前の取引の中央値。取引が無い地区は、一番近い住宅地の地点の価格
    return d.assign(previous=d.own.fillna(d.nearest_point))


def limits(tested):
    """実際の取引の中央値 ÷ 推計値の 10% 点と 90% 点。前の期間のその地区の取引の数の区分ごと"""
    ratio = np.exp(tested.actual - tested.predicted)
    return ratio.groupby(np.digitize(tested.own_count, TRADE_COUNT_BINS)).quantile([0.1, 0.9]).unstack()


def accuracy(tested):
    """推計の誤差の中央値 (%) を、一番近い住宅地の地点の価格・その地区の前の取引の中央値と比べる"""
    def median_error(column, d=tested):
        return round(float(np.median(np.abs(np.exp(d[column] - d.actual) - 1))) * 100, 1)

    def errors(d):
        return {"districts": len(d), **{f"{c}_median_error_pct": median_error(c, d) for c in ("predicted", "nearest_point", "previous")}}

    return {**errors(tested), "by_previous_trade_count": {int(b): errors(d) for b, d in tested.groupby(np.digitize(tested.own_count, TRADE_COUNT_BINS))}}


def estimate(points, districts, trades, cells, stations):
    sites = districts.assign(district=districts.city_code + "/" + districts.district_name).set_index("district")
    sites = sites.assign(place=np.arange(len(sites)))
    trades = trades.assign(district=trades.city_code + "/" + trades.district_name, log_price=np.log(trades.unit_price))
    trades = trades[trades.district.isin(sites.index)].reset_index(drop=True)
    sites = sites[sites.index.isin(trades.district)]

    located = sites.drop(columns="place")
    place = place_features(located, cells, stations).join(price_features(located, points))
    residential = nearby_prices(located, points[points.use_category == "住宅地"], "point")
    nearest_point = residential.point_nearest.rename("nearest_point")

    tested = backtest(place, sites, trades, nearest_point)
    log.info("直近の %d 四半期を隠して当てた精度: %s", WINDOW, accuracy(tested))

    end = trades.period.max()
    model = learn(place, sites, trades, end)
    features = trade_features(sites, window(trades, end))
    price = np.exp(model.predict(place.join(features).assign(period=end)[model.feature_name()]))
    low, high = limits(tested).loc[np.digitize(features.own_count, TRADE_COUNT_BINS)].values.T

    def yen(values):
        """上から 3 桁に丸めた円"""
        unit = 10.0 ** (np.floor(np.log10(values)) - 2)
        return (np.round(values / unit) * unit).astype("int64")

    return pd.DataFrame({
        "city_code": sites.city_code.values,
        "district_name": sites.district_name.values,
        "year": int(end // 4),
        "quarter": int(end % 4 + 1),
        "estimated_price_yen_per_m2": yen(price),
        "estimated_price_low_yen_per_m2": yen(price * low),
        "estimated_price_high_yen_per_m2": yen(price * high),
        "recent_trade_count": features.own_count.astype("int64").values,
        "nearest_residential_point_distance_m": residential.point_nearest_m.round().astype("int64").values,
        "latitude": sites.latitude.round(6).values,
        "longitude": sites.longitude.round(6).values,
    })
