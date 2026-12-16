import json, base64
from pathlib import Path
from datetime import date, timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

BASE=Path(__file__).parent; DATA=BASE/'studyflow_data.json'; PHOTO=BASE/'assets'/'mascot.webp'
SUBJECTS=['국어','영어','수학']; COLORS={'국어':'#3977f6','영어':'#25b88b','수학':'#9b75f5'}
EXAM=date(2027,11,18)
st.set_page_config(page_title='StudyFlow',page_icon='📘',layout='wide')

def load_data():
    try:
        d=json.loads(DATA.read_text(encoding='utf-8')); return d.get('records',{}),float(d.get('goal',5))
    except Exception: return {},5.0
if 'records' not in st.session_state: st.session_state.records,st.session_state.goal=load_data()
if 'page' not in st.session_state: st.session_state.page='홈'
def save(): DATA.write_text(json.dumps({'records':st.session_state.records,'goal':st.session_state.goal},ensure_ascii=False,indent=2),encoding='utf-8')
def total(day): return sum(float(x['hours']) for x in st.session_state.records.get(day.isoformat(),[]))
def streak():
    today=date.today(); achieved=total(today)>=st.session_state.goal; n=0
    for i in range(366):
        d=today-timedelta(days=i)
        if (total(d)>=st.session_state.goal)!=achieved: break
        n+=1
    return achieved,n

