import time
import pandas as pd
import streamlit as st

# إعدادات الصفحة الأساسية
st.set_page_config(
    page_title="Smart Patient Journey Orchestration System",
    layout="wide",
    initial_sidebar_state="expanded",
)

# تهيئة قاعدة البيانات المحلية في الذاكرة (تثمثل Data & Infrastructure Layer)
if "db_patients" not in st.session_state:
  st.session_state.db_patients = pd.DataFrame(
      columns=[
          "Patient_ID",
          "Name",
          "Required_Services",
          "Current_Station",
          "Status",
          "Total_Est_Time",
      ]
  )

if "departments" not in st.session_state:
  st.session_state.departments = {
      "Clinic": {"queue_len": 4, "avg_time_min": 15, "status": "Active"},
      "Laboratory": {"queue_len": 7, "avg_time_min": 10, "status": "Active"},
      "X-Ray": {"queue_len": 2, "avg_time_min": 12, "status": "Active"},
      "Pharmacy": {"queue_len": 10, "avg_time_min": 5, "status": "Active"},
  }

# الشريط الجانبي للتنقل بين بوابات النظام (Presentation Layer Views)
st.sidebar.title("System Portals")
portal_choice = st.sidebar.radio(
    "اختر البوابة التشغيلية:",
    [
        "Operations Command Center",
        "Clinician Dashboard",
        "Patient Mobile App",
        "Infrastructure & Data Lake",
    ],
)

st.sidebar.divider()
st.sidebar.header("Integration & IPS Simulator")
network_status = st.sidebar.selectbox(
    "حالة شبكة الاتصال والتتبع (BLE / Wi-Fi):",
    ["Stable (100% Connected)", "High Traffic", "Maintenance Mode"],
)


# ---------------------------------------------------------
# 1. غرفة التحكم بالعمليات (Operations Command Center)
# ---------------------------------------------------------
if portal_choice == "Operations Command Center":
  st.title("Operations Command Center")
  st.markdown(
      "لوحة مراقبة العمليات المركزية لمتابعة الازدحام وأداء الأقسام لحظياً."
  )

  col1, col2, col3, col4 = st.columns(4)
  with col1:
    st.metric(
        label="أقسام نشطة",
        value="4 / 4",
        delta="جميع النطاقات متصلة",
        delta_color="off",
    )
  with col2:
    st.metric(
        label="متوسط الانتظار العام",
        value="18 دقيقة",
        delta="-12% مقارنة بالأمس",
        delta_color="off",
    )
  with col3:
    st.metric(
        label="المرضى قيد الرحلة",
        value=str(len(st.session_state.db_patients)),
        delta="توجيه آلي مفعل",
        delta_color="off",
    )
  with col4:
    st.metric(
        label="كفاءة استغلال الموارد",
        value="91%",
        delta="استقرار تشغيلي",
        delta_color="off",
    )

  st.divider()
  st.subheader("الحالة التشغيلية لأقسام المستشفى (Queue & Capacity Management)")

  dept_df = pd.DataFrame(st.session_state.departments).T
  st.dataframe(dept_df, use_container_width=True)

  st.subheader("سجل رحلات المرضى النشطة في النظام")
  if not st.session_state.db_patients.empty:
    st.dataframe(st.session_state.db_patients, use_container_width=True)
  else:
    st.info("لا توجد سجلات نشطة حالياً. قم بإضافة مريض عبر بوابة الطبيب.")


