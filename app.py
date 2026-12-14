import streamlit as st
import pandas as pd
from src.database import init_db
from src.crm import create_lead,leads,lead,messages,add_message,update_lead,opt_out
from src.agent import answer
from src.followups import schedule
from src.reporting import dashboard_data,report_text,email_report
from src.evaluation import run_tests
from src.lead_scoring import score_lead, demo_conversion_prediction
from src.config import OPENAI_API_KEY,OPENAI_MODEL
init_db()
st.set_page_config(page_title="Calendly AI Sales Agent",page_icon="🤖",layout="wide")
st.title("🤖 Calendly AI Sales Agent")
st.caption("Conversational selling · RAG · CRM · Follow-ups · Analytics")
page=st.sidebar.radio("Workspace",["Sales conversation","Lead CRM","Follow-ups","Analytics & reports","AI evaluation"])
st.sidebar.write("Model:",OPENAI_MODEL)
st.sidebar.success("Database ready")
st.sidebar.info("LLM ready" if OPENAI_API_KEY else "Configure OPENAI_API_KEY in .env / deployment secrets")

if page=="Sales conversation":
    st.subheader("Lead intake")
    with st.expander("Create lead",expanded=not bool(leads())):
        with st.form("newlead"):
            name=st.text_input("Name*"); email=st.text_input("Email*"); company=st.text_input("Company")
            kind=st.selectbox("Customer segment",["Individual","Small business","Sales team","Enterprise","Other"])
            size=st.number_input("Team size",1,100000,1); need=st.text_area("Requirements")
            consent=st.checkbox("Customer explicitly consents to follow-up")
            submit=st.form_submit_button("Create lead")
            if submit:
                if not name.strip() or "@" not in email: st.error("Enter a name and valid email.")
                else:
                    lid=create_lead(name,email,company,kind,int(size),need,consent)
                    qualification = score_lead(business_type=kind, team_size=int(size), requirement=need, company=company)
                    disposition = "qualified" if qualification["score"] >= 70 else "nurture" if qualification["score"] >= 40 else "new"
                    update_lead(lid, score=qualification["score"], status=disposition)
                    st.success(f"Lead #{lid} created. Rule-based qualification: {qualification['score']}/100 ({qualification['band']}); initial disposition: {disposition}.")
                    st.rerun()
    all_leads=leads()
    if all_leads:
        options={f"#{x['id']} {x['name']} – {x['email']}":x["id"] for x in all_leads}
        selected=st.selectbox("Select lead",list(options)); lid=options[selected]; item=lead(lid)
        st.write(f"Disposition: **{item['status']}** · Consent: **{bool(item['consent'])}**")
        qualification = score_lead(business_type=item.get("business_type"), team_size=item.get("team_size"),
                                   requirement=item.get("requirement"), company=item.get("company"))
        q1, q2 = st.columns(2)
        q1.metric("Rule-based qualification", f"{qualification['score']}/100", qualification["band"].title())
        q2.metric("Qualification band", qualification["band"].upper())
        with st.expander("Why this lead received this score"):
            for reason in qualification["reasons"]: st.write("• " + reason)
        demo = demo_conversion_prediction(business_type=item.get("business_type"), team_size=item.get("team_size"),
                                          requirement=item.get("requirement"), company=item.get("company"))
        with st.expander("Experimental ML conversion model"):
            if demo:
                st.metric("Synthetic-model output", f"{demo['probability']:.1%}", demo["class"])
                st.warning(demo["warning"])
            else:
                st.info("Demo model not trained yet. Run: python scripts/train_model.py")
        if item["do_not_contact"]: st.error("Opt-out recorded. Follow-ups are disabled.")
        for m in messages(lid,30):
            with st.chat_message(m["role"]): st.markdown(m["content"])
        prompt=st.chat_input("Ask about requirements, plans, pricing or objections")
        if prompt:
            add_message(lid,"user",prompt)
            stop=any(x in prompt.lower() for x in ["do not contact","don't contact","stop contacting","unsubscribe","no more messages"])
            if stop:
                opt_out(lid); text="Your opt-out has been recorded and scheduled follow-ups cancelled."
            elif not OPENAI_API_KEY: text="AI is not configured. Add the API key to the private .env file."
            else:
                try:
                    text,meta=answer(lid,prompt,messages(lid,20))
                    st.caption(f"Latency {meta['latency_ms']:.0f} ms · estimated cost ${meta['cost_usd']:.5f}")
                except Exception as exc:
                    text="I cannot complete that request right now. Please retry or request human assistance."
                    st.warning(f"Recoverable API error: {type(exc).__name__}")
            add_message(lid,"assistant",text); st.rerun()
        with st.expander("Sales disposition"):
            status=st.selectbox("Status",["new","qualified","nurture","converted","lost"],index=["new","qualified","nurture","converted","lost"].index(item["status"]))
            score=st.slider("Qualification score (override only when reviewed)",0,100,int(item["score"]))
            if st.button("Save disposition"): update_lead(lid,status=status,score=score); st.success("Saved.")
        if st.button("Record opt-out"): opt_out(lid); st.rerun()

elif page=="Lead CRM":
    st.subheader("Lead pipeline")
    df=pd.DataFrame(leads())
    if df.empty: st.info("No leads captured.")
    else:
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Export leads CSV",df.to_csv(index=False),"leads.csv","text/csv")

elif page=="Follow-ups":
    st.subheader("Consent-aware follow-up queue")
    eligible=[x for x in leads() if x["consent"] and not x["do_not_contact"]]
    if eligible:
        opts={f"#{x['id']} {x['name']}":x["id"] for x in eligible}
        with st.form("follow"):
            chosen=st.selectbox("Eligible customer",list(opts))
            days=st.selectbox("Due in days",[1,2,3,5,7,14],index=1)
            channel=st.selectbox("Channel",["email","phone","chat"])
            context=st.text_area("Context","Follow up on scheduling requirements.")
            go=st.form_submit_button("Queue follow-up")
            if go:
                try: schedule(opts[chosen],days,channel,context); st.success("Follow-up queued.")
                except Exception as e: st.error(str(e))
    else: st.info("No leads have valid follow-up consent.")
    st.caption("Queue only. External messages are not sent in this prototype.")

elif page=="Analytics & reports":
    d=dashboard_data(); cols=st.columns(4)
    cols[0].metric("Leads",d["total"]); cols[1].metric("Qualified",d["qualified"])
    cols[2].metric("Converted",d["converted"]); cols[3].metric("Conversion",f"{d['conversion']:.1%}")
    cols=st.columns(3); cols[0].metric("AI calls",len(d["runs"]))
    cols[1].metric("Avg latency",f"{d['avg_latency']:.0f} ms"); cols[2].metric("Estimated cost",f"${d['cost']:.4f}")
    if not d["leads"].empty: st.bar_chart(d["leads"]["status"].value_counts())
    report=report_text(); st.markdown(report)
    st.download_button("Download management report",report,"daily_management_report.md")
    if st.button("Email report (optional SMTP)"):
        try:
            ok,msg=email_report(report)
            st.success(msg) if ok else st.info(msg)
        except Exception as e: st.error(f"Delivery failed: {type(e).__name__}")

else:
    st.subheader("Retrieval evaluation smoke tests")
    st.caption("Small regression test set; not a statistically significant model benchmark.")
    if st.button("Run evaluation"):
        result=run_tests(); st.dataframe(pd.DataFrame(result),use_container_width=True)
        st.metric("Passed",f"{sum(x['passed'] for x in result)}/{len(result)}")
