"""OmniAI-DSS: giao diện Streamlit cho mô hình kinh tế của khóa luận.
Chạy: python -m streamlit run app.py
"""
from pathlib import Path
import pandas as pd
import streamlit as st
from economics import BASE, POLICIES, evaluate, decision_checked

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='OmniAI-DSS | KLTN', page_icon='📊', layout='wide')
st.markdown('''<style>
.block-container{padding-top:1.6rem;max-width:1450px}
[data-testid="stMetric"]{background:#eaf3ed;border:1px solid #d5e3d8;border-radius:12px;padding:14px;color:#163d32}
[data-testid="stMetricValue"]{font-weight:700;color:#163d32}
[data-testid="stMetricLabel"]{color:#35584b}
.hero{background:linear-gradient(110deg,#12392f,#24654f);border-radius:14px;padding:20px 26px;color:white;margin:0 0 15px}
.hero h2{color:white;margin:4px 0 8px;font-size:2rem}.hero small{color:#e2c994;font-weight:700;letter-spacing:1.1px}
</style>''', unsafe_allow_html=True)
st.caption('KLTN OMNICHANNEL  /  RQ5–RQ7  /  PYTHON · STREAMLIT')
st.title('OmniAI · Decision Support System')
st.caption('Mô phỏng chính sách ưu đãi và lựa chọn phương án theo ràng buộc kinh doanh')
DEFAULTS = dict(budget=10.0,target=170,visits=10000,price=300,cogs=160,fee=4.0,mult=1.0,fixed=1.0,gift=0,returns=0.0,disc=0.0)

def preset(budget=10.0,target=170):
    st.session_state.update(DEFAULTS)
    st.session_state['budget']=budget
    st.session_state['target']=target

for k,v in DEFAULTS.items():
    if k not in st.session_state: st.session_state[k]=v

def fmt(x, n=3):
    return f'{x:,.{n}f}'.replace(',', '_').replace('.', ',').replace('_','.')

def status(row, name, winner, target, budget):
    if name==winner: return 'Được chọn'
    if row.feasible: return 'Khả thi'
    return ' · '.join(msg for cond,msg in [(row.orders+1e-8<target,'Thiếu đơn'),(row.discount_budget>budget+1e-6,'Vượt ngân sách'),(row.profit< -1e-6,'LN âm')] if cond)

