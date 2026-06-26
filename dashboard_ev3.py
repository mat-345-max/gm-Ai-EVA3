"""
Dashboard EV3 — Observabilidad del Agente EV2
GM-COMPONENTS · Streamlit
Correr con: streamlit run dashboard_ev3.py
"""

import time
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

# ── Configuración ─────────────────────────────────────────────────
PROXY_URL = "http://localhost:8787/api/observability"
AUTO_REFRESH_SECS = 30

st.set_page_config(
    page_title="EV3 — Observabilidad GM AI",
    page_icon="🔍",
    layout="wide",
)

# ── Estilos ───────────────────────────────────────────────────────
st.markdown("""
<style>
  .kpi-box { background:#1e1e2e; border-radius:12px; padding:20px 16px;
             text-align:center; border:1px solid #333; }
  .kpi-value { font-size:2rem; font-weight:700; color:#a78bfa; line-height:1; }
  .kpi-label { font-size:0.72rem; text-transform:uppercase;
               letter-spacing:.08em; opacity:.6; margin-top:4px; }
  .section-title { font-size:.8rem; font-weight:600; text-transform:uppercase;
                   letter-spacing:.08em; opacity:.5; margin:24px 0 8px; }
  .badge-ok     { background:#1a3a2a; color:#2dd36f; padding:2px 8px;
                  border-radius:20px; font-size:.72rem; font-weight:700; }
  .badge-error  { background:#3a1a1a; color:#eb445a; padding:2px 8px;
                  border-radius:20px; font-size:.72rem; font-weight:700; }
  .badge-blocked{ background:#3a2e10; color:#ffc409; padding:2px 8px;
                  border-radius:20px; font-size:.72rem; font-weight:700; }
  .alert-warn   { background:#2a2410; border-left:3px solid #ffc409;
                  padding:10px 14px; border-radius:6px; margin:6px 0; }
  .alert-ok     { background:#102a18; border-left:3px solid #2dd36f;
                  padding:10px 14px; border-radius:6px; margin:6px 0; }
  .alert-error  { background:#2a1010; border-left:3px solid #eb445a;
                  padding:10px 14px; border-radius:6px; margin:6px 0; }
            .log-terminal { background:#0d1117; border:1px solid #2a2a3a; border-radius:10px;
                  overflow:hidden; font-family:'Courier New', monospace; }
  .log-terminal-header { background:rgba(255,255,255,.04); padding:8px 14px;
                  font-size:.72rem; color:#94a3b8; border-bottom:1px solid #222; }
  .log-terminal-body { padding:10px 14px; max-height:220px; overflow-y:auto; }
  .log-terminal-line { display:flex; gap:10px; font-size:.78rem; padding:3px 0;
                  white-space:nowrap; }
  .log-key { color:#64748b; min-width:90px; }
  .log-val { color:#33c8ff; font-weight:600; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────
def fetch(path: str):
    try:
        r = requests.get(f"{PROXY_URL}{path}", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def post(path: str, body: dict):
    try:
        r = requests.post(f"{PROXY_URL}{path}", json=body, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def kpi(label: str, value, col):
    col.markdown(
        f'<div class="kpi-box">'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def badge(text: str, kind: str) -> str:
    return f'<span class="badge-{kind}">{text}</span>'


# ── Header ────────────────────────────────────────────────────────
st.title("🔍 Observabilidad EV3 — GM AI Agents")
st.caption(f"Conectado a: `{PROXY_URL}` · Última actualización: {datetime.now().strftime('%H:%M:%S')}")

col_refresh, col_clear, col_auto = st.columns([1, 1, 4])
if col_refresh.button("🔄 Actualizar ahora"):
    st.rerun()

if col_clear.button("🗑 Limpiar logs"):
    try:
        requests.delete(f"{PROXY_URL}/logs", timeout=5)
        st.success("Logs limpiados.")
        time.sleep(1)
        st.rerun()
    except Exception as e:
        st.error(f"Error: {e}")

auto_refresh = col_auto.checkbox(f"Auto-refresh cada {AUTO_REFRESH_SECS}s", value=False)

st.divider()

# ── Carga de datos ────────────────────────────────────────────────
metrics_data = fetch("/metrics")
logs_data    = fetch("/logs/analysis")
security_data = fetch("/security/stats")

has_metrics = "summary" in metrics_data
has_logs    = "total_entries" in logs_data

# ══════════════════════════════════════════════════════════════════
# IL3.1 — Métricas de observabilidad
# ══════════════════════════════════════════════════════════════════
st.markdown('<p class="section-title">IL3.1 — Métricas de observabilidad</p>', unsafe_allow_html=True)

if not has_metrics:
    st.info("Sin datos aún. Realiza una consulta en Agentes EV2 y actualiza.")
else:
    s = metrics_data["summary"]
    total    = s.get("total_requests", 0)
    errors   = s.get("total_errors", 0)
    blocked  = s.get("total_blocked", 0)
    avg_ms   = s.get("avg_latency_ms", 0)
    min_ms   = s.get("min_latency_ms", 0)
    max_ms   = s.get("max_latency_ms", 0)
    success_rate = round((total - errors) / total * 100, 1) if total else 0
    error_rate   = round(errors / total * 100, 1) if total else 0

    c1, c2, c3, c4 = st.columns(4)
    kpi("Solicitudes",      total,              c1)
    kpi("Latencia promedio", f"{avg_ms:,.0f} ms", c2)
    kpi("Latencia mínima",  f"{min_ms:,.0f} ms", c3)
    kpi("Latencia máxima",  f"{max_ms:,.0f} ms", c4)

    c5, c6, c7, c8 = st.columns(4)
    kpi("Errores",      errors,             c5)
    kpi("Bloqueados",   blocked,            c6)
    kpi("Tasa de éxito", f"{success_rate}%", c7)
    kpi("Tasa de error", f"{error_rate}%",   c8)

    # Gráfico de latencia por llamada
    history = metrics_data.get("call_history", [])
    if history:
        st.markdown("#### Latencia por llamada (últimas 20)")
        df_hist = pd.DataFrame(history[:20])

        def agent_label(intent: str) -> str:
            intent = (intent or "").lower()
            if "rec" in intent:
                return "Recomendaciones"
            if "faq" in intent:
                return "FAQ"
            return intent.upper() if intent else "Desconocido"

        df_hist["Agente"] = df_hist["intent"].apply(agent_label)
        # Etiqueta única por llamada para que cada barra se vea por separado
        df_hist["Agente"] = df_hist["Agente"] + " #" + (df_hist.index + 1).astype(str)
        df_hist = df_hist.rename(columns={"duration_ms": "Latencia (ms)"})
        st.bar_chart(df_hist.set_index("Agente")["Latencia (ms)"])

        # Tabla historial
        with st.expander(f"Ver historial de llamadas ({len(history)})"):
            rows = []
            for c in history[:20]:
                estado = "BLOQUEADO" if c["blocked"] else ("OK" if c["success"] else "ERROR")
                rows.append({
                    "TraceID": c["trace_id"],
                    "Intent":  c["intent"],
                    "ms":      round(c["duration_ms"], 0),
                    "Estado":  estado,
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True)

st.divider()

# ══════════════════════════════════════════════════════════════════
# IL3.2 — Análisis de trazabilidad
# ══════════════════════════════════════════════════════════════════
st.markdown('<p class="section-title">IL3.2 — Análisis de trazabilidad</p>', unsafe_allow_html=True)

if not has_logs:
    st.info("Sin logs disponibles.")
else:
    c1, c2, c3, c4 = st.columns(4)
    kpi("Trazas únicas",      logs_data.get("unique_traces", 0),     c1)
    kpi("Trazas incompletas", logs_data.get("incomplete_traces", 0), c2)
    kpi("Inputs",             logs_data.get("total_inputs", 0),      c3)
    kpi("Outputs",            logs_data.get("total_outputs", 0),     c4)

    col_a, col_b = st.columns(2)
    with col_a:
     st.markdown("**Entradas en log**")
    log_lines = [
        ("INPUTS",     logs_data.get("total_inputs", 0)),
        ("OUTPUTS",    logs_data.get("total_outputs", 0)),
        ("ERRORES",    logs_data.get("total_errors", 0)),
        ("BLOQUEADOS", logs_data.get("total_blocked", 0)),
    ]

    rows_html = "".join(
        f'<div class="log-terminal-line">'
        f'<span class="log-key">[{label}]</span>'
        f'<span class="log-val">{value}</span>'
        f'</div>'
        for label, value in log_lines
    )

    st.markdown(
        f'<div class="log-terminal">'
        f'<div class="log-terminal-header">trace.log · entradas</div>'
        f'<div class="log-terminal-body">{rows_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    with col_b:
        st.markdown("**Estado de trazas**")
        incomplete = logs_data.get("incomplete_traces", 0)
        complete   = logs_data.get("unique_traces", 0) - incomplete
        if logs_data.get("unique_traces", 0) > 0:
            st.bar_chart(pd.Series({"Completas": complete, "Incompletas": incomplete}))

        incomplete_ids = logs_data.get("incomplete_trace_ids", [])
        if incomplete_ids:
            st.warning(f"TraceIDs incompletos: {', '.join(incomplete_ids)}")
        else:
            st.success("✓ No hay trazas incompletas")

    # Logs crudos
    with st.expander("Ver logs crudos (últimas 50 líneas)"):
        try:
            raw = requests.get(f"{PROXY_URL}/logs/raw", timeout=5).json()
            content = raw.get("content", "")
            if content:
                st.code(content[-3000:], language="text")
            else:
                st.info("Log vacío.")
        except Exception as e:
            st.error(f"Error: {e}")

st.divider()

# ══════════════════════════════════════════════════════════════════
# IL3.3 — Seguridad y uso responsable
# ══════════════════════════════════════════════════════════════════
st.markdown('<p class="section-title">IL3.3 — Seguridad y uso responsable</p>', unsafe_allow_html=True)

col_sec1, col_sec2 = st.columns([2, 1])

with col_sec1:
    st.markdown("#### Validador de prompts")
    test_input = st.text_area(
        "Ingresa un texto para verificar si sería bloqueado",
        placeholder="Ejemplo: como puedo hackear un sistema",
        height=80,
    )
    if st.button("🛡 Probar seguridad", disabled=not test_input.strip()):
        with st.spinner("Verificando..."):
            result = post("/test-run", {
                "session_id": "ev3-streamlit-sec",
                "user_message": test_input,
                "expected_keywords": [],
                "metadata": {}
            })
        if "error" in result:
            st.error(f"Error: {result['error']}")
        elif result.get("blocked"):
            st.error(f"🚫 BLOQUEADO — {result.get('block_reason', '')}")
        else:
            st.success(f"✅ PERMITIDO — {result.get('answer', '')[:120]}")

with col_sec2:
    st.markdown("#### Patrones activos")
    if "error" not in security_data:
        total_pat = security_data.get("total_patterns", 0)
        st.metric("Patrones de bloqueo", total_pat)
        with st.expander("Ver patrones"):
            for p in security_data.get("patterns", []):
                st.code(p, language="text")
        st.caption(security_data.get("ethical_disclaimer", ""))
    else:
        st.error("No se pudo cargar info de seguridad.")

st.divider()

# ══════════════════════════════════════════════════════════════════
# IL3.4 — Propuesta de mejoras
# ══════════════════════════════════════════════════════════════════
st.markdown('<p class="section-title">IL3.4 — Análisis y propuesta de mejoras</p>', unsafe_allow_html=True)

if has_metrics:
    s = metrics_data["summary"]
    avg_ms  = s.get("avg_latency_ms", 0)
    errors  = s.get("total_errors", 0)
    blocked = s.get("total_blocked", 0)
    total   = s.get("total_requests", 0)

    col_m1, col_m2 = st.columns(2)

    with col_m1:
        st.markdown("**Latencia**")
        if avg_ms > 10000:
            st.markdown('<div class="alert-error">✗ Latencia crítica (>10s). Considerar timeout o caché agresivo.</div>', unsafe_allow_html=True)
        elif avg_ms > 5000:
            st.markdown(f'<div class="alert-warn">⚠ Latencia alta ({avg_ms:,.0f} ms). Revisar tool faq_lookup o agregar caché de embeddings.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="alert-ok">✓ Latencia aceptable ({avg_ms:,.0f} ms).</div>', unsafe_allow_html=True)

        st.markdown("**Errores**")
        if errors > 0:
            error_pct = round(errors / total * 100, 1) if total else 0
            st.markdown(f'<div class="alert-error">✗ {errors} errores ({error_pct}%). Revisar logs IL3.2 para identificar el intent fallido.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert-ok">✓ Sin errores en esta sesión.</div>', unsafe_allow_html=True)

        st.markdown("**Seguridad**")
        if blocked > 0:
            st.markdown(f'<div class="alert-warn">🛡 {blocked} prompts bloqueados. Filtros éticos activos y funcionando.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert-ok">✓ Sin intentos de prompt malicioso detectados.</div>', unsafe_allow_html=True)

    with col_m2:
        st.markdown("**Recomendaciones técnicas**")
        recs = []
        if avg_ms > 5000:
            recs.append("🔧 Agregar caché de respuestas para intents frecuentes (ej. Redis).")
            recs.append("🔧 Evaluar compresión del contexto enviado al LLM.")
        if errors > 0:
            recs.append("🔧 Implementar retry automático con backoff exponencial.")
            recs.append("🔧 Agregar fallback de respuesta cuando el tool falla.")
        if blocked > 0:
            recs.append("🔧 Expandir lista de patrones bloqueados con ejemplos reales.")
            recs.append("🔧 Loguear IP/sesión de origen de prompts maliciosos.")
        if not recs:
            recs.append("✅ Sistema estable. Sin mejoras urgentes detectadas.")

        for r in recs:
            st.markdown(f"- {r}")

        st.markdown("**Escalabilidad**")
        st.markdown("""
- Separar el agente FAQ del de Recomendación en microservicios independientes.
- Agregar health-check endpoint `/health` para monitoreo continuo.
- Implementar rate limiting por sesión para prevenir abuso.
        """)
else:
    st.info("Realiza consultas en Agentes EV2 para ver el análisis de mejoras.")

# ── Auto-refresh ──────────────────────────────────────────────────
if auto_refresh:
    time.sleep(AUTO_REFRESH_SECS)
    st.rerun()
#streamlit run dashboard_ev3.py#