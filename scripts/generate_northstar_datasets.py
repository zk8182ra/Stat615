import csv
import math
import random
import shutil
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets"
ZIP = ROOT / "Northstar_Holdings_LLC_Module_Datasets.zip"
RNG = random.Random(6152027)

REGIONS = ["Northeast", "Southeast", "Midwest", "Southwest", "West"]
CHANNELS = ["Web", "Mobile App", "Store", "Marketplace"]
WAREHOUSES = ["Columbus DC", "Reno DC", "Atlanta DC"]
CARRIERS = ["Northstar Parcel", "RapidShip", "Regional Express"]
CATEGORIES = ["Outdoor Furniture", "Kitchen", "Lighting", "Storage", "Patio", "Tools"]
LOYALTY = ["None", "Silver", "Gold", "Platinum"]
BUSINESS_UNITS = ["Marketing", "Sales", "Finance", "Operations", "IT", "Engineering"]
START = date(2025, 1, 1)
DAYS = 730

def dstr(offset=None):
    return (START + timedelta(days=RNG.randrange(DAYS) if offset is None else offset)).isoformat()

def tsstr():
    day = START + timedelta(days=RNG.randrange(DAYS))
    return f"{day.isoformat()}T{RNG.randrange(24):02d}:{RNG.randrange(60):02d}:{RNG.randrange(60):02d}"

def cid(): return f"C{RNG.randrange(1, 50001):06d}"
def oid(): return f"O{RNG.randrange(1, 950001):07d}"
def sku(): return f"SKU-{RNG.choice(['OF','KT','LT','ST','PT','TL'])}-{RNG.randrange(1000,9999)}"
def money(low, high): return round(RNG.uniform(low, high), 2)
def yes(prob): return "Y" if RNG.random() < prob else "N"

def write_csv(filename, headers, count, row_func, module, business_area, use_case, methods):
    path = OUT / filename
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        for i in range(count):
            w.writerow(row_func(i))
    manifest.append([filename, count, module, business_area, use_case, methods])

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
manifest = []

write_csv(
    "module_01_company_overview_events.csv",
    ["event_id","event_ts","business_unit","event_type","channel","region","metric_value","customer_id","order_id","service_name"],
    30000,
    lambda i: [f"EVT{i+1:07d}",tsstr(),RNG.choice(BUSINESS_UNITS),RNG.choice(["order_created","campaign_sent","shipment_scanned","support_ticket","payment_review","deployment_event"]),RNG.choice(CHANNELS),RNG.choice(REGIONS),round(RNG.uniform(1,5000),2),cid(),oid(),RNG.choice(["storefront","checkout","fulfillment","customer_care","payments","recommendations"])],
    "Module 1 Company Overview","Enterprise","Understand Northstar activity by business unit, channel, region, and service.","Data dictionaries, counts, trends, descriptive charts"
)

def customer_row(i):
    join = START + timedelta(days=RNG.randrange(DAYS))
    orders = int(RNG.expovariate(1/7)) + 1
    value = round(orders * RNG.uniform(45,210),2)
    return [f"C{i+1:06d}",join.isoformat(),RNG.choice(REGIONS),RNG.choices(LOYALTY,[.46,.28,.18,.08])[0],yes(.78),RNG.choice(CHANNELS),RNG.choice(["18-24","25-34","35-44","45-54","55-64","65+"]),RNG.choice(["Single","Couple","Family","Shared household"]),RNG.randrange(0,365),orders,value]
write_csv(
    "module_02_customer_master.csv",
    ["customer_id","join_date","region","loyalty_tier","consent_email","preferred_channel","age_band","household_type","days_since_last_purchase","lifetime_orders","lifetime_value_usd"],
    50000, customer_row, "Module 2 Shared Company Data","Enterprise","Define customer grain and data quality before joining to transactions.","Data dictionaries, data types, key checks, missingness"
)