policy_tab, evidence_tab, code_tab = st.tabs(['01 · Mô phỏng chính sách','02 · Kết quả học máy','03 · Mã nguồn & phương pháp'])
with policy_tab:
    left,right=st.columns([1,2.1],gap='large')
    with left:
        st.subheader('Tham số mô phỏng')
        a,b=st.columns(2)
        a.button('10 triệu · S4',on_click=preset,args=(10.0,170),use_container_width=True)
        b.button('4,5 triệu · S2',on_click=preset,args=(4.5,170),use_container_width=True)
        a.button('200 đơn',on_click=preset,args=(10.0,200),use_container_width=True)
        b.button('Đặt lại',on_click=preset,use_container_width=True)
        budget=st.slider('Ngân sách ưu đãi (triệu đ)',0.0,20.0,step=0.1,key='budget')
        target=st.slider('Mục tiêu đơn tối thiểu',0,400,step=5,key='target')
        visits=st.slider('Lượt đủ điều kiện',1000,30000,step=500,key='visits')
        price=st.slider('Giá bán (nghìn đ)',100,600,step=10,key='price')
        cogs=st.slider('Giá vốn (nghìn đ)',50,350,step=10,key='cogs')
        fee=st.slider('Phí giao dịch (%)',0.0,20.0,step=0.5,key='fee')
        mult=st.slider('Hệ số xác suất mua',0.0,2.0,step=0.05,key='mult')
        fixed=st.slider('Định phí (triệu đ)',0.0,5.0,step=0.1,key='fixed')
        with st.expander('Tham số nâng cao'):
            gift=st.slider('Quà / đơn ưu đãi (nghìn đ)',0,30,key='gift')
            returns=st.slider('Tỷ lệ hoàn trả (%)',0.0,30.0,step=1.0,key='returns')
            disc=st.slider('Điều chỉnh mức giảm (điểm %)',-4.0,4.0,step=.5,key='disc')
        st.caption('Biến phí: 20.000 đ/đơn. Hệ số mua nhân xác suất giả định, không lấy từ XGBoost.')
    p=dict(BASE,visits=visits,price=price*1000,cogs=cogs*1000,fee=fee/100,fixed=fixed*1e6,gift=gift*1000,returns=returns/100)
    budget_vnd=round(budget*1e6)
    t,winner=decision_checked(p,min_orders=target,budget=budget_vnd,m=mult,d=disc/100)
    detail,_=evaluate(p,mult,disc/100)
    with right:
        if winner:
            r=t.loc[winner]
            st.markdown(f'<div class="hero"><small>PHƯƠNG ÁN ĐƯỢC CHỌN</small><h2>{winner}</h2>Đáp ứng ràng buộc; lợi nhuận cao nhất trong {int(t.feasible.sum())} phương án khả thi.</div>',unsafe_allow_html=True)
            a,b,c=st.columns(3)
            a.metric('Đơn kỳ vọng',fmt(r.orders,2))
            b.metric('Ưu đãi (triệu đ)',fmt(r.discount_budget/1e6))
            c.metric('Lợi nhuận (triệu đ)',fmt(r.profit/1e6))
        else:
            st.error('Không có phương án khả thi. Cần điều chỉnh ngân sách, số đơn mục tiêu hoặc các chi phí. Hệ thống không tự chọn phương án vi phạm.')
        st.subheader('So sánh bốn chiến lược')
        view=pd.DataFrame({'Phương án':t.index,'Đơn kỳ vọng':t.orders.values,'Ưu đãi (triệu đ)':t.discount_budget.values/1e6,'LN (triệu đ)':t.profit.values/1e6,'Trạng thái':[status(row,n,winner,target,budget_vnd) for n,row in t.iterrows()]})
        def highlight(row):
            return ['background-color: #dceee4;color:#163d32;font-weight:bold' if row['Phương án']==winner else '' for _ in row]
        st.dataframe(view.style.format({'Đơn kỳ vọng':'{:.2f}','Ưu đãi (triệu đ)':'{:.3f}','LN (triệu đ)':'{:.3f}'}).apply(highlight,axis=1),hide_index=True,use_container_width=True)
        st.caption('Quy tắc: ưu đãi ≤ ngân sách, đơn ≥ mục tiêu, lợi nhuận ≥ 0; tối đa hóa lợi nhuận trong tập khả thi.')
        plot=pd.DataFrame({'Chiến lược':[s.split()[0] for s in t.index],'Lợi nhuận (triệu đ)':t.profit.values/1e6}).set_index('Chiến lược')
        st.bar_chart(plot,color='#24765b',height=250)
        st.download_button('Xuất kết quả CSV',view.to_csv(index=False).encode('utf-8-sig'),'OmniAI_ket_qua.csv','text/csv')
        with st.expander('Chi tiết từng giai đoạn ưu đãi'):
            selected=st.selectbox('Chiến lược',list(POLICIES),index=list(POLICIES).index(winner) if winner else 3)
            d=detail[detail.strategy==selected].copy()
            d['Mức giảm (%)']=d.discount*100
            d['Tỷ lệ mua (%)']=d.conversion*100
            st.dataframe(d[['period','eligible','Mức giảm (%)','Tỷ lệ mua (%)','orders','revenue','contribution']].rename(columns={'period':'Giai đoạn','eligible':'Lượt đủ điều kiện','orders':'Đơn','revenue':'Doanh thu (đ)','contribution':'Biên đóng góp (đ)'}).round(3),hide_index=True,use_container_width=True)
            st.caption('S4 chỉ tiếp tục tính trên số khách chưa mua; S1–S3 chia đều lượt đủ điều kiện vào hai giai đoạn.')
        with st.expander('Độ nhạy lợi nhuận S4 theo 6 biến (miền giả định trong khóa luận)'):
            # Cố định các tham số cơ sở để tái hiện M9, không nhầm với trạng thái slider.
            from economics import simulate
            def profit4(p=BASE,m=1,d=0): return simulate('S4 Giảm dần',p,m,d).contribution.sum()-p['fixed']
            changes={'Tỷ lệ mua':[(BASE,.7,0),(BASE,1.3,0)],'Giảm giá':[(BASE,1,-.03),(BASE,1,.03)],'Phí giao dịch':[(dict(BASE,fee=.02),1,0),(dict(BASE,fee=.08),1,0)],'Quà tặng':[(dict(BASE,gift=0),1,0),(dict(BASE,gift=15000),1,0)],'Định phí':[(dict(BASE,fixed=500000),1,0),(dict(BASE,fixed=2000000),1,0)],'Hoàn trả':[(dict(BASE,returns=0),1,0),(dict(BASE,returns=.12),1,0)]}
            spans={k:abs(profit4(*v[0])-profit4(*v[1]))/1e6 for k,v in changes.items()}
            st.bar_chart(pd.Series(spans,name='Biên độ (triệu đ)').sort_values(ascending=False),color='#24765b')
            st.caption('Tính lại từ bộ tham số BASE trong notebook, không phụ thuộc thanh kéo hiện tại. Thứ hạng phụ thuộc miền biến thiên.')
        st.info('Đây là kết quả mô phỏng giả định, không phải lợi nhuận thực tế hay tác động nhân quả của ưu đãi. A/B/C Testing là hướng kiểm chứng tương lai.')
