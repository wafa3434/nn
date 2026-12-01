import time
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Smart Patient Journey Orchestration", layout="wide"
)

st.title("Smart Patient Journey Orchestration Engine")
st.markdown(
    "نموذج محاكاة ذكي لإدارة وتنسيق رحلة المريض داخل المنشأة الصحية لتقليل"
    " أوقات الانتظار ورفع كفاءة التشغيل."
)

# 1. إعداد الأقسام الافتراضية وحالتها التشغيلية
if "departments" not in st.session_state:
  st.session_state.departments = {
      "العيادة (Clinic)": {"queue": 4, "avg_time": 15},
      "المختبر (Lab)": {"queue": 7, "avg_time": 10},
      "الأشعة (X-Ray)": {"queue": 2, "avg_time": 12},
      "الصيدلية (Pharmacy)": {"queue": 10, "avg_time": 5},
  }

# لوحة التحكم الجانبية لتعديل حالة الزحام افتراضياً
st.sidebar.header("إعدادات محاكاة الضغط التشغيلي")
sim_mode = st.sidebar.selectbox(
    "اختر سيناريو التشغيل:",
    [
        "حالة طبيعية (Normal)",
        "ازدحام مفاجئ بالمختبر (Lab Rush)",
        "تأخر في قسم الأشعة (X-Ray Bottleneck)",
    ],
)

if sim_mode == "ازدحام مفاجئ بالمختبر (Lab Rush)":
  st.session_state.departments["المختبر (Lab)"]["queue"] = 18
elif sim_mode == "تأخر في قسم الأشعة (X-Ray Bottleneck)":
  st.session_state.departments["الأشعة (X-Ray)"]["queue"] = 25
else:
  st.session_state.departments["المختبر (Lab)"]["queue"] = 7
  st.session_state.departments["الأشعة (X-Ray)"]["queue"] = 2

# عرض حالة الأقسام الحالية
st.subheader("الحالة اللحظية للأقسام")
cols = st.columns(4)
for i, (dept, data) in enumerate(st.session_state.departments.items()):
  with cols[i]:
    st.metric(
        label=dept,
        value=f"{data['queue']} مرضى",
        delta=f"متوسط الخدمة: {data['avg_time']} دقيقة",
        delta_color="off",
    )

st.divider()

# 2. محاكاة وصول مريض جديد وتحديد مساره
st.subheader("محاكاة توجيه المريض")
patient_id = st.text_input("رقم الملف / المعرّف الافتراضي:", "PT-1042")
required_services = st.multiselect(
    "الخدمات المطلوبة بناءً على توجيه الطبيب:",
    ["المختبر (Lab)", "الأشعة (X-Ray)", "الصيدلية (Pharmacy)"],
    default=["المختبر (Lab)", "الصيدلية (Pharmacy)"],
)

if st.button("توليد المسار الأمثل"):
  if not required_services:
    st.warning("الرجاء تحديد خدمة واحدة على الأقل.")
  else:
    with st.spinner("جاري تحليل بيانات الانتظار والجاهزية..."):
      time.sleep(0.8)

      # خوارزمية ترتيب المحطات بناءً على أقل وقت انتظار حالي
      optimized_route = sorted(
          required_services,
          key=lambda x: st.session_state.departments[x]["queue"]
          * st.session_state.departments[x]["avg_time"],
      )

      total_est_time = sum(
          st.session_state.departments[s]["queue"]
          * st.session_state.departments[s]["avg_time"]
          for s in optimized_route
      )

    st.success("تم تحديد المسار التشغيلي الأمثل.")
    st.markdown(f"**معرّف المريض:** {patient_id}")
    st.markdown("**الترتيب الموصى به للمحطات:**")

    for step_num, service in enumerate(optimized_route, 1):
      q_len = st.session_state.departments[service]["queue"]
      est_wait = q_len * st.session_state.departments[service]["avg_time"]
      st.info(
          f"المحطة {step_num}: {service} — عدد المنتظرين: {q_len} | وقت"
          f" الانتظار التقديري: {est_wait} دقيقة"
      )

    st.metric(
        label="إجمالي الوقت التقديري للرحلة", value=f"{total_est_time} دقيقة"
    )