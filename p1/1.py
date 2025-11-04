import streamlit as st
import hashlib
import random
import time
from cryptography.fernet import Fernet
import pandas as pd

# Set Streamlit page configuration for a wider layout
st.set_page_config(layout="wide")

st.title("🛡️ CIA Triad Simulation and Demonstration")
st.markdown("Explore the three fundamental pillars of information security: **Confidentiality, Integrity, and Availability.**")
st.divider()

# --- 1. Confidentiality ---
st.header("1️⃣ Confidentiality: Keeping Secrets Secure")
st.info("Confidentiality ensures that sensitive information is accessed only by authorized parties. We demonstrate this using **Encryption (Fernet)**.", icon="🔒")

col1, col2 = st.columns([1, 1])

with col1:
    # User input
    user_message = st.text_input("Enter a secret message:", placeholder="e.g., Launch codes, personal data...")
    
with col2:
    st.subheader("Encryption Process")
    if user_message:
        data = user_message.encode()

        # Generate secret key
        key = Fernet.generate_key()
        cipher = Fernet(key)

        # Encrypt
        with st.spinner("Encrypting message..."):
            time.sleep(0.5)
            encrypted = cipher.encrypt(data)

        st.markdown(f"**Ciphertext Generated**")
        st.code(encrypted.decode()[:50] + "...", language='bash')

        # Decrypt (Authorized Access)
        decrypted = cipher.decrypt(encrypted).decode()
        st.success(f"Authorized Decryption: **{decrypted}**")

        # Unauthorized access attempt
        with st.expander("🛡️ Unauthorized Access Attempt"):
            st.warning("Simulating an attacker trying to decrypt the message without the correct key...")
            fake_key = Fernet(Fernet.generate_key())
            try:
                fake_key.decrypt(encrypted)
                st.error("Decryption successful! (This should not happen in real life!)")
            except Exception as e:
                st.success(f"Access Blocked! Encrypted data integrity maintained. Error: {type(e).__name__}")
        
st.divider()

# --- 2. Integrity ---
st.header("2️⃣ Integrity: Ensuring Data is Untampered")
st.info("Integrity guarantees that data has not been modified or corrupted. We demonstrate this using a **Cryptographic Hash (SHA-256)**.", icon="⚙️")

if user_message:
    col_A, col_B = st.columns([1, 1])
    
    # Original Data Hash
    original_hash = hashlib.sha256(data).hexdigest()
    col_A.metric(label="Original Hash (SHA-256)", value=original_hash[:10] + "...")
    
    # Tamper option
    with col_B:
        tamper = st.checkbox("Simulate data tampering?", help="Check this box to change one character in the original message.")
        
        if tamper:
            # Simple tampering: change the last byte
            tampered_data = data[:-1] + b'X' if len(data) > 0 else b'TAMPERED'
            st.warning("⚠️ Data has been altered!")
        else:
            tampered_data = data

    tampered_hash = hashlib.sha256(tampered_data).hexdigest()
    col_B.metric(label="Tampered/Current Hash (SHA-256)", value=tampered_hash[:10] + "...")
    
    st.markdown("---")
    
    # Validation Result
    if original_hash == tampered_hash:
        st.success("Data integrity verified. The hashes match. ✅")
    else:
        st.error(f"Data integrity compromised! The hashes do NOT match. ❌")
        st.caption("A small change in the input resulted in a completely different hash.")

st.divider()

# --- 3. Availability ---
st.header("3️⃣ Availability: Service Uptime and Resilience")
st.info("Availability ensures that authorized users can access resources when needed. We simulate a service with a random chance of failure.", icon="⚡")

def access_service(attempt_num):
    """Simulate a service that randomly fails (30% chance)"""
    if random.random() < 0.3:
        raise Exception("Service Failure: Server is overloaded or down!")
    return "Service data retrieved successfully"

col_C, col_D = st.columns([1, 2])

with col_C:
    attempts = st.slider("Number of service access attempts:", 1, 20, 5)
    start_simulation = st.button("Start Availability Simulation", type="primary")

with col_D:
    if start_simulation:
        results = []
        status_container = st.container()
        
        for attempt in range(1, attempts + 1):
            with status_container:
                # Use a temporary spinner for the current attempt
                with st.spinner(f"Attempt {attempt}/{attempts}: Accessing service..."):
                    time.sleep(0.1) # Simulate network lag

            try:
                result = access_service(attempt)
                results.append({"Attempt": attempt, "Status": "SUCCESS", "Details": result})
            except Exception as e:
                results.append({"Attempt": attempt, "Status": "FAILURE", "Details": str(e)})

        # Display final results in a table (DataFrame)
        st.subheader("Simulation Results")
        df = pd.DataFrame(results)
        
        # Color code the table rows based on status
        def color_status(val):
            color = '#10b981' if val == 'SUCCESS' else '#ef4444'
            return f'background-color: {color}; color: white'
            
        st.dataframe(df.style.applymap(color_status, subset=['Status']), use_container_width=True)
        
        success_rate = df['Status'].value_counts(normalize=True).get('SUCCESS', 0) * 100
        st.metric("Overall Availability Score", f"{success_rate:.1f}%")
