# analysis.py
# Run with: python analysis.py
import pandas as pd
import numpy as np
import os
from datetime import datetime

print("="*80)
print("📊 ADMISSIONS DATA ANALYSIS - COMPLETE REPORT")
print("="*80)
print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# ---------- Load Data ----------
def load_data():
    possible_files = ["Assignment_2.xlsx", "assignment_2.xlsx", "Assignment 2.xlsx", "data.xlsx"]
    for filename in possible_files:
        if os.path.exists(filename):
            print(f"✅ Loading: {filename}")
            return pd.read_excel(filename, sheet_name="Sheet1")
    
    print("❌ No data file found!")
    print("Please place 'Assignment_2.xlsx' in the current directory.")
    return None

df = load_data()
if df is None:
    exit()

print(f"📁 Rows: {len(df)}, Columns: {len(df.columns)}")
print("="*80)

# ---------- Data Cleaning ----------
def clean_data(df):
    df_clean = df.copy()
    
    date_cols = ['Registration Date', 'D.O.B', 'Calling Date', 'Test taken date', 
                 'Interview Date', 'Admission Letter Date', 'Enrollment Date', 
                 'Reg Date', 'Confiirmation Date']
    for col in date_cols:
        if col in df_clean.columns:
            df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
    
    if 'Days' in df_clean.columns:
        df_clean['Days'] = pd.to_numeric(df_clean['Days'], errors='coerce')
    
    df_clean['Is_Confirmed'] = df_clean['Status'].apply(
        lambda x: 1 if x == 'Confirmed' else 0 if pd.notna(x) else 0
    )
    df_clean['Status_Clean'] = df_clean['Status'].fillna('Pending')
    
    # Fix Test, Interview, Admission Letter columns
    if 'Test' in df_clean.columns:
        df_clean['Test_Clean'] = df_clean['Test'].fillna('No')
        df_clean['Test_Clean'] = df_clean['Test_Clean'].apply(lambda x: 'Yes' if x == 'Yes' else 'No')
    
    if 'Interview' in df_clean.columns:
        df_clean['Interview_Clean'] = df_clean['Interview'].fillna('No')
        df_clean['Interview_Clean'] = df_clean['Interview_Clean'].apply(lambda x: 'Yes' if x == 'Yes' else 'No')
    
    if 'Admission Letter' in df_clean.columns:
        df_clean['Letter_Clean'] = df_clean['Admission Letter'].fillna('No')
        df_clean['Letter_Clean'] = df_clean['Letter_Clean'].apply(lambda x: 'Yes' if x == 'Yes' else 'No')
    
    return df_clean

df = clean_data(df)

# ---------- Helper Functions ----------
def conversion_by(data, col, min_samples=1):
    if col not in data.columns:
        return pd.DataFrame()
    
    result = data[data[col].notna()].groupby(col).agg(
        Total=('Is_Confirmed', 'count'),
        Confirmed=('Is_Confirmed', 'sum')
    ).reset_index()
    
    result['Dropped'] = result['Total'] - result['Confirmed']
    result['Conversion_Rate'] = (result['Confirmed'] / result['Total'] * 100).round(1)
    result['Drop_Rate'] = (result['Dropped'] / result['Total'] * 100).round(1)
    result = result[result['Total'] >= min_samples]
    return result.sort_values('Conversion_Rate', ascending=False)

def categorize_reason(row):
    text = f"{row.get('Coach Reason','')} {row.get('Coach Remarks','')}".lower()
    if pd.isna(text) or text.strip() in ("", "nan nan"):
        return "Unspecified"
    if any(k in text for k in ["location", "relocate", "shift to noida", "not allowing"]):
        return "Location / Relocation"
    if any(k in text for k in ["financial", "loan rejected", "loan approved", "fee"]):
        return "Financial / Loan"
    if any(k in text for k in ["another college", "govt college", "government"]):
        return "Lost to Competitor"
    if any(k in text for k in ["no response", "not picking", "not available"]):
        return "Non-Responsive Lead"
    if any(k in text for k in ["medical", "expired", "not well", "hospital", "health"]):
        return "Personal / Medical"
    if any(k in text for k in ["industry changed", "different course", "engineering"]):
        return "Changed Industry/Course"
    return "Other"

def print_section(title):
    print("\n" + "="*80)
    print(f"📊 {title}")
    print("="*80)

# ============================================
# SECTION 1: EXECUTIVE SUMMARY
# ============================================
print_section("EXECUTIVE SUMMARY")

