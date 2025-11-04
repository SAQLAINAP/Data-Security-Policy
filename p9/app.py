import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64
import uuid
import random

# ------------------------- Dummy Dataset -------------------------
def generate_sample_data(n=50):
    """Generate a sample healthcare dataset."""
    conditions = ['Flu', 'Cold', 'Diabetes', 'Hypertension', 'Arthritis', 'Heart-Attack', 'COVID-19']
    diseases = ['None', 'Flu', 'COVID-19', 'Heart-Attack']
    zipcodes = [f'10{random.randint(0, 999):03d}' for _ in range(n)]
    return pd.DataFrame({
        'Name': [f'Person_{i+1}' for i in range(n)],
        'Age': np.random.randint(18, 80, n),
        'Zipcode': zipcodes,
        'Condition': np.random.choice(conditions, n),
        'Disease': np.random.choice(diseases, n)
    })

# ------------------------- Utility Functions -------------------------
def evaluate_k_anonymity(df, qis):
    """Evaluate k-anonymity for quasi-identifiers."""
    if not qis:
        return pd.Series(dtype=int)
    group_sizes = df.groupby(qis).size()
    return group_sizes

def evaluate_l_diversity(df, qis, sa):
    """Evaluate l-diversity for sensitive attribute."""
    if not qis or not sa:
        return pd.Series(dtype=int)
    return df.groupby(qis)[sa].nunique()

def evaluate_t_closeness(df, qis, sa):
    """Evaluate t-closeness for sensitive attribute."""
    if not qis or not sa:
        return pd.Series(dtype=float)
    overall_dist = df[sa].value_counts(normalize=True)
    closeness = {}
    for name, group in df.groupby(qis):
        group_dist = group[sa].value_counts(normalize=True)
        emd = sum(abs(overall_dist.get(val, 0) - group_dist.get(val, 0)) for val in overall_dist.index)
        closeness[name] = emd / 2
    return pd.Series(closeness)

# ------------------------- Generalization Functions -------------------------
def generalize_age(age, level=1):
    """Generalize age based on level."""
    if level == 1:
        if age <= 30: return "20-30"
        elif age <= 50: return "31-50"
        else: return "51+"
    elif level == 2:
        if age <= 40: return "18-40"
        else: return "41+"
    else:
        return "*"

def generalize_zip(zipcode, level=1):
    """Generalize zipcode based on level."""
    zip_str = str(zipcode)
    if level == 1:
        return zip_str[:3] + "**"
    elif level == 2:
        return zip_str[:2] + "***"
    else:
        return "*"

def generalize_condition(condition, level=1):
    """Generalize medical condition based on level."""
    infections = {"Flu", "Cold", "COVID-19"}
    chronic = {"Diabetes", "Hypertension", "Arthritis", "Heart-Attack"}
    if level == 1:
        if condition in infections: return "Infection"
        if condition in chronic: return "Chronic"
        return "Other"
    else:
        return "*"

def apply_generalization(df, qis, gen_levels):
    """Apply generalization to quasi-identifiers."""
    df_gen = df.copy()
    for col in qis:
        level = gen_levels.get(col, 1)
        if col.lower() == "age":
            df_gen[col] = df_gen[col].apply(lambda x: generalize_age(x, level))
        elif col.lower() == "zipcode":
            df_gen[col] = df_gen[col].apply(lambda x: generalize_zip(x, level))
        elif col.lower() == "condition":
            df_gen[col] = df_gen[col].apply(lambda x: generalize_condition(x, level))
        else:
            df_gen[col] = df_gen[col].astype(str)
    return df_gen

# ------------------------- Differential Privacy -------------------------
def apply_dp_numeric(series, epsilon):
    """Add Laplace noise to numeric column."""
    sensitivity = series.max() - series.min()
    scale = sensitivity / epsilon if epsilon > 0 else 0
    noise = np.random.laplace(0, scale, size=len(series))
    return np.clip(series + noise, series.min(), series.max())

def apply_dp_categorical(series, epsilon):
    """Randomly perturb categorical values based on ε."""
    categories = series.unique()
    n = len(categories)
    p = np.exp(epsilon) / (np.exp(epsilon) + n - 1) if epsilon > 0 else 1.0 / n
    noisy_series = []
    for val in series:
        if np.random.rand() < p:
            noisy_series.append(val)
        else:
            noisy_series.append(np.random.choice([c for c in categories if c != val]))
    return pd.Series(noisy_series, index=series.index)

