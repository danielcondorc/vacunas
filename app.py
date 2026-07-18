from __future__ import annotations

from datetime import date, timedelta
from io import BytesIO

import pandas as pd
import streamlit as st
from dateutil.relativedelta import relativedelta

st.set_page_config(
    page_title="Calendario de vacunación infantil - Perú",
    page_icon="💉",
    layout="wide",
)

# Esquema nacional publicado por el Ministerio de Salud del Perú y actualizado
# en gob.pe el 7 de julio de 2026. Las ventanas usadas por esta aplicación son
# operativas para seguimiento: desde la edad objetivo hasta antes del siguiente
# mes de vida, salvo vacunas del recién nacido. No sustituyen la evaluación del
# establecimiento de salud ni las reglas de recuperación de esquemas atrasados.
VACCINES = [
    {"id": "bcg", "edad": "Recién nacido", "target_months": 0, "window_end_months": 1, "vacuna": "BCG", "dosis": "Dosis única", "detalle": "Formas graves de tuberculosis"},
    {"id": "hvb_rn", "edad": "Recién nacido", "target_months": 0, "window_end_months": 1, "vacuna": "Hepatitis B (HVB)", "dosis": "Dosis única", "detalle": "Hepatitis B"},
    {"id": "nirsevimab", "edad": "Recién nacido", "target_months": 0, "window_end_months": 1, "vacuna": "Nirsevimab (VRS)", "dosis": "Dosis única", "detalle": "Protección frente al virus respiratorio sincitial"},
    {"id": "hexa_1", "edad": "2 meses", "target_months": 2, "window_end_months": 3, "vacuna": "Hexavalente", "dosis": "1.ª dosis", "detalle": "Difteria, tétanos, tos ferina, hepatitis B, polio y Hib"},
    {"id": "rota_1", "edad": "2 meses", "target_months": 2, "window_end_months": 3, "vacuna": "Rotavirus", "dosis": "1.ª dosis", "detalle": "Diarrea grave por rotavirus"},
    {"id": "neumo_1", "edad": "2 meses", "target_months": 2, "window_end_months": 3, "vacuna": "Antineumocócica", "dosis": "1.ª dosis", "detalle": "Neumonía, meningitis y otitis"},
    {"id": "meningo_1", "edad": "2 meses", "target_months": 2, "window_end_months": 3, "vacuna": "Meningococo*", "dosis": "1.ª dosis", "detalle": "Prioritaria en prematuros y niños que viven con VIH"},
    {"id": "hexa_2", "edad": "4 meses", "target_months": 4, "window_end_months": 5, "vacuna": "Hexavalente", "dosis": "2.ª dosis", "detalle": "Difteria, tétanos, tos ferina, hepatitis B, polio y Hib"},
    {"id": "rota_2", "edad": "4 meses", "target_months": 4, "window_end_months": 5, "vacuna": "Rotavirus", "dosis": "2.ª dosis", "detalle": "Diarrea grave por rotavirus"},
    {"id": "neumo_2", "edad": "4 meses", "target_months": 4, "window_end_months": 5, "vacuna": "Antineumocócica", "dosis": "2.ª dosis", "detalle": "Neumonía, meningitis y otitis"},
    {"id": "meningo_2", "edad": "4 meses", "target_months": 4, "window_end_months": 5, "vacuna": "Meningococo*", "dosis": "2.ª dosis", "detalle": "Prioritaria en prematuros y niños que viven con VIH"},
    {"id": "hexa_3", "edad": "6 meses", "target_months": 6, "window_end_months": 7, "vacuna": "Hexavalente", "dosis": "3.ª dosis", "detalle": "Difteria, tétanos, tos ferina, hepatitis B, polio y Hib"},
    {"id": "influenza_1", "edad": "6 meses", "target_months": 6, "window_end_months": 7, "vacuna": "Influenza pediátrica", "dosis": "1.ª dosis", "detalle": "Influenza estacional"},
    {"id": "influenza_2", "edad": "7 meses", "target_months": 7, "window_end_months": 8, "vacuna": "Influenza pediátrica", "dosis": "2.ª dosis", "detalle": "Influenza estacional"},
    {"id": "spr_1", "edad": "12 meses", "target_months": 12, "window_end_months": 13, "vacuna": "SPR", "dosis": "1.ª dosis", "detalle": "Sarampión, paperas y rubéola"},
    {"id": "neumo_3", "edad": "12 meses", "target_months": 12, "window_end_months": 13, "vacuna": "Antineumocócica", "dosis": "3.ª dosis/refuerzo", "detalle": "Neumonía, meningitis y otitis"},
    {"id": "varicela", "edad": "12 meses", "target_months": 12, "window_end_months": 13, "vacuna": "Varicela", "dosis": "Dosis única", "detalle": "Varicela y sus complicaciones"},
    {"id": "influenza_12", "edad": "12 meses", "target_months": 12, "window_end_months": 13, "vacuna": "Influenza pediátrica", "dosis": "Dosis anual", "detalle": "Influenza estacional"},
    {"id": "amarilica", "edad": "15 meses", "target_months": 15, "window_end_months": 16, "vacuna": "Antiamarílica (AMA)", "dosis": "Dosis única", "detalle": "Fiebre amarilla"},
    {"id": "hepa", "edad": "15 meses", "target_months": 15, "window_end_months": 16, "vacuna": "Hepatitis A", "dosis": "Dosis única", "detalle": "Hepatitis A"},
    {"id": "penta_18", "edad": "18 meses", "target_months": 18, "window_end_months": 19, "vacuna": "Pentavalente", "dosis": "Refuerzo", "detalle": "DPT, hepatitis B y Hib"},
    {"id": "polio_18", "edad": "18 meses", "target_months": 18, "window_end_months": 19, "vacuna": "Antipolio (IPV/APO)", "dosis": "1.er refuerzo", "detalle": "Poliomielitis"},
    {"id": "spr_2", "edad": "18 meses", "target_months": 18, "window_end_months": 19, "vacuna": "SPR", "dosis": "2.ª dosis", "detalle": "Sarampión, paperas y rubéola"},
    {"id": "influenza_24", "edad": "2 años", "target_months": 24, "window_end_months": 36, "vacuna": "Influenza pediátrica", "dosis": "Dosis anual", "detalle": "Influenza estacional durante el segundo año"},
    {"id": "influenza_36", "edad": "3 años", "target_months": 36, "window_end_months": 48, "vacuna": "Influenza pediátrica", "dosis": "Dosis anual", "detalle": "Influenza estacional durante el tercer año"},
    {"id": "influenza_48", "edad": "4 años", "target_months": 48, "window_end_months": 60, "vacuna": "Influenza pediátrica", "dosis": "Dosis anual", "detalle": "Influenza estacional durante el cuarto año"},
    {"id": "dpt_48", "edad": "4 años", "target_months": 48, "window_end_months": 60, "vacuna": "DPT", "dosis": "2.º refuerzo", "detalle": "Difteria, tos ferina y tétanos"},
    {"id": "polio_48", "edad": "4 años", "target_months": 48, "window_end_months": 60, "vacuna": "Antipolio oral (APO)", "dosis": "2.º refuerzo", "detalle": "Poliomielitis"},
]