total = len(df)
confirmed = df['Is_Confirmed'].sum()
dropped = (df['Status_Clean'] == 'Dropped').sum()
pending = (df['Status_Clean'] == 'Pending').sum()
conv_rate = confirmed / (confirmed + dropped) * 100 if (confirmed + dropped) > 0 else 0
avg_days = df[df['Is_Confirmed'] == 1]['Days'].mean() if confirmed > 0 else 0

print(f"""
📌 Overall Metrics:
   Total Applications: {total}
   ✅ Confirmed: {confirmed}
   ❌ Dropped: {dropped}
   ⏳ Pending: {pending}
   🎯 Conversion Rate: {conv_rate:.1f}%
   ⏱️ Average Days to Confirm: {avg_days:.1f}

📌 Test, Interview, Letter Status:
   Test Taken (Yes): {len(df[df['Test_Clean'] == 'Yes'])} students
   Interview Done (Yes): {len(df[df['Interview_Clean'] == 'Yes'])} students
   Admission Letter (Yes): {len(df[df['Letter_Clean'] == 'Yes'])} students
""")

# ============================================
# SECTION 2: FUNNEL ANALYSIS
# ============================================
print_section("FUNNEL ANALYSIS - WHERE STUDENTS DROP")

stages = ['Registration', 'Test Taken', 'Interview', 'Admission Letter', 'Confirmation']
stage_cols = ['Registration Date', 'Test taken date', 'Interview Date', 
              'Admission Letter Date', 'Confiirmation Date']

stage_counts = []
for stage_col in stage_cols:
    if stage_col in df.columns:
        stage_counts.append(df[stage_col].notna().sum())
    else:
        stage_counts.append(0)

funnel_df = pd.DataFrame({'Stage': stages, 'Count': stage_counts})
funnel_df['% of Total'] = (funnel_df['Count'] / total * 100).round(1)

# Calculate drop percentages
drop_pct = []
for i in range(1, len(funnel_df)):
    if funnel_df.iloc[i-1]['Count'] > 0:
        drop_pct.append(((funnel_df.iloc[i-1]['Count'] - funnel_df.iloc[i]['Count']) / funnel_df.iloc[i-1]['Count'] * 100).round(1))
    else:
        drop_pct.append(0)
drop_pct.insert(0, 0)
funnel_df['Drop_%'] = drop_pct

print(funnel_df.to_string(index=False))

print("\n⚠️ Critical Findings:")
for i in range(1, len(funnel_df)):
    if funnel_df.iloc[i]['Drop_%'] > 30:
        print(f"   🔴 {funnel_df.iloc[i-1]['Stage']} → {funnel_df.iloc[i]['Stage']}: {funnel_df.iloc[i]['Drop_%']}% drop (MAJOR BOTTLENECK)")
    elif funnel_df.iloc[i]['Drop_%'] > 15:
        print(f"   🟡 {funnel_df.iloc[i-1]['Stage']} → {funnel_df.iloc[i]['Stage']}: {funnel_df.iloc[i]['Drop_%']}% drop")
    else:
        print(f"   🟢 {funnel_df.iloc[i-1]['Stage']} → {funnel_df.iloc[i]['Stage']}: {funnel_df.iloc[i]['Drop_%']}% drop")

# ============================================
# SECTION 3: TEST IMPACT ANALYSIS
# ============================================
print_section("TEST IMPACT ANALYSIS")

if 'Test_Clean' in df.columns:
    test_impact = df.groupby('Test_Clean').agg(
        Total=('Is_Confirmed', 'count'),
        Confirmed=('Is_Confirmed', 'sum')
    ).reset_index()
    test_impact.columns = ['Test', 'Total', 'Confirmed']
    test_impact['Conversion_Rate'] = (test_impact['Confirmed'] / test_impact['Total'] * 100).round(1)
    test_impact['Drop_Rate'] = ((test_impact['Total'] - test_impact['Confirmed']) / test_impact['Total'] * 100).round(1)
    
    print(test_impact.to_string(index=False))
    
    if len(test_impact) > 1:
        test_yes = test_impact[test_impact['Test'] == 'Yes']
        test_no = test_impact[test_impact['Test'] == 'No']
        if len(test_yes) > 0 and len(test_no) > 0:
            diff = test_yes.iloc[0]['Conversion_Rate'] - test_no.iloc[0]['Conversion_Rate']
            print(f"\n📊 Impact Difference: {diff:.1f}% higher conversion for students who took Test")
            print(f"   Students without Test: {test_no.iloc[0]['Total']} students")

