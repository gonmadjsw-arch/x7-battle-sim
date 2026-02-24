import streamlit as st
import pandas as pd
import math

# --- 페이지 설정 ---
st.set_page_config(page_title="X7 전투 시뮬레이터", layout="wide")
st.title("⚔️ X7 MMORPG 전투 시뮬레이터")
st.caption("제공된 [X7] 전투 밸런스 시트의 공식을 기반으로 작동합니다.")

# --- 1. 공식 및 상수 설정 (시트 기반) ---
DEF_CONST = 500  # 시트 내 방어력 상수

def calculate_damage(atk, def_val, attr_atk, attr_def, target_atk_inc, target_def_dec):
    """시트의 핵심 공식을 구현한 함수"""
    # 1. 방어력에 따른 대미지 감소율 계산: 1 - (def / (def + 500))
    # 시트 공식: 대미지 * (500 / (방어력 + 500)) 과 동일함
    def_reduction = DEF_CONST / (def_val + DEF_CONST)
    
    # 2. 기본 대미지
    base_dmg = atk * def_reduction
    
    # 3. 속성 및 대상별 계수 적용
    # 공식: base * (1 + 속성증가) * (1 - 속성감소) * (1 + 대상증가) * (1 - 대상감소)
    final_dmg = (base_dmg * (1 + attr_atk) * (1 - attr_def) * (1 + target_atk_inc) * (1 - target_def_dec))
    
    return max(1, math.floor(final_dmg))

# --- 2. UI 레이아웃: 사이드바 (입력 데이터) ---
st.sidebar.header("🛡️ 캐릭터/몬스터 설정")

with st.sidebar.expander("공격자 (Character)", expanded=True):
    atk = st.number_input("공격력 (ATK)", value=150, step=10)
    atk_speed = st.slider("공격 속도 (회/초)", 0.1, 5.0, 0.91)
    attr_atk = st.slider("속성 대미지 증가율", 0.0, 1.0, 0.1)
    target_atk_inc = st.slider("피격 대상 대미지 증가율", 0.0, 1.0, 0.0)

with st.sidebar.expander("방어자 (Monster)", expanded=True):
    target_hp = st.number_input("대상 체력 (HP)", value=1000, step=100)
    target_def = st.number_input("대상 방어력 (DEF)", value=100, step=10)
    attr_def = st.slider("속성 대미지 감소율", 0.0, 1.0, 0.0)
    target_def_dec = st.slider("피격 대상 대미지 감소율", 0.0, 1.0, 0.0)

# --- 3. 시뮬레이션 실행 ---
st.subheader("📊 전투 분석 결과")

# 대미지 계산
final_dmg = calculate_damage(atk, target_def, attr_atk, attr_def, target_atk_inc, target_def_dec)
dps = final_dmg * atk_speed
ttk = target_hp / dps if dps > 0 else float('inf')
hits_to_kill = math.ceil(target_hp / final_dmg) if final_dmg > 0 else 0

# 결과 지표 표시
col1, col2, col3, col4 = st.columns(4)
col1.metric("최종 대미지 (평타)", f"{final_dmg} dmg")
col2.metric("초당 대미지 (DPS)", f"{dps:.2f}")
col3.metric("처치 소요 시간 (TTK)", f"{ttk:.2f}초")
col4.metric("필요 타격 횟수", f"{hits_to_kill}회")

# --- 4. 시각화 (방어력 효율 그래프) ---
st.divider()
st.subheader("📈 방어력에 따른 대미지 변화 그래프")
st.info(f"현재 공격력 {atk} 기준, 방어력 수치에 따라 대미지가 어떻게 감소하는지 보여줍니다.")

def_range = range(0, 2001, 50)
dmg_trend = [calculate_damage(atk, d, attr_atk, attr_def, target_atk_inc, target_def_dec) for d in def_range]

chart_data = pd.DataFrame({
    '방어력': list(def_range),
    '예상 대미지': dmg_trend
}).set_index('방어력')

st.line_chart(chart_data)

# --- 5. 전투 로그 (가상 시뮬레이션) ---
if st.button("실제 전투 시뮬레이션 시작"):
    st.write("---")
    current_hp = target_hp
    combat_log = []
    
    for i in range(1, hits_to_kill + 1):
        current_hp -= final_dmg
        combat_log.append({
            "타격": f"{i}회",
            "입힌 대미지": final_dmg,
            "남은 체력": max(0, current_hp),
            "시간": f"{i/atk_speed:.2f}초"
        })
        if current_hp <= 0: break
    
    st.table(pd.DataFrame(combat_log))