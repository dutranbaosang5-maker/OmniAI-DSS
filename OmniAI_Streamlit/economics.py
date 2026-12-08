"""M8/N6 – mã lõi trích từ KLTN_Omnichannel_OSEMN_Final.ipynb."""
import numpy as np
import pandas as pd

# S1–S3 giữ giả định cũ. S4: tỷ lệ mua có điều kiện trên khách chưa mua.
BASE=dict(price=300000,cogs=160000,variable=20000,fixed=1000000,fee=.04,gift=0,returns=0,visits=10000)
POLICIES={'S1 Không ưu đãi':[(.012,0),(.016,0)],'S2 Cố định 8%':[(.016,.08),(.020,.08)],'S3 Linh hoạt':[(.014,.04),(.023,.12)],'S4 Giảm dần':[(.008,.12),(.006,.08),(.004,.04),(.001,0)]}
def simulate(policy,p=BASE,m=1,d=0):
    rows=[]; remaining=p['visits']; seq=policy.startswith('S4')
    periods=['0–5 phút','5–15 phút','15–30 phút','30–60 phút'] if seq else ['Thấp điểm','Cao điểm']
    for period,(hazard,disc) in zip(periods,POLICIES[policy]):
        exposure=remaining if seq else p['visits']/2; h=np.clip(hazard*m,0,1); dis=np.clip(disc+d if disc>0 else 0,0,1); orders=exposure*h
        if seq: remaining-=orders
        net=p['price']*(1-dis); retained=orders*(1-p['returns']); revenue=retained*net
        contribution=revenue-retained*p['cogs']-orders*(net*p['fee']+p['variable']+(p['gift'] if dis>0 else 0))
        rows.append(dict(strategy=policy,period=period,eligible=exposure,conversion=h,discount=dis,orders=orders,retained=retained,revenue=revenue,contribution=contribution,remaining=remaining if seq else np.nan))
    return pd.DataFrame(rows)
def evaluate(p=BASE,m=1,d=0):
    detail=pd.concat([simulate(a,p,m,d) for a in POLICIES],ignore_index=True); summary=detail.groupby('strategy',sort=False)[['orders','retained','revenue','contribution']].sum(); summary['profit']=summary.contribution-p['fixed']; summary['profit_per_visit']=summary.profit/p['visits']; summary['conversion']=summary.orders/p['visits']; return detail,summary
def optimize(p=BASE,min_orders=0,budget=float('inf'),m=1,d=0):
    detail,t=evaluate(p,m,d); t['discount_budget']=(detail.orders*(detail.discount*p['price']+(detail.discount>0)*p['gift'])).groupby(detail.strategy).sum(); t['feasible']=(t.orders>=min_orders)&(t.discount_budget<=budget)&(t.profit>=0); f=t[t.feasible]; return t,None if f.empty else f.profit.idxmax()

# RQ7 mở rộng: kiểm thử ràng buộc bằng công thức nghiên cứu, không gán kết quả sẵn.
# Dung sai rất nhỏ cho số đơn / VND, không biến thiếu 1 đồng thành khả thi.
def decision_checked(p=BASE, min_orders=0, budget=10_000_000, m=1, d=0):
    if not 0 <= m <= 2 or p['visits'] <= 0 or min_orders < 0 or budget < 0:
        raise ValueError('Ngoài phạm vi mô phỏng hoặc ràng buộc không hợp lệ')
    detail, t = evaluate(p, m, d)
    t['discount_budget']=(detail.orders*(detail.discount*p['price']+(detail.discount>0)*p['gift'])).groupby(detail.strategy).sum()
    t['feasible']=(t.orders+1e-8>=min_orders)&(t.discount_budget<=budget+1e-6)&(t.profit>=-1e-6)
    f=t[t.feasible]
    return t, None if f.empty else f.profit.idxmax()

