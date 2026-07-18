# Calendario de vacunación infantil del Perú

Aplicación en Streamlit para registrar las fechas de vacunación de niñas y niños menores de 5 años y compararlas con el Esquema Nacional de Inmunizaciones del Ministerio de Salud del Perú.

## Funciones

- Registro de fecha de nacimiento, sexo y peso al nacer.
- Calendario personalizado con fechas esperadas.
- Registro de la fecha aplicada para cada vacuna.
- Alertas de aplicación anticipada, dentro del rango, tardía o pendiente.
- Resumen de estados y descarga en CSV.
- Esquema MINSA publicado en gob.pe y actualizado el 7 de julio de 2026.

## Archivos

```text
calendario_vacunacion_peru/
├── app.py
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml
```

## Ejecutar localmente

1. Instale Python 3.10 o superior.
2. Abra una terminal dentro de la carpeta del proyecto.
3. Cree y active un entorno virtual si lo desea.
4. Instale las dependencias:

```bash
pip install -r requirements.txt
```

5. Ejecute la aplicación:

```bash
streamlit run app.py
```

## Subir a GitHub

1. Cree un repositorio nuevo en GitHub.
2. Suba `app.py`, `requirements.txt`, `README.md` y la carpeta `.streamlit`.
3. Confirme que `requirements.txt` se encuentre en la raíz del repositorio.

## Publicar en Streamlit Community Cloud

1. Ingrese a Streamlit Community Cloud con su cuenta de GitHub.
2. Seleccione **Create app**.
3. Elija el repositorio y la rama principal.
4. En **Main file path**, escriba `app.py`.
5. Pulse **Deploy**.

## Criterio de alertas

La norma oficial indica edades programadas. Para hacer posible la alerta automática, esta aplicación usa una ventana operativa de seguimiento:

- Vacunas del recién nacido: desde el nacimiento hasta antes de cumplir 1 mes.
- Vacunas de 2, 4, 6, 7, 12, 15 y 18 meses: desde la edad indicada hasta antes del mes siguiente.
- Influenza anual y refuerzos de los 4 años: dentro del año de edad correspondiente.

Estas ventanas son una decisión funcional de la aplicación, no reemplazan los intervalos mínimos, edades máximas ni esquemas de recuperación definidos por el MINSA. Una dosis tardía no debe repetirse automáticamente.

## Fuente

- Ministerio de Salud del Perú. Esquema Nacional de Inmunizaciones: https://www.gob.pe/22037-esquema-regular-de-vacunacion-por-etapas-de-vida-en-el-peru
- Resolución Ministerial N.° 884-2022-MINSA y modificaciones posteriores: https://www.gob.pe/institucion/minsa/normas-legales/3642636-884-2022-minsa

## Aviso

Herramienta informativa. Ante una vacuna pendiente, aplicada anticipadamente o fuera de la fecha prevista, se debe revisar el carné en un establecimiento de salud.