with evidence_tab:
    st.subheader('Học máy · RQ4')
    st.caption('Kết quả đã lưu của Colab K4; trang này không huấn luyện lại hay dự đoán trực tiếp từ dữ liệu mới.')
    metrics=pd.read_csv(ROOT/'results/26_metrics.csv')
    best=metrics.loc[metrics.val_AP.idxmax()]
    a,b,c=st.columns(3); a.metric('Mô hình chọn theo validation AP',best.model); b.metric('Test AP',fmt(best.AP,4)); c.metric('ROC-AUC',fmt(best.ROC_AUC,4))
    st.dataframe(metrics[['model','val_AP','AP','ROC_AUC','precision','recall','F1']].round(4),hide_index=True,use_container_width=True)
    st.bar_chart(metrics.set_index('model')[['AP']],color='#24765b')
    a,b=st.columns(2)
    with a:
        st.subheader('Precision–Recall')
        st.image(str(ROOT/'results/28_PR.png'),use_container_width=True)
    with b:
        st.subheader('SHAP · đóng góp đặc trưng')
        st.image(str(ROOT/'results/37_SHAP_bar.png'),use_container_width=True)
    st.subheader('Hiệu chuẩn xác suất Platt')
    st.dataframe(pd.read_csv(ROOT/'results/39_calibration.csv'),hide_index=True,use_container_width=True)
    st.warning('AP cao hơn mốc ngẫu nhiên nhưng Precision và Recall còn hạn chế. SHAP không chứng minh nhân quả. Xác suất mua từ GA4 không được dùng để sinh tỷ lệ mua giả định của S1–S4.')
with code_tab:
    st.subheader('OSEMN → mô hình kinh tế → Streamlit')
    st.markdown('**Obtain → Scrub → Explore → Model → iNterpret**')
    st.write('Notebook OSEMN: M6 huấn luyện học máy; M8 mô phỏng kinh tế; N6 kiểm tra ràng buộc; N8 giao diện Colab. Ứng dụng này chuyển giao diện N8 sang Streamlit và tái sử dụng mã lõi M8/N6.')
    st.code('t, winner = decision_checked(p, min_orders=target,\n                             budget=budget_vnd, m=mult, d=disc/100)',language='python')
    st.code((ROOT/'economics.py').read_text(encoding='utf-8'),language='python')
    st.download_button('Tải mã lõi Python', (ROOT/'economics.py').read_bytes(),'economics.py','text/x-python')
    st.download_button('Tải mã giao diện Streamlit', (ROOT/'app.py').read_bytes(),'app.py','text/x-python')
    st.caption('Nguồn: KLTN_Omnichannel_OSEMN_Final.ipynb, M8/N6; bảng CSV và biểu đồ từ bộ kết quả K4. Không kết nối website, không gọi LLM/API ngoài.')