# ---------------------------------------------------------
# 2. لوحة تحكم الطبيب (Clinician Dashboard)
# ---------------------------------------------------------
elif portal_choice == "Clinician Dashboard":
  st.title("Clinician Dashboard")
  st.markdown(
      "اطلاع الطبيب على الملخص الطبي وتحديد مسار الزيارة (Core AI Routing"
      " Engine Trigger)."
  )

  col_doc1, col_doc2 = st.columns([1, 2])

  with col_doc1:
    st.subheader("ملخص ملف المريض (EHR Summary)")
    patient_id_input = st.text_input("معرّف المريض:", "PT-8821")
    patient_name_input = st.text_input("اسم المريض:", "سارة عبد الله")
    st.text_area(
        "التاريخ الطبي والحالة السريرية:",
        value=(
            "حالة عامة مستقرة. تراجع المراجعة الدورية مع طلب فحوصات مخبرية"
            " وتصوير أشعة تخصصية."
        ),
    )

  with col_doc2:
    st.subheader("توجيه خطة الزيارة والخدمات المطلوبة")
    prescribed_services = st.multiselect(
        "حدد المحطات المطلوبة للزيارة:", ["Laboratory", "X-Ray", "Pharmacy"], default=["Laboratory", "Pharmacy"]
    )

    if st.button("إرسال التوجيه الطبي وتفعيل المحرك الذكي"):
      if not prescribed_services:
        st.warning("الرجاء اختيار خدمة واحدة على الأقل.")
      else:
        # حساب المسار الأمثل عبر خوارزمية البحث الديناميكي
        optimized_path = sorted(
            prescribed_services,
            key=lambda x: st.session_state.departments[x]["queue_len"]
            * st.session_state.departments[x]["avg_time_min"],
        )

        total_time = sum(
            st.session_state.departments[s]["queue_len"]
            * st.session_state.departments[s]["avg_time_min"]
            for s in optimized_path
        )

        # حفظ البيانات في السجل (Data Lake Simulation)
        new_record = pd.DataFrame(
            [{
                "Patient_ID": patient_id_input,
                "Name": patient_name_input,
                "Required_Services": ", ".join(optimized_path),
                "Current_Station": optimized_path[0],
                "Status": "In Progress",
                "Total_Est_Time": f"{total_time} دقيقة",
            }]
        )

        st.session_state.db_patients = pd.concat(
            [st.session_state.db_patients, new_record], ignore_index=True
        )

        st.success(
            "تم إرسال الخطة بنجاح وتفعيل محرك التنسيق الذكي لتوجيه المريض."
        )
        st.markdown(
            f"**المسار المحسوب:** {' -> '.join(optimized_path)} (الوقت المتوقع:"
            f" {total_time} دقيقة)"
        )


# ---------------------------------------------------------
# 3. تطبيق المريض (Patient Mobile App)
# ---------------------------------------------------------
elif portal_choice == "Patient Mobile App":
  st.title("Patient Mobile App")
  st.markdown("واجهة المريض لتلقي التعليمات والتوجيه الداخلي لحظياً.")

  target_patient = st.text_input(
      "أدخل معرّف المريض الخاص بك:", value="PT-8821"
  )

  if st.button("استعراض رحلة الرعاية"):
    patient_record = st.session_state.db_patients[
        st.session_state.db_patients["Patient_ID"] == target_patient
    ]

    if not patient_record.empty:
      record = patient_record.iloc[0]
      st.info(f"مرحباً بك، {record['Name']}")
      st.markdown(f"**الحالة الحالية للرحلة:** {record['Status']}")
      st.markdown(f"**المحطة الحالية:** {record['Current_Station']}")
      st.markdown(f"**المحطات المطلوبة:** {record['Required_Services']}")
      st.markdown(f"**إجمالي الوقت التقديري:** {record['Total_Est_Time']}")

      st.divider()
      st.subheader("إرشادات التوجيه الداخلي (Indoor Wayfinding)")
      st.markdown(
          "الرجاء التوجه إلى القسم المحدد عبر الممر (B-2). نظام التتبع الداخلي"
          " (IPS) يؤكد جاهزية الاستقبال في المحطة التالية."
      )
      st.progress(
          65, text="نسبة إنجاز المحطات المطلوبة: 65% (محطة قيد التنفيذ)"
      )
    else:
      st.warning("لم يتم العثور على سجل نشط لهذا المعرّف.")


# ---------------------------------------------------------
# 4. طبقة البنية التحتية والبيانات (Infrastructure & Data Layer)
# ---------------------------------------------------------
elif portal_choice == "Infrastructure & Data Lake":
  st.title("Infrastructure & Data Lake")
  st.markdown(
      "مراجعة سجلات الاتصال، بوابة التوافقية (HL7 / FHIR Gateway)، وحالة"
      " التخزين الآمن."
  )

  tab1, tab2 = st.tabs(["HL7 / FHIR Integration Gateway", "Secure Data Lake Logs"])

  with tab1:
    st.subheader("حالة ربط السجلات الطبية الإلكترونية (EHR/EMR)")
    st.code(
        """
        [STATUS: ONLINE]
        - Gateway Protocol: HL7 FHIR R4 API
        - Connection Endpoint: https://hospital-fhir-gateway.internal/api/v1
        - Active Transactions: 142 req/sec
        - Encryption: TLS 1.3 Active
        """,
        language="text",
    )

  with tab2:
    st.subheader("سجلات النظام المركزية (Audit Logs)")
    audit_data = pd.DataFrame({
        "Timestamp": [
            "2026-06-06 10:15:02",
            "2026-06-06 10:18:40",
            "2026-06-06 10:22:11",
        ],
        "Event_Type": [
            "Patient Check-in",
            "AI Route Calculation",
            "Queue Update",
        ],
        "Source_Layer": [
            "Presentation Layer",
            "Core AI Engine",
            "Integration Layer",
        ],
        "Status": ["Success", "Optimized", "Synced"],
    })
    st.dataframe(audit_data, use_container_width=True)