def months_and_days_between(start: date, end: date) -> tuple[int, int]:
    rd = relativedelta(end, start)
    return rd.years * 12 + rd.months, rd.days


def format_age(start: date, end: date) -> str:
    if end < start:
        return "Fecha anterior al nacimiento"
    rd = relativedelta(end, start)
    parts = []
    if rd.years:
        parts.append(f"{rd.years} año{'s' if rd.years != 1 else ''}")
    if rd.months:
        parts.append(f"{rd.months} mes{'es' if rd.months != 1 else ''}")
    if rd.days or not parts:
        parts.append(f"{rd.days} día{'s' if rd.days != 1 else ''}")
    return ", ".join(parts)


def expected_dates(birth_date: date, item: dict) -> tuple[date, date]:
    start = birth_date + relativedelta(months=item["target_months"])
    end_exclusive = birth_date + relativedelta(months=item["window_end_months"])
    return start, end_exclusive - timedelta(days=1)


def evaluate(item: dict, birth_date: date, application_date: date | None, today: date) -> tuple[str, str]:
    start, end = expected_dates(birth_date, item)

    if application_date:
        if application_date < birth_date:
            return "🔴 Fecha inválida", "La fecha registrada es anterior al nacimiento."
        if application_date > today:
            return "🔴 Fecha inválida", "La fecha registrada está en el futuro."
        if application_date < start:
            return "🟠 Aplicación anticipada", f"Se registró antes del rango operativo esperado ({start:%d/%m/%Y}–{end:%d/%m/%Y}). Requiere verificación profesional."
        if application_date <= end:
            return "🟢 Aplicada en rango", f"Aplicada dentro del rango operativo esperado ({start:%d/%m/%Y}–{end:%d/%m/%Y})."
        return "🟡 Aplicada tardíamente", f"Se registró después del rango operativo esperado ({start:%d/%m/%Y}–{end:%d/%m/%Y}). No repetir ni omitir dosis sin indicación profesional."

    if today < start:
        return "⚪ Próxima", f"Fecha esperada desde {start:%d/%m/%Y}."
    if today <= end:
        return "🔵 En periodo esperado", f"Puede corresponder su aplicación entre {start:%d/%m/%Y} y {end:%d/%m/%Y}."
    return "🔴 Pendiente / fuera de rango", f"No hay fecha registrada y el rango operativo terminó el {end:%d/%m/%Y}. Acudir al establecimiento de salud."


st.title("💉 Calendario de vacunación infantil del Perú")
st.caption("Seguimiento para niñas y niños menores de 5 años · Esquema MINSA actualizado al 7 de julio de 2026")