# ============================================
# SECTION 4: SCHOOL PERFORMANCE
# ============================================
print_section("SCHOOL PERFORMANCE RANKINGS")

school_perf = conversion_by(df, 'School')
if len(school_perf) > 0:
    # Add ranking
    school_perf['Rank'] = range(1, len(school_perf) + 1)
    print(school_perf[['Rank', 'School', 'Total', 'Confirmed', 'Dropped', 'Conversion_Rate']].to_string(index=False))
    
    best = school_perf.iloc[0]
    worst = school_perf.iloc[-1]
    print(f"\n🏆 Best School: {best['School']} ({best['Conversion_Rate']}%)")
    print(f"📉 Worst School: {worst['School']} ({worst['Conversion_Rate']}%)")

# ============================================
# SECTION 5: COACH PERFORMANCE
# ============================================
print_section("COACH PERFORMANCE ANALYSIS")

coach_perf = conversion_by(df, 'Admission Coach', min_samples=3)
if len(coach_perf) > 0:
    coach_perf['Rank'] = range(1, len(coach_perf) + 1)
    print(coach_perf[['Rank', 'Admission Coach', 'Total', 'Confirmed', 'Dropped', 'Conversion_Rate']].to_string(index=False))
    
    if len(coach_perf) > 1:
        gap = coach_perf.iloc[0]['Conversion_Rate'] - coach_perf.iloc[-1]['Conversion_Rate']
        print(f"\n⚠️ Performance Gap: {gap:.1f}% between top and bottom coaches")
        print(f"   🏆 Best: {coach_perf.iloc[0]['Admission Coach']} ({coach_perf.iloc[0]['Conversion_Rate']}%)")
        print(f"   📉 Worst: {coach_perf.iloc[-1]['Admission Coach']} ({coach_perf.iloc[-1]['Conversion_Rate']}%)")

# ============================================
# SECTION 6: LEAD SOURCE PERFORMANCE
# ============================================
print_section("LEAD SOURCE PERFORMANCE")

lead_perf = conversion_by(df, 'Lead source', min_samples=2)
if len(lead_perf) > 0:
    lead_perf = lead_perf.sort_values('Total', ascending=False)
    print(lead_perf[['Lead source', 'Total', 'Confirmed', 'Conversion_Rate']].head(10).to_string(index=False))

# ============================================
# SECTION 7: GEOGRAPHIC ANALYSIS
# ============================================
print_section("GEOGRAPHIC ANALYSIS")

if 'States' in df.columns:
    state_counts = df['States'].value_counts().reset_index()
    state_counts.columns = ['State', 'Count']
    state_counts['Percentage'] = (state_counts['Count'] / total * 100).round(1)
    
    print("Top 10 States:")
    print(state_counts.head(10).to_string(index=False))
    
    # State-wise conversion
    state_perf = conversion_by(df, 'States', min_samples=3)
    if len(state_perf) > 0:
        print("\nState-wise Conversion:")
        print(state_perf[['States', 'Total', 'Confirmed', 'Conversion_Rate']].head(10).to_string(index=False))
    
    # Concentration
    top_state = state_counts.iloc[0]
    top_two = state_counts.iloc[:2]['Count'].sum()
    print(f"\n📍 Geographic Concentration:")
    print(f"   {top_state['State']}: {top_state['Percentage']:.0f}% of applications")
    print(f"   Top 2 States: {top_two/total*100:.0f}% of applications")

# ============================================
# SECTION 8: DROP REASONS
# ============================================
print_section("DROP REASONS ANALYSIS")

dropped_df = df[df['Status'] == 'Dropped'].copy()
if len(dropped_df) > 0:
    dropped_df['Drop Category'] = dropped_df.apply(categorize_reason, axis=1)
    drop_counts = dropped_df['Drop Category'].value_counts().reset_index()
    drop_counts.columns = ['Reason', 'Count']
    drop_counts['Percentage'] = (drop_counts['Count'] / len(dropped_df) * 100).round(1)
    
    print(drop_counts.to_string(index=False))
    
    print(f"\n⚠️ Top Drop Reason: {drop_counts.iloc[0]['Reason']} ({drop_counts.iloc[0]['Percentage']:.0f}% of drops)")
    
    # Drop reason by school
    print("\nDrop Reason by School:")
    drop_school = pd.crosstab(dropped_df['School'], dropped_df['Drop Category'])
    print(drop_school.to_string())