def mascot():
    achieved,n=streak()
    if achieved and n>=3: mood='happy'; label=f'목표 {n}일 연속 달성'; curve=min(430,390+n*3)
    elif not achieved and n>=3: mood='sad'; label=f'목표 {n}일 연속 미달성'; curve=275
    else: mood='neutral'; label='목표 달성 중' if achieved else '오늘도 다시 도전해요'; curve=340
    if mood=='sad': brows='<path d="M165 195 Q195 160 226 190 M328 190 Q359 160 389 195"/>'
    else: brows='<path d="M165 190 Q195 184 226 190 M328 190 Q359 184 389 190"/>'
    mouth=f'<path d="M160 326 Q277 {curve} 394 326"/>'
    photo=base64.b64encode(PHOTO.read_bytes()).decode() if PHOTO.exists() else ''
    overlay=f'<svg viewBox="0 0 554 554" class="overlay"><g fill="none" stroke="#342522" stroke-width="9" stroke-linecap="round">{brows}</g><path d="M151 322 Q277 414 403 322" fill="none" stroke="#d6b58f" stroke-width="17" stroke-linecap="round"/><path d="M160 326 Q277 {curve} 394 326" fill="none" stroke="#a94f55" stroke-width="8" stroke-linecap="round"/></svg>'
    html=f'<div class="mascot"><div class="photo"><img src="data:image/webp;base64,{photo}">{overlay}</div><div class="label">{label}</div><div class="note">공부 기록에 따라 눈썹과 입꼬리가 함께 바뀝니다.</div></div>'
    components.html(html,height=430,scrolling=False)

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'Noto Sans KR',sans-serif}.stApp{background:#f6f8fc;color:#17213a}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #e8edf5}.block-container{padding-top:1.5rem;max-width:1450px}
.brand{font-size:25px;font-weight:800;color:#17213a}.hero{background:linear-gradient(110deg,#eaf0ff,#fff);border:1px solid #e4eaff;border-radius:20px;padding:22px 25px;margin-bottom:18px}
.card{background:white;border:1px solid #e8edf5;border-radius:17px;padding:18px 20px;box-shadow:0 5px 18px #1b2d5408}
.metric-label{font-size:13px;color:#7b879b}.metric-value{font-size:27px;font-weight:800;color:#17213a;margin:8px 0}
.mascot{background:#fff;border:1px solid #e8edf5;border-radius:18px;padding:12px;text-align:center}.photo{position:relative;max-width:340px;margin:auto}
.photo img{width:100%;display:block;border-radius:14px}.overlay{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.label{font-size:16px;font-weight:800;color:#263a65;padding-top:10px}.note{font-size:12px;color:#7b879b}.stButton>button{border-radius:10px;font-weight:600}
</style>''',unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand">▥ StudyFlow</div><p style="color:#8490a5">나의 공부 기록과 성장</p>',unsafe_allow_html=True)
    for p in ['홈','통계','설정']:
        if st.button(p,use_container_width=True,type='primary' if st.session_state.page==p else 'secondary'):
            st.session_state.page=p; st.rerun()
    st.divider(); st.caption('매일 조금씩 쌓이는 공부 습관 ✨')

today=date.today(); today_total=total(today); goal=st.session_state.goal; pct=min(100,int(today_total/max(goal,.1)*100)); dday=(EXAM-today).days
st.markdown('<div class="hero"><h2 style="margin:0 0 6px">오늘도 나만의 속도로 성장해요.</h2><span style="color:#748099">공부 시간을 기록하고 목표 달성에 따라 캐릭터 표정도 바꿔보세요.</span></div>',unsafe_allow_html=True)

if st.session_state.page=='홈':
    cols=st.columns(3); metrics=[('오늘 공부 시간',f'{today_total:.1f}시간',f'목표 {goal:g}시간 · {pct}% 달성'),('하루 목표 시간',f'{goal:g}시간','설정에서 변경 가능'),('2028학년도 수능',f'D-{dday}' if dday>0 else 'D-DAY','원본 파일의 시험일 기준')]
    for c,(a,b,d) in zip(cols,metrics): c.markdown(f'<div class="card"><div class="metric-label">{a}</div><div class="metric-value">{b}</div><div class="metric-label">{d}</div></div>',unsafe_allow_html=True)
    st.write(''); left,right=st.columns([1.2,.8],gap='large')
    with left:
        st.markdown('<div class="card"><h3>📅 공부 기록</h3>',unsafe_allow_html=True); chosen=st.date_input('기록 날짜',value=today)
        with st.form('record_form',clear_on_submit=True):
            c1,c2=st.columns(2); subject=c1.selectbox('과목',SUBJECTS); hours=c2.number_input('공부 시간',min_value=.1,max_value=24.0,value=1.0,step=.5); desc=st.text_input('공부한 내용',placeholder='예: 수학 함수 문제 풀이'); ok=st.form_submit_button('공부 기록 추가',type='primary',use_container_width=True)
            if ok:
                st.session_state.records.setdefault(chosen.isoformat(),[]).append({'subject':subject,'hours':hours,'description':desc}); save(); st.success('공부 기록을 저장했어요.'); st.rerun()
        rows=st.session_state.records.get(chosen.isoformat(),[]); st.write(f'**{chosen} 합계: {total(chosen):.1f}시간**')
        if rows:
            st.dataframe(pd.DataFrame(rows).rename(columns={'subject':'과목','hours':'시간','description':'공부 내용'}),use_container_width=True,hide_index=True)
            if st.button('이 날짜 기록 전체 삭제'): st.session_state.records.pop(chosen.isoformat(),None); save(); st.rerun()
        else: st.caption('아직 기록이 없어요.')
        st.markdown('</div>',unsafe_allow_html=True)
    with right:
        st.markdown('<div class="card"><h3>오늘의 캐릭터</h3>',unsafe_allow_html=True); mascot(); st.progress(pct/100,text=f'오늘 목표 달성률 {pct}%'); st.markdown('</div>',unsafe_allow_html=True)
    st.write(''); st.markdown('<div class="card"><h3>최근 7일 공부 시간</h3>',unsafe_allow_html=True)
    days=[today-timedelta(days=i) for i in range(6,-1,-1)]; frame=pd.DataFrame({'날짜':[d.strftime('%m/%d') for d in days],'공부 시간':[total(d) for d in days]})
    fig=px.bar(frame,x='날짜',y='공부 시간',color_discrete_sequence=['#3977f6']); fig.update_layout(height=260,margin=dict(l=10,r=10,t=10,b=10),plot_bgcolor='white',paper_bgcolor='white'); st.plotly_chart(fig,use_container_width=True); st.markdown('</div>',unsafe_allow_html=True)
elif st.session_state.page=='통계':
    st.markdown('<div class="card"><h3>📊 학습 통계</h3>',unsafe_allow_html=True); period=st.radio('기간',['하루','주간','월간','전체'],horizontal=True); selected=st.date_input('기준 날짜',value=today,key='stat_date'); rows=[]
    for k,items in st.session_state.records.items():
        for e in items: rows.append({'날짜':date.fromisoformat(k),'과목':e['subject'],'시간':float(e['hours'])})
    df=pd.DataFrame(rows)
    if not df.empty:
        if period=='하루': df=df[df['날짜']==selected]
        elif period=='주간':
            start=selected-timedelta(days=selected.weekday()); end=start+timedelta(days=6); df=df[(df['날짜']>=start)&(df['날짜']<=end)]
        elif period=='월간': df=df[(df['날짜'].dt.year==selected.year)&(df['날짜'].dt.month==selected.month)]
        total_h=df['시간'].sum(); n=df['날짜'].nunique(); a,b,c=st.columns(3); a.metric('총 공부 시간',f'{total_h:.1f}시간'); b.metric('하루 평균',f'{total_h/n if n else 0:.1f}시간'); c.metric('기록 날짜',f'{n}일')
        if not df.empty:
            agg=df.groupby('과목',as_index=False)['시간'].sum(); fig=px.pie(agg,names='과목',values='시간',color='과목',color_discrete_map=COLORS,hole=.55); st.plotly_chart(fig,use_container_width=True); st.dataframe(agg,use_container_width=True,hide_index=True)
        else: st.info('선택한 기간에 기록이 없습니다.')
    else: st.info('공부 기록을 추가하면 통계가 표시됩니다.')
    st.markdown('</div>',unsafe_allow_html=True)
else:
    st.markdown('<div class="card"><h3>⚙️ 설정</h3>',unsafe_allow_html=True); new_goal=st.number_input('하루 목표 공부 시간',min_value=.5,max_value=24.0,value=float(goal),step=.5)
    if st.button('목표 저장',type='primary'): st.session_state.goal=new_goal; save(); st.success('목표 시간을 저장했어요.'); st.rerun()
    st.divider(); st.markdown('**캐릭터 표정 변화 규칙**'); st.write('• 미달 1~2일: 눈썹과 입꼬리가 조금씩 내려갑니다.'); st.write('• 3일 연속 미달: 눈썹과 입꼬리가 모두 뚜렷하게 내려갑니다.'); st.write('• 달성 1~2일: 표정이 중립으로 회복됩니다.'); st.write('• 3일 이상 연속 달성: 미소가 점점 커집니다.'); st.write('• 7일 연속 달성: 가장 활짝 웃는 표정이 됩니다.'); st.caption('오늘을 포함해 최근 날짜부터 연속 달성/미달성 일수를 자동 계산합니다.'); st.markdown('</div>',unsafe_allow_html=True)

st.caption('StudyFlow · 공부 기록은 studyflow_data.json에 저장됩니다. Streamlit Cloud의 기본 파일 저장은 재배포 시 유지되지 않을 수 있어 장기 운영에는 DB 연결이 필요합니다.')