with st.sidebar:
    st.header("Datos del niño o niña")
    birth_date = st.date_input(
        "Fecha de nacimiento",
        value=None,
        max_value=date.today(),
        format="DD/MM/YYYY",
    )
    sex = st.selectbox("Sexo", ["Seleccione", "Femenino", "Masculino"])
    birth_weight = st.number_input(
        "Peso al nacer (kg)",
        min_value=0.30,
        max_value=8.00,
        value=None,
        step=0.01,
        format="%.2f",
        placeholder="Ej.: 3.25",
    )
    st.divider()
    st.info("Los datos permanecen en la sesión actual. Esta versión no usa una base de datos ni envía información a un servidor externo.")

if not birth_date:
    st.info("Ingrese la fecha de nacimiento para generar el calendario personalizado.")
    st.stop()

if birth_date > date.today():
    st.error("La fecha de nacimiento no puede estar en el futuro.")
    st.stop()

age_months, age_days = months_and_days_between(birth_date, date.today())
if age_months >= 60:
    st.warning("La aplicación está diseñada para menores de 5 años. Se mostrará el historial esperado hasta los 4 años.")

c1, c2, c3 = st.columns(3)
c1.metric("Edad actual", format_age(birth_date, date.today()))
c2.metric("Sexo", sex if sex != "Seleccione" else "No registrado")
c3.metric("Peso al nacer", f"{birth_weight:.2f} kg" if birth_weight is not None else "No registrado")

if birth_weight is not None:
    if birth_weight < 2.5:
        st.warning("El peso registrado es menor de 2.5 kg. Algunas indicaciones pueden depender de prematuridad, condición clínica y evaluación profesional.")
    elif birth_weight > 4.0:
        st.info("El peso registrado es mayor de 4.0 kg. Consérvelo como antecedente y confirme cualquier indicación especial con el personal de salud.")

st.subheader("Registro de vacunas")
st.write("Registre la fecha que aparece en el carné. Las alertas comparan la edad al vacunarse con una ventana operativa de seguimiento.")

records = []
for group_age in dict.fromkeys(item["edad"] for item in VACCINES):
    with st.expander(group_age, expanded=group_age in {"Recién nacido", "2 meses"}):
        group_items = [item for item in VACCINES if item["edad"] == group_age]
        for item in group_items:
            start, end = expected_dates(birth_date, item)
            col1, col2, col3 = st.columns([2.5, 1.4, 3.1])
            with col1:
                st.markdown(f"**{item['vacuna']} — {item['dosis']}**")
                st.caption(item["detalle"])
            with col2:
                application_date = st.date_input(
                    "Fecha aplicada",
                    value=None,
                    min_value=birth_date,
                    max_value=date.today(),
                    key=f"date_{item['id']}",
                    format="DD/MM/YYYY",
                    label_visibility="visible",
                )
            status, message = evaluate(item, birth_date, application_date, date.today())
            with col3:
                st.markdown(f"**{status}**")
                st.caption(message)

            records.append(
                {
                    "Edad programada": item["edad"],
                    "Vacuna": item["vacuna"],
                    "Dosis": item["dosis"],
                    "Inicio esperado": start.strftime("%d/%m/%Y"),
                    "Fin esperado": end.strftime("%d/%m/%Y"),
                    "Fecha aplicada": application_date.strftime("%d/%m/%Y") if application_date else "",
                    "Edad al aplicar": format_age(birth_date, application_date) if application_date else "",
                    "Estado": status.replace("🟢 ", "").replace("🟡 ", "").replace("🔴 ", "").replace("🟠 ", "").replace("🔵 ", "").replace("⚪ ", ""),
                    "Observación": message,
                }
            )
            st.divider()

results = pd.DataFrame(records)

st.subheader("Resumen")
status_counts = results["Estado"].value_counts()
r1, r2, r3, r4 = st.columns(4)
r1.metric("Aplicadas en rango", int(status_counts.get("Aplicada en rango", 0)))
r2.metric("Aplicadas tardíamente", int(status_counts.get("Aplicada tardíamente", 0)))
r3.metric("Pendientes vencidas", int(status_counts.get("Pendiente / fuera de rango", 0)))
r4.metric("En periodo esperado", int(status_counts.get("En periodo esperado", 0)))

st.dataframe(results, use_container_width=True, hide_index=True)

csv_data = results.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Descargar seguimiento en CSV",
    data=csv_data,
    file_name=f"vacunacion_{birth_date.isoformat()}.csv",
    mime="text/csv",
)

st.warning(
    "Esta herramienta es informativa. Una dosis aplicada fuera de la fecha programada no necesariamente debe repetirse. "
    "El personal de salud debe evaluar el carné, los intervalos mínimos, la edad, antecedentes clínicos y las normas de recuperación vigentes."
)
st.caption("* La vacuna contra meningococo se muestra porque el MINSA la indica prioritariamente para lactantes prematuros y niños que viven con VIH.")
st.markdown(
    "**Fuente oficial:** [Esquema Nacional de Inmunizaciones – Ministerio de Salud del Perú](https://www.gob.pe/22037-esquema-regular-de-vacunacion-por-etapas-de-vida-en-el-peru)"
)