# ============================================
# SECTION 9: QUALIFICATION ANALYSIS
# ============================================
print_section("QUALIFICATION ANALYSIS")

if 'Qualification' in df.columns:
    qualification_groups = {
        '10th Pass': ['10th Pass', '10th', 'Matric'],
        '12th Pass': ['12th Pass', '12th', 'Intermediate'],
        'Graduate': ['Graduate', 'Graduation', 'Bachelors', 'Bachelor'],
        'Post Graduate': ['Post Graduate', 'Masters', 'MA', 'M.Sc', 'MBA'],
        'Pursuing': ['Pursuing', 'Pursuing Graduation']
    }
    
    df['Qualification_Group'] = 'Other'
    for group, keywords in qualification_groups.items():
        for keyword in keywords:
            df.loc[df['Qualification'].str.contains(keyword, case=False, na=False), 'Qualification_Group'] = group
    
    qual_impact = df.groupby('Qualification_Group').agg(
        Total=('Is_Confirmed', 'count'),
        Confirmed=('Is_Confirmed', 'sum')
    ).reset_index()
    qual_impact['Conversion_Rate'] = (qual_impact['Confirmed'] / qual_impact['Total'] * 100).round(1)
    qual_impact = qual_impact.sort_values('Total', ascending=False)
    
    print(qual_impact.to_string(index=False))

# ============================================
# SECTION 10: GENDER ANALYSIS
# ============================================
print_section("GENDER ANALYSIS")

if 'Gender' in df.columns:
    gender_perf = conversion_by(df, 'Gender')
    print(gender_perf.to_string(index=False))

# ============================================
# SECTION 11: PROGRAM & DURATION ANALYSIS
# ============================================
print_section("PROGRAM & DURATION ANALYSIS")

if 'Programe' in df.columns:
    program_perf = conversion_by(df, 'Programe', min_samples=2)
    print("\nProgram Analysis:")
    print(program_perf[['Programe', 'Total', 'Confirmed', 'Conversion_Rate']].to_string(index=False))

if 'Duration' in df.columns:
    duration_perf = conversion_by(df, 'Duration', min_samples=2)
    print("\nDuration Analysis:")
    print(duration_perf[['Duration', 'Total', 'Confirmed', 'Conversion_Rate']].to_string(index=False))

# ============================================
# SECTION 12: MONTHLY TRENDS
# ============================================
print_section("MONTHLY TRENDS")

if 'Month' in df.columns:
    monthly = df.groupby('Month').agg(
        Total=('Is_Confirmed', 'count'),
        Confirmed=('Is_Confirmed', 'sum')
    ).reset_index()
    monthly['Conversion_Rate'] = (monthly['Confirmed'] / monthly['Total'] * 100).round(1)
    
    # Sort months chronologically
    month_order = ['Feb\'24', 'Mar\'25', 'Apr\'25', 'June\'25', 'July\'25', 
                   'Aug\'25', 'Sep\'25', 'Oct\'25', 'Nov\'25', 'Dec\'25']
    monthly['Month'] = pd.Categorical(monthly['Month'], categories=month_order, ordered=True)
    monthly = monthly.sort_values('Month')
    
    print(monthly.to_string(index=False))
    
    # Seasonality
    if len(monthly) > 0:
        best_month = monthly.loc[monthly['Conversion_Rate'].idxmax()]
        worst_month = monthly.loc[monthly['Conversion_Rate'].idxmin()]
        print(f"\n📈 Best Month: {best_month['Month']} ({best_month['Conversion_Rate']}%)")
        print(f"📉 Worst Month: {worst_month['Month']} ({worst_month['Conversion_Rate']}%)")
        
        # Growth
        if len(monthly) > 1:
            latest = monthly.iloc[-1]['Total']
            earliest = monthly.iloc[0]['Total']
            growth = ((latest - earliest) / earliest * 100) if earliest > 0 else 0
            print(f"📊 Growth Rate: {growth:.0f}% from first to last month")

# ============================================
# SECTION 13: DAYS ANALYSIS
# ============================================
print_section("DAYS TO CONFIRMATION ANALYSIS")