def kpi_row(i):
    day = START + timedelta(days=i % DAYS)
    unit = RNG.choice(BUSINESS_UNITS)
    orders = RNG.randrange(45,550)
    revenue = round(orders*RNG.uniform(55,165),2)
    return [day.isoformat(),unit,RNG.choice(REGIONS),RNG.choice(CHANNELS),orders,revenue,round(revenue*RNG.uniform(.28,.47),2),RNG.randrange(2,max(3,orders//9)),round(RNG.uniform(5,60),1),RNG.randrange(2,65),RNG.randrange(500,20000)]
write_csv(
    "module_03_business_kpis.csv",
    ["metric_date","business_unit","region","channel","orders","revenue_usd","gross_margin_usd","returns","avg_fulfillment_hours","support_tickets","website_sessions"],
    50000,kpi_row,"Module 3 Business Statistics","Cross functional","Describe distributions and relationships in sales, service, operations, and digital activity.","Summary statistics, charts, correlation, variation"
)

def messy_order(i):
    order_date = dstr()
    order_id = f"O{i+1:07d}" if RNG.random()>.025 else f"O{max(1,i-RNG.randrange(1,30)):07d}"
    ship = "" if RNG.random()<.06 else dstr(RNG.randrange(1,DAYS))
    delivery = "" if RNG.random()<.10 else dstr(RNG.randrange(2,DAYS))
    return [order_id,order_date,cid(),sku(),RNG.choice(CHANNELS),RNG.randrange(1,6),money(12,650),RNG.choice(["NONE","SPRING10","WELCOME15","VIP20",""]),RNG.choice(["Approved","Approved","Approved","Pending","Declined"]),RNG.choice(WAREHOUSES),ship,delivery,yes(.13),RNG.choice(["commerce","pos","marketplace"]),yes(.025),RNG.choices([0,1,2,3],[.80,.12,.06,.02])[0]]
write_csv(
    "module_04_order_data_quality.csv",
    ["order_id","order_date","customer_id","sku","channel","quantity","unit_price_usd","promotion_code","payment_status","warehouse","ship_date","delivery_date","return_flag","source_system","duplicate_indicator","missing_field_count"],
    65000,messy_order,"Module 4 Data Preparation","Operations and Sales","Prepare order data without leaking post-order outcomes into a model.","Cleaning, duplicate detection, missingness, leakage"
)

def marketing_row(i):
    prior_spend=money(0,1800); sessions=RNG.randrange(0,50); opened=RNG.random() < (.18 + .18*(prior_spend>400)); clicked=opened and RNG.random()<.36; converted=clicked and RNG.random()<.25
    return [f"CMP-{RNG.randrange(1,80):03d}",dstr(),cid(),RNG.choice(REGIONS),RNG.choices(LOYALTY,[.48,.28,.17,.07])[0],RNG.choice(["Email","SMS","Push","Paid Social"]),RNG.choice(["Value","Product","How To","Seasonal"]),prior_spend,sessions,int(opened),int(clicked),int(converted),round(money(25,420) if converted else 0,2),yes(.78)]
write_csv(
    "module_05_marketing_engagement.csv",
    ["campaign_id","send_date","customer_id","region","loyalty_tier","channel","message_variant","prior_90d_spend_usd","prior_sessions","opened","clicked","converted","order_value_usd","consent_email"],
    60000,marketing_row,"Module 5 Marketing and Customer Value","Marketing","Explore audiences, channels, and response patterns while separating association from causal lift.","EDA, feature thinking, segmentation hypotheses"
)

def forecast_row(i):
    day = START + timedelta(days=i % DAYS)
    dow=day.weekday(); holiday=int(day.month in (11,12) or (day.month==7 and day.day==4)); promo=int(RNG.random()<.22)
    inv=RNG.randrange(50,1200); base=30+holiday*55+promo*25+(12 if dow>=5 else 0)+RNG.gauss(0,12)
    units=max(1,int(base)); next_units=max(1,int(base+RNG.gauss(0,14)))
    return [day.isoformat(),sku(),RNG.choice(CATEGORIES),RNG.choice(REGIONS),RNG.choice(CHANNELS),units,round(units*RNG.uniform(30,180),2),promo,holiday,round(RNG.uniform(28,96),1),inv,next_units]
write_csv(
    "module_06_sales_forecast_history.csv",
    ["order_date","sku","category","region","channel","units_sold","net_revenue_usd","promotion_flag","holiday_flag","avg_temp_f","inventory_available","next_week_units_sold"],
    80000,forecast_row,"Module 6 Sales Forecasting","Sales","Estimate next-week category demand for sales and inventory attention.","Regression, baseline, MAE, RMSE, residuals"
)

def fulfillment_row(i):
    items=RNG.randrange(1,10); inv=RNG.randrange(0,900); weather=int(RNG.random()<.08); promise=RNG.choice([2,3,4,5]); risk=.05+.06*(items>6)+.18*(inv<30)+.22*weather
    late=int(RNG.random()<risk); hours=round((promise*24)*(RNG.uniform(.35,.82) if not late else RNG.uniform(1.02,1.85)),1)
    return [f"O{3000000+i:07d}",tsstr(),RNG.choice(WAREHOUSES),RNG.choice(CARRIERS),items,inv,RNG.choice(["Standard","Priority","Expedited"]),promise,weather,money(20,900),late,hours]
write_csv(
    "module_07_operations_fulfillment.csv",
    ["order_id","order_release_ts","warehouse","carrier","items_count","inventory_available","priority_tier","promise_days","weather_disruption","order_value_usd","late_fulfillment_label","actual_fulfillment_hours"],
    80000,fulfillment_row,"Module 7 Operations Classification","Operations","Prioritize released orders that may miss a fulfillment promise.","Classification, confusion matrix, precision, recall"
)

def finance_row(i):
    value=money(15,1100); prev=RNG.randrange(0,9); match=yes(.93); trust=RNG.randrange(5,101); days=RNG.randrange(0,91)
    risk=.025+.08*(prev>=5)+.10*(match=="N")+.08*(trust<30)+.07*(days<3)
    return [f"REV{i+1:07d}",dstr(),cid(),oid(),RNG.choice(["Credit Card","Digital Wallet","Store Card","Gift Card"]),value,RNG.choice(["Damaged","Wrong Item","No Longer Needed","Late Delivery","Other"]),days,prev,match,trust,int(RNG.random()<risk)]
write_csv(
    "module_08_finance_review_queue.csv",
    ["review_id","event_date","customer_id","order_id","payment_method","order_value_usd","return_reason","days_to_return","previous_returns","shipping_address_match","device_trust_score","chargeback_review_label"],
    65000,finance_row,"Module 8 Finance and Risk Review","Finance","Allocate a limited human review queue for returns and payment events.","Trees, ensembles, review queues, explainability"
)

def validation_row(i):
    items=RNG.randrange(1,10); inv=RNG.randrange(0,900); weather=int(RNG.random()<.08); promise=RNG.choice([2,3,4,5]); late=int(RNG.random() < (.05+.06*(items>6)+.18*(inv<30)+.22*weather)); hours=round((promise*24)*(RNG.uniform(.4,.85) if not late else RNG.uniform(1.01,1.8)),1)
    return [f"O{4000000+i:07d}",dstr(),RNG.choice(WAREHOUSES),items,RNG.choice(["Standard","Priority","Expedited"]),promise,inv,RNG.choice(CARRIERS),late,hours,RNG.choice(["2026Q3","2026Q4"])]
write_csv(
    "module_09_validation_holdout.csv",
    ["order_id","order_release_date","warehouse","items_count","priority_tier","promise_days","inventory_available","carrier","late_fulfillment_label","actual_fulfillment_hours","holdout_period"],
    75000,validation_row,"Module 9 Validation and Thresholds","Operations and Finance","Compare models honestly on held-out future periods and choose a decision threshold.","Time split, ROC AUC, calibration, error analysis"
)

def segment_row(i):
    freq=max(1,int(RNG.expovariate(1/6))); avg=money(28,320); monetary=round(freq*avg*RNG.uniform(.8,1.25),2); return_rate=round(min(.8,RNG.betavariate(1.4,8)),3)
    return [f"C{200000+i:06d}","2026-12",RNG.randrange(0,365),freq,monetary,avg,round(RNG.random()*.65,3),round(RNG.random(),3),RNG.randrange(0,80),return_rate,RNG.choice(["High Value","Engaged Value","Seasonal","New","At Risk"])]
write_csv(
    "module_10_customer_segmentation.csv",
    ["customer_id","analysis_month","recency_days","frequency_12m","monetary_12m_usd","avg_order_value_usd","discount_share","email_engagement_score","web_sessions","return_rate","segment_seed"],
    70000,segment_row,"Module 10 Marketing Segmentation","Marketing","Group customer purchase and engagement patterns for communications and service planning.","K-means, scaling, cluster profiling"
)

def patterns_row(i):
    domain="Sales" if RNG.random()<.68 else "IT"; ts=tsstr(); quantity=RNG.randrange(0,6) if domain=="Sales" else 0; severity=RNG.choice(["Low","Medium","High","Critical"]) if domain=="IT" else "None"; response=RNG.randrange(50,2500) if domain=="IT" else 0; errors=max(0,int(RNG.gauss(2,4))) if domain=="IT" else 0
    return [f"PAT{i+1:07d}",ts,domain,RNG.choice(["basket_event","return_event","checkout_error","service_alert","ticket_created"]),sku() if domain=="Sales" else RNG.choice(["checkout-api","catalog-api","search","identity","order-router"]),cid() if domain=="Sales" else "",f"S{RNG.randrange(1,900000):07d}",quantity,severity,response,errors,f"L{RNG.randrange(1,200000):07d}"]
write_csv(
    "module_11_sales_it_patterns.csv",
    ["event_id","event_ts","domain","event_category","item_or_service_id","customer_id","session_id","quantity","severity","response_ms","error_count","linked_event_id"],
    75000,patterns_row,"Module 11 Associations and IT Anomalies","Sales and IT","Find product bundles and unusual ticket or service patterns worth investigating.","Association rules, anomaly detection, triage"
)

TEMPLATES = [
    ("Product knowledge","Marketing","Product guidance for {category} shoppers. Verify current promotion and inventory status before customer use."),
    ("Support category","Operations","Ticket category {topic}: use approved resolution steps and escalate orders with a delivery promise at risk."),
    ("Engineering runbook","Engineering","Service {topic} runbook: review error trends, deployment version, and rollback criteria before changing production."),
    ("Finance policy","Finance","Return review policy for {topic}. A risk score creates a review task and never an automatic customer denial."),
]
def knowledge_row(i):
    title_type,unit,text=TEMPLATES[i%len(TEMPLATES)]; cat=RNG.choice(CATEGORIES); topic=RNG.choice(["checkout-api","late delivery","return request","seasonal campaign",cat])
    return [f"DOC{i+1:06d}",dstr(),title_type,unit,f"{title_type} {topic}",text.format(category=cat,topic=topic),"Y", "N",topic,RNG.choice(["Approved","Approved","Reviewed","Draft"])]
write_csv(
    "module_12_ai_knowledge_articles.csv",
    ["doc_id","doc_date","source_type","business_unit","title","content_text","approved_for_ai","contains_sensitive_data","topic","quality_status"],
    30000,knowledge_row,"Module 12 AI for Internal Knowledge Work","Marketing Operations Finance Engineering","Practice text features, retrieval, AI verification, and access control using approved internal knowledge articles.","Text features, embeddings concepts, retrieval, LLM evaluation"
)

def cloud_row(i):
    quantity=RNG.randrange(1,6); net=round(quantity*RNG.uniform(20,360),2)
    return [f"ING{i+1:08d}",tsstr(),oid(),cid(),sku(),RNG.choice(REGIONS),RNG.choice(CHANNELS),RNG.choice(WAREHOUSES),quantity,net,RNG.choice(["Released","Picked","Shipped","Delivered","Returned"]),f"BATCH-{RNG.randrange(1,400):04d}",RNG.choice(["commerce","pos","marketplace","service_bus"])]
write_csv(
    "module_13_cloud_fact_orders.csv",
    ["event_id","event_ts","order_id","customer_id","sku","region","channel","warehouse","quantity","net_revenue_usd","fulfillment_status","ingestion_batch_id","source_system"],
    90000,cloud_row,"Module 13 Cloud Business Analytics","Enterprise Data","Query a governed Northstar warehouse extract and document lineage, cost, and permissions.","SQL, cloud notebooks, reproducibility, lineage"
)

def governance_row(i):
    unit=RNG.choice(BUSINESS_UNITS); impact=RNG.choice(["Low","Moderate","High"]); risk=RNG.choice(["Low","Medium","High"])
    return [f"GOV{i+1:07d}",unit,RNG.choice(["campaign audience","inventory forecast","review queue","fulfillment risk","incident alert","release monitor"]),RNG.choice(["Internal","Confidential","Sensitive"]),RNG.choice(["Granted","Not required","Withdrawn"]),RNG.choice(["Analyst","Manager","Service Account","Executive"]),RNG.choice(["Rank","Flag","Forecast","Segment","Summarize"]),impact,yes(.82),risk,RNG.choice([30,90,180,365,730]),RNG.choice(["Approved","Approved with conditions","Needs review","Rejected"])]
write_csv(
    "module_14_governance_cases.csv",
    ["case_id","business_unit","use_case","data_classification","consent_status","access_role","model_output","decision_impact","human_review_required","bias_risk_level","retention_days","governance_status"],
    40000,governance_row,"Module 14 Governance Across Business Units","Enterprise Governance","Evaluate privacy, access, fairness, human-review, and retention controls for Northstar use cases.","Governance, risk assessment, responsible AI"
)

def decision_row(i):
    unit=RNG.choice(BUSINESS_UNITS); impact=round(RNG.uniform(-10000,180000),2); pred=round(RNG.uniform(.05,.95),3)
    return [f"DEC{i+1:07d}",dstr(),unit,RNG.choice(["Spring campaign","Category replenishment","Return review staffing","Carrier escalation","Incident staffing","Checkout release"]),RNG.choice(["Conversion rate","Revenue","Review precision","On-time fulfillment","Mean time to detect","Checkout latency"]),pred,RNG.choice(["Low","Moderate","High"]),impact,RNG.choice(["Run experiment","Increase attention","Queue for review","Escalate","Monitor","Pause"]),RNG.choice(["Marketing Director","VP Sales","Controller","Operations Director","IT Manager","Engineering Director"]),RNG.choice(["Conversion lift","Forecast error","False positives","Late rate","Alert rate","Error rate"]),RNG.choice(["Open","Approved","Monitor","Deferred"])]
write_csv(
    "module_15_executive_decisions.csv",
    ["decision_id","week_start","business_unit","initiative","baseline_metric","model_prediction","confidence_band","expected_impact_usd","recommended_action","owner","monitoring_metric","decision_status"],
    50000,decision_row,"Module 15 Executive Action","Cross functional","Translate analysis into a recommendation, uncertainty statement, owner, and monitoring plan.","Decision framing, communication, monitoring"
)

def studio_row(i):
    base=RNG.choice(["Linear Regression","Logistic Regression","Decision Tree","Rule Baseline"]); cand=RNG.choice(["Random Forest","Gradient Boosted Trees","K Means","Isolation Forest"])
    return [f"ENG{i+1:07d}",RNG.choice(BUSINESS_UNITS),RNG.choice(["Marketing VP","Sales Director","Controller","Operations Director","IT Manager","Engineering Director"]),f"Q{RNG.randrange(1,300):04d}",RNG.choice(["v1.0","v1.1","v1.2"]),base,cand,RNG.choice(["MAE","RMSE","Precision","Recall","ROC AUC","Silhouette Score"]),round(RNG.uniform(.18,.94),3),RNG.choice(["Limited historical period","Potential reporting bias","Class imbalance","Missing inventory snapshot","No causal comparison"]),RNG.choice(["Why this model?","What could go wrong?","Who is affected?","How will this be monitored?"]),yes(.36)]
write_csv(
    "module_16_consulting_studio.csv",
    ["engagement_id","business_unit","client_role","question_id","dataset_version","baseline_model","candidate_model","primary_metric","metric_value","limitation","stakeholder_question","revision_required"],
    45000,studio_row,"Module 16 Senior Consultant Studio","Consulting","Practice client-ready explanation, evidence review, and revision planning.","Peer critique, consulting communication, model comparison"
)

def briefing_row(i):
    unit=RNG.choice(BUSINESS_UNITS)
    return [f"BRF{i+1:07d}",unit,RNG.choice(["CMO","VP Sales","Controller","COO","CIO","VP Engineering"]),f"REC{RNG.randrange(1,60000):06d}",RNG.choice(["Exploratory","Moderate","Strong"]),round(RNG.uniform(-20000,220000),2),RNG.choice(["Low","Moderate","High"]),RNG.choice(["Marketing Ops","Sales Planning","Finance Operations","Fulfillment","IT Operations","Engineering Platform"]),RNG.choice(["Metric below threshold","Weekly review","Error spike","Cost overrun","Customer harm report"]),RNG.choice(["Draft","Approved","Revise"]),RNG.choice(["Assumptions","Cost","Risk","Timeline","Monitoring"])]
write_csv(
    "module_17_executive_briefings.csv",
    ["briefing_id","business_unit","executive_role","recommendation_id","evidence_strength","expected_impact_usd","risk_level","implementation_owner","monitoring_trigger","action_status","qanda_topic"],
    40000,briefing_row,"Module 17 Executive Briefings","Executive Consulting","Defend a recommendation, anticipated impact, risk, and handoff plan to functional leaders.","Executive communication, Q and A, risk tradeoffs"
)

def capstone_row(i):
    unit=RNG.choice(BUSINESS_UNITS); inv=RNG.randrange(0,900); items=RNG.randrange(1,9); late=int(RNG.random()<(.06+.15*(inv<30)+.05*(items>5))); review=int(RNG.random()<.045); demand=max(1,int(RNG.gauss(80,25)))
    return [f"CAP{i+1:07d}",unit,dstr(),cid(),oid(),sku(),RNG.choice(CHANNELS),RNG.choice(REGIONS),money(20,1000),round(RNG.random()*.4,3),inv,RNG.choice(WAREHOUSES),RNG.randrange(0,25),RNG.randrange(0,60),RNG.randrange(0,8),RNG.randrange(0,6),late,review,demand,max(0,int(RNG.gauss(3,5))),"Y",RNG.choice(["Monitor","Investigate","Forecast","Test","Escalate","No action"])]
write_csv(
    "module_18_senior_consultant_capstone.csv",
    ["capstone_case_id","business_unit","case_date","customer_id","order_id","sku","channel","region","order_value_usd","discount_pct","inventory_available","warehouse","prior_orders","web_sessions","service_tickets","returns_12m","late_fulfillment_label","review_label","next_week_demand","system_error_count","approved_for_ai","decision_recommendation"],
    95000,capstone_row,"Module 18 Senior Consultant Capstone","Enterprise Consulting","Integrate Northstar data into a client-ready individual recommendation with evidence, limits, and monitoring.","End to end CRISP DM, validation, executive briefing"
)

with (OUT / "00_dataset_manifest.csv").open("w", newline="", encoding="utf-8") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["filename","data_rows","module","business_area","use_case","methods"])
    w.writerows(manifest)

readme = """NORTHSTAR HOLDINGS LLC MODULE DATASETS\n\nThese CSV files are synthetic instructional data for the Data Mining course. All files are UTF-8, comma-delimited, include a header row, and contain fewer than 100,000 data records. They are designed for upload to a Databricks Volume and use the same fictional company story across all modules.\n\nIMPORT PATTERN\n1. Upload this folder or the individual CSV files to your Databricks Volume.\n2. Read an individual file with Spark, for example:\n   df = spark.read.option(\"header\", True).option(\"inferSchema\", True).csv(\"/Volumes/<catalog>/<schema>/<volume>/module_06_sales_forecast_history.csv\")\n3. Check inferred types, missing values, row count, and the data dictionary before modeling.\n\nDATA HANDLING\n- The files are synthetic. Do not present any record as a real person, order, system event, or business result.\n- Treat label fields as instructional targets only. Explain what information would be available at the decision point before using a label in a real workflow.\n- Do not use customer identifiers for sensitive decisions. The customer fields support learning about grain, joining, segmentation, and governance.\n- See 00_dataset_manifest.csv for the module, business use case, and primary methods for each file.\n\nFILE NAMING\nmodule_01 through module_18 correspond to the course modules. The capstone file is an integrated, cross-functional dataset for the final individual Senior Consultant Capstone.\n"""
(OUT / "README.txt").write_text(readme,encoding="utf-8")

with zipfile.ZipFile(ZIP,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(OUT.iterdir()): z.write(p,arcname=p.name)
print(f"Created {len(manifest)} module datasets in {OUT}")
print(f"Created package {ZIP}")