def apply_dp(df, numeric_cols, categorical_cols, epsilon):
    """Apply differential privacy to specified columns."""
    df_dp = df.copy()
    for col in numeric_cols:
        df_dp[col] = apply_dp_numeric(df_dp[col], epsilon)
    for col in categorical_cols:
        df_dp[col] = apply_dp_categorical(df_dp[col], epsilon)
    return df_dp

# ------------------------- Data Validation -------------------------
def validate_data(df):
    """Validate uploaded dataset."""
    if df.empty:
        return False, "Dataset is empty."
    required_columns = {'Name', 'Age', 'Zipcode', 'Condition', 'Disease'}
    missing_cols = required_columns - set(df.columns)
    if missing_cols:
        return False, f"Missing required columns: {', '.join(missing_cols)}"
    if not np.issubdtype(df['Age'].dtype, np.number):
        return False, "Age column must be numeric."
    return True, "Dataset validated successfully."

# ------------------------- Visualization -------------------------
def plot_privacy_metrics(k_sizes, l_sizes, t_values):
    """Plot k-anonymity, l-diversity, and t-closeness metrics."""
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 5))
    
    # k-Anonymity
    sns.histplot(k_sizes, ax=ax1)
    ax1.set_title("k-Anonymity Distribution")
    ax1.set_xlabel("Group Size (k)")
    ax1.set_ylabel("Count")
    
    # l-Diversity
    sns.histplot(l_sizes, ax=ax2)
    ax2.set_title("l-Diversity Distribution")
    ax2.set_xlabel("Distinct Values (l)")
    ax2.set_ylabel("Count")
    
    # t-Closeness
    sns.histplot(t_values, ax=ax3)
    ax3.set_title("t-Closeness Distribution")
    ax3.set_xlabel("Earth Mover’s Distance")
    ax3.set_ylabel("Count")
    
    plt.tight_layout()
    return fig

# ------------------------- Download Utility -------------------------
def get_download_link(df, filename="anonymized_data.csv"):
    """Generate a download link for the DataFrame."""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}">Download {filename}</a>'

# ------------------------- Streamlit App -------------------------
st.set_page_config(page_title="Healthcare Data Anonymizer", layout="wide")
st.title("Healthcare Data Anonymizer with Differential Privacy")
st.markdown("""
This application anonymizes healthcare data using k-anonymity, l-diversity, t-closeness, and differential privacy, ensuring compliance with GDPR and DPDP Act 2023 principles.
""")

# Sidebar for Data Source Selection
st.sidebar.header("Data Source")
data_source = st.sidebar.radio("Select Data Source", ["Use Sample Data", "Upload CSV File"])

# Initialize DataFrame
df = None
if data_source == "Use Sample Data":
    sample_size = st.sidebar.slider("Sample Data Size", 10, 1000, 50, 10)
    df = generate_sample_data(sample_size)
    st.sidebar.success("Sample data loaded.")