days = df[df['Is_Confirmed'] == 1]['Days'].dropna()
if len(days) > 0:
    print(f"📊 Days Statistics:")
    print(f"   Mean: {days.mean():.1f} days")
    print(f"   Median: {days.median():.1f} days")
    print(f"   Min: {days.min():.0f} days")
    print(f"   Max: {days.max():.0f} days")
    print(f"   Std Dev: {days.std():.1f} days")
    
    # Days by school
    if 'School' in df.columns:
        days_school = df[df['Is_Confirmed'] == 1].groupby('School')['Days'].mean().reset_index()
        days_school = days_school.sort_values('Days', ascending=False)
        print("\n📊 Average Days by School:")
        print(days_school.to_string(index=False))

# ============================================
# SECTION 14: LOAN ANALYSIS
# ============================================
print_section("LOAN ANALYSIS")

loan_data = df[df["Loan application"].notna()]
print(f"📊 Total Loan Applicants: {len(loan_data)} ({len(loan_data)/total*100:.1f}%)")

if len(loan_data) > 0:
    lender_summary = loan_data.groupby('Applied Through').agg(
        Total=('Loan application', 'count'),
        Sanctioned=('Sanctioned by', lambda x: x.notna().sum()),
        Disbursed=('Amount Disbursed', lambda x: x.notna().sum())
    ).reset_index()
    lender_summary['Sanction_Rate'] = (lender_summary['Sanctioned'] / lender_summary['Total'] * 100).round(1)
    lender_summary['Disbursal_Rate'] = (lender_summary['Disbursed'] / lender_summary['Total'] * 100).round(1)
    
    print("\nLender Summary:")
    print(lender_summary.to_string(index=False))
    
    if 'Amount Sanctioned' in loan_data.columns:
        amounts = loan_data['Amount Sanctioned'].dropna()
        if len(amounts) > 0:
            print(f"\n💰 Amount Statistics:")
            print(f"   Mean: ₹{amounts.mean():,.0f}")
            print(f"   Median: ₹{amounts.median():,.0f}")
            print(f"   Min: ₹{amounts.min():,.0f}")
            print(f"   Max: ₹{amounts.max():,.0f}")
            print(f"   Total: ₹{amounts.sum():,.0f}")

# ============================================
# SECTION 15: AT-RISK ANALYSIS
# ============================================
print_section("AT-RISK ANALYSIS (60+ DAYS)")

if "Bucket" in df.columns:
    at_risk = df[df["Bucket"] == "After 60 Days"]
    print(f"📊 Students Pending 60+ Days: {len(at_risk)}")
    
    if len(at_risk) > 0:
        show_cols = ['Student Name', 'Admission Coach', 'School', 'Days']
        available_cols = [col for col in show_cols if col in at_risk.columns]
        if available_cols:
            print("\nAt-Risk Students:")
            print(at_risk[available_cols].sort_values('Days', ascending=False).to_string(index=False))
            
            # By coach
            if 'Admission Coach' in at_risk.columns:
                coach_count = at_risk['Admission Coach'].value_counts()
                print("\nBy Coach:")
                for coach, count in coach_count.items():
                    print(f"   {coach}: {count} students")

# ============================================
# SECTION 16: APPLICATION STAGE & INTERVIEW TAT
# ============================================
print_section("APPLICATION STAGE & INTERVIEW TAT")

if 'Application stage' in df.columns:
    stage_data = df['Application stage'].value_counts().reset_index()
    stage_data.columns = ['Stage', 'Count']
    print("\nApplication Stage Distribution:")
    print(stage_data.to_string(index=False))

if 'Interview TAT' in df.columns:
    tat_data = df['Interview TAT'].value_counts().reset_index()
    tat_data.columns = ['TAT', 'Count']
    tat_data = tat_data.sort_values('Count', ascending=False)
    print("\nInterview TAT Distribution:")
    print(tat_data.to_string(index=False))

if 'Interview Remarks' in df.columns:
    remarks_data = df['Interview Remarks'].value_counts().reset_index()
    remarks_data.columns = ['Remarks', 'Count']
    remarks_data = remarks_data.head(10)
    print("\nTop Interview Remarks:")
    print(remarks_data.to_string(index=False))

# ============================================
# SECTION 17: COMPLETE SUMMARY
# ============================================
print_section("COMPLETE SUMMARY - ALL INSIGHTS")

