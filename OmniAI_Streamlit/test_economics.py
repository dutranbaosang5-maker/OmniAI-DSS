"""Kiểm thử không cần Streamlit: python test_economics.py"""
import numpy as np
from economics import BASE, evaluate, decision_checked, simulate

def run():
    detail,t=evaluate(); checks={}
    checks['S1-S4: lợi nhuận cơ sở']=np.allclose(t.profit.values,[14120000,14292800,14199200,14798047.75],atol=.1,rtol=0)
    checks['S1-S4: số đơn cơ sở']=np.allclose(t.orders.values,[140,180,185,188.78295808])
    for title,budget,minimum,expected in [('10 triệu / 170',1e7,170,'S4'),('4,5 triệu / 170',4.5e6,170,'S2'),('10 triệu / 200',1e7,200,None),('Sát ngưỡng S2',4320000,180,'S2'),('Thiếu 1 đồng',4319999,180,None),('Không ngân sách',0,170,None),('Không ngân sách và không mục tiêu',0,0,'S1')]:
        _,w=decision_checked(BASE,minimum,budget); checks[title]=(w.split()[0] if w else None)==expected
    s4=detail[detail.strategy.str.startswith('S4')]
    checks['S4 không trùng đơn']=s4.orders.sum()<=BASE['visits'] and np.allclose(s4.eligible.iloc[1:],s4.remaining.iloc[:-1])
    checks['Xác suất 0']=evaluate(BASE,0)[1].orders.eq(0).all()
    def p4(p):return simulate('S4 Giảm dần',p).contribution.sum()-p['fixed']
    checks['Phí tăng không tăng lợi nhuận']=p4(dict(BASE,fee=.08))<=p4(BASE)
    checks['Hoàn trả tăng không tăng lợi nhuận']=p4(dict(BASE,returns=.12))<=p4(BASE)
    for name,ok in checks.items(): print(('PASS' if ok else 'FAIL')+' | '+name)
    print(f'{sum(checks.values())}/{len(checks)} đạt'); assert all(checks.values())
if __name__=='__main__':run()