else:
    uploaded_file = st.sidebar.file_uploader("Upload CSV File", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        valid, message = validate_data(df)
        if valid:
            st.sidebar.success(message)
        else:
            st.sidebar.error(message)
            st.stop()

# Display Original Data
if df is not None:
    st.subheader("Original Dataset")
    st.dataframe(df.head(10))
    st.write(f"Total rows: {len(df)}")

    # Configuration
    st.subheader("Configuration")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Anonymization Settings")
        identifiers = st.multiselect("Identifiers (to remove)", df.columns, default=['Name'])
        quasi_identifiers = st.multiselect("Quasi-Identifiers (to generalize)", df.columns, default=['Age', 'Zipcode', 'Condition'])
        sensitive_attributes = st.multiselect("Sensitive Attributes", df.columns, default=['Disease'])
        
        gen_levels = {}
        for qi in quasi_identifiers:
            gen_levels[qi] = st.slider(f"Generalization Level for {qi}", 1, 3, 1, key=f"gen_{qi}")

    with col2:
        st.markdown("### Privacy Parameters")
        k_value = st.number_input("k-Anonymity (minimum group size)", min_value=1, value=2, step=1)
        l_value = st.number_input("l-Diversity (minimum distinct values)", min_value=1, value=2, step=1)
        t_threshold = st.slider("t-Closeness Threshold (max)", 0.0, 1.0, 0.2, 0.01)
        epsilon = st.slider("ε (Differential Privacy)", 0.01, 5.0, 1.0, 0.01)

    # Anonymization Process
    if st.button("Anonymize & Apply Differential Privacy"):
        if not quasi_identifiers or not sensitive_attributes:
            st.error("Please select at least one quasi-identifier and sensitive attribute.")
        else:
            with st.spinner("Processing..."):
                # Remove identifiers
                df_anon = df.drop(columns=identifiers, errors='ignore')

                # Apply generalization
                df_generalized = apply_generalization(df_anon, quasi_identifiers, gen_levels)

                # k-Anonymity suppression
                group_sizes = evaluate_k_anonymity(df_generalized, quasi_identifiers)
                to_keep = df_generalized.merge(group_sizes.rename('group_size'), left_on=quasi_identifiers, right_index=True)
                df_anonymized = to_keep[to_keep['group_size'] >= k_value].drop(columns='group_size')

                # Differential Privacy
                numeric_cols = [c for c in quasi_identifiers if df_anonymized[c].dtype in [int, float]]
                categorical_cols = [c for c in quasi_identifiers if df_anonymized[c].dtype == object]
                df_final = apply_dp(df_anonymized, numeric_cols, categorical_cols, epsilon)

                # Display Results
                st.subheader("Anonymized Dataset")
                st.dataframe(df_final.head(10))
                st.write(f"Rows after anonymization: {len(df_final)}")

                # Privacy Metrics
                st.subheader("Privacy Metrics")
                k_sizes = evaluate_k_anonymity(df_final, quasi_identifiers)
                l_sizes = evaluate_l_diversity(df_final, quasi_identifiers, sensitive_attributes[0])
                t_values = evaluate_t_closeness(df_final, quasi_identifiers, sensitive_attributes[0])

                col3, col4 = st.columns(2)
                with col3:
                    st.write("**k-Anonymity** (Group sizes):")
                    st.write(k_sizes)
                    min_k = k_sizes.min() if not k_sizes.empty else None
                    st.write(f"Minimum k-value: {min_k if min_k is not None else 'N/A'}")
                    if min_k is not None and min_k >= k_value:
                        st.success("k-Anonymity satisfied")
                    elif min_k is not None:
                        st.warning("k-Anonymity NOT satisfied")

                    st.write("**l-Diversity** (Distinct values):")
                    st.write(l_sizes)
                    min_l = l_sizes.min() if not l_sizes.empty else None
                    st.write(f"Minimum l-value: {min_l if min_l is not None else 'N/A'}")
                    if min_l is not None and min_l >= l_value:
                        st.success("l-Diversity satisfied")
                    elif min_l is not None:
                        st.warning("l-Diversity NOT satisfied")

                with col4:
                    st.write("**t-Closeness** (Earth Mover’s Distance):")
                    st.write(t_values)
                    max_t = t_values.max() if not t_values.empty else None
                    max_t_str = f"{max_t:.3f}" if max_t is not None else 'N/A'
                    st.write(f"Max t-closeness: {max_t_str}")
                    if max_t is not None and max_t <= t_threshold:
                        st.success("t-Closeness satisfied")
                    elif max_t is not None:
                        st.warning("t-Closeness NOT satisfied")

                # Visualization
                st.subheader("Privacy Metrics Visualization")
                fig = plot_privacy_metrics(k_sizes, l_sizes, t_values)
                st.pyplot(fig)

                # Download Option
                st.subheader("Download Anonymized Data")
                filename = f"anonymized_data_{uuid.uuid4().hex[:8]}.csv"
                st.markdown(get_download_link(df_final, filename), unsafe_allow_html=True)

                # Compliance Notes
                st.subheader("Compliance Notes")
                st.markdown("""
                - **GDPR**: Ensures data minimization, purpose limitation, and security (Articles 5, 32). This app removes identifiers, generalizes quasi-identifiers, and applies differential privacy to protect individual rights.
                - **DPDP Act 2023**: Supports data minimization and security (Sections 6, 8). Anonymization and DP align with fiduciary obligations to protect personal data.
                """)
else:
    st.info("Upload a CSV file or use sample data to begin.")

# Footer
st.markdown("---")
st.markdown("**Note**: This tool is for demonstration purposes. Ensure compliance with GDPR/DPDP Act when handling real personal data.")