insights_summary = {
    "1. Total Applications": total,
    "2. Overall Conversion Rate": f"{conv_rate:.1f}%",
    "3. Confirmed Students": confirmed,
    "4. Dropped Students": dropped,
    "5. Pending Students": pending,
    "6. Average Days to Confirm": f"{avg_days:.1f} days",
    "7. Test Taken (Yes)": f"{len(df[df['Test_Clean'] == 'Yes'])} students",
    "8. Test Impact": f"{diff:.1f}% higher conversion" if 'diff' in locals() else "N/A",
    "9. Best School": f"{school_perf.iloc[0]['School']} ({school_perf.iloc[0]['Conversion_Rate']}%)" if len(school_perf) > 0 else "N/A",
    "10. Worst School": f"{school_perf.iloc[-1]['School']} ({school_perf.iloc[-1]['Conversion_Rate']}%)" if len(school_perf) > 0 else "N/A",
    "11. Best Coach": f"{coach_perf.iloc[0]['Admission Coach']} ({coach_perf.iloc[0]['Conversion_Rate']}%)" if len(coach_perf) > 0 else "N/A",
    "12. Coach Performance Gap": f"{gap:.1f}%" if 'gap' in locals() else "N/A",
    "13. Best Lead Source": f"{lead_perf.iloc[0]['Lead source']} ({lead_perf.iloc[0]['Conversion_Rate']}%)" if len(lead_perf) > 0 else "N/A",
    "14. Top Drop Reason": f"{drop_counts.iloc[0]['Reason']} ({drop_counts.iloc[0]['Percentage']:.0f}%)" if len(drop_counts) > 0 else "N/A",
    "15. Top State": f"{state_counts.iloc[0]['State']} ({state_counts.iloc[0]['Percentage']:.0f}%)" if len(state_counts) > 0 else "N/A",
    "16. Geographic Concentration": f"{state_counts.iloc[0]['State']}: {state_counts.iloc[0]['Percentage']:.0f}%" if len(state_counts) > 0 else "N/A",
    "17. Loan Applicants": f"{len(loan_data)} ({len(loan_data)/total*100:.1f}%)",
    "18. At-Risk Students": f"{len(at_risk)} pending 60+ days" if 'at_risk' in locals() else "N/A",
    "19. Gender Balance": f"Male: {len(df[df['Gender']=='Male'])} | Female: {len(df[df['Gender']=='Female'])}",
    "20. Program Level": f"Diploma: {len(df[df['Programe']=='Diploma'])} | Degree: {len(df[df['Programe']=='Degree'])}" if 'Programe' in df.columns else "N/A",
}

print("\n📊 Key Insights:")
for key, value in insights_summary.items():
    print(f"   {key}: {value}")

# ============================================
# SECTION 18: RECOMMENDATIONS
# ============================================
print_section("ACTIONABLE RECOMMENDATIONS")

recommendations = []

# 1. Test Mandatory
if 'Test_Clean' in df.columns:
    test_no_count = len(df[df['Test_Clean'] == 'No'])
    if test_no_count > 0:
        recommendations.append(f"📝 Make Test mandatory - {test_no_count} students haven't taken it")

# 2. Coach Gap
if 'gap' in locals() and gap > 10:
    recommendations.append(f"👨‍🏫 Implement peer coaching between {coach_perf.iloc[0]['Admission Coach']} and {coach_perf.iloc[-1]['Admission Coach']}")

# 3. At-Risk
if 'at_risk' in locals() and len(at_risk) > 0:
    recommendations.append(f"📞 Follow up on {len(at_risk)} at-risk applicants immediately")

# 4. Geographic Concentration
if len(state_counts) > 0 and state_counts.iloc[0]['Percentage'] > 40:
    recommendations.append(f"🌍 Expand marketing beyond {state_counts.iloc[0]['State']}")

# 5. Lead Source
if len(lead_perf) > 0:
    best_lead = lead_perf.iloc[0]
    if best_lead['Conversion_Rate'] > 80:
        recommendations.append(f"⭐ Invest more in {best_lead['Lead source']} channel ({best_lead['Conversion_Rate']}% conversion)")

# 6. School Improvement
if len(school_perf) > 0:
    worst_school = school_perf.iloc[-1]
    if worst_school['Conversion_Rate'] < 60:
        recommendations.append(f"📚 Review admission process at {worst_school['School']} ({worst_school['Conversion_Rate']}%)")

print("\n🚀 Top Recommendations:")
for i, rec in enumerate(recommendations[:8], 1):
    print(f"   {i}. {rec}")

if len(recommendations) == 0:
    print("   ✅ All metrics look good! Continue monitoring.")

# ============================================
# FINAL
# ============================================
print("\n" + "="*80)
print("✅ ANALYSIS COMPLETE - ALL INSIGHTS COVERED!")
print(f"📊 Total Insights Generated: {len(insights_summary)}")
print("="*80)