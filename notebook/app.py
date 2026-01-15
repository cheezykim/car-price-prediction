import streamlit as st
import pandas as pd
import pickle
from datetime import datetime

# ===============================
# Load trained model
# ===============================
with open("car_price_rf_model.pkl", "rb") as file:
    model = pickle.load(file)

# ===============================
# App Config
# ===============================
st.set_page_config(page_title="Car Price Prediction", page_icon="🚗")
st.title("🚗 Car Price Prediction App")
st.write("Enter car details to predict the selling price (USD)")

CURRENT_YEAR = datetime.now().year

# ===============================
# Brand mapping (MUST match training)
# ===============================
brand_mapping = {
    "Maruti": 0,
    "Hyundai": 1,
    "Honda": 2,
    "Tata": 3,
    "Toyota": 4,
    "Ford": 5,
    "Chevrolet": 6,
    "Volkswagen": 7,
    "BMW": 8,
    "Audi": 9,
    "Mercedes-Benz": 10,
    "Renault": 11,
    "Nissan": 12,
    "Skoda": 13,
    "Mahindra": 14,
    "Kia": 15,
    "MG": 16
}

# ===============================
# User Inputs (REALISTIC LIMITS)
# ===============================
brand = st.selectbox("Car Brand", sorted(brand_mapping.keys()))

year = st.number_input(
    "Year",
    min_value=1990,
    max_value=CURRENT_YEAR,
    step=1
)

km_driven = st.number_input(
    "Kilometers Driven",
    min_value=1_000,
    max_value=300_000,
    step=5_000
)

transmission = st.selectbox("Transmission", ["Manual", "Automatic"])
owner = st.selectbox(
    "Owner",
    ["First Owner", "Second Owner", "Third Owner", "Fourth & Above Owner"]
)
fuel = st.selectbox("Fuel Type", ["Petrol", "Diesel", "Electric", "LPG"])
seller = st.selectbox("Seller Type", ["Dealer", "Individual", "Trustmark Dealer"])

# ===============================
# Encode inputs
# ===============================
name = brand_mapping[brand]
transmission_val = 0 if transmission == "Manual" else 1

owner_map = {
    "First Owner": 0,
    "Second Owner": 1,
    "Third Owner": 2,
    "Fourth & Above Owner": 3
}
owner_val = owner_map[owner]

fuel_vals = {
    "fuel_Diesel": int(fuel == "Diesel"),
    "fuel_Electric": int(fuel == "Electric"),
    "fuel_LPG": int(fuel == "LPG"),
    "fuel_Petrol": int(fuel == "Petrol"),
}

seller_vals = {
    "seller_Individual": int(seller == "Individual"),
    "seller_Trustmark Dealer": int(seller == "Trustmark Dealer"),
}

# ===============================
# Build input dataframe
# ===============================
input_car = pd.DataFrame({
    "name": [name],
    "year": [year],
    "km_driven": [km_driven],
    "transmission": [transmission_val],
    "owner": [owner_val],
    **fuel_vals,
    **seller_vals
})

# ===============================
# Prediction + Realism Layer
# ===============================
if st.button("Predict Price"):

    # Raw ML prediction (INR)
    base_prediction = model.predict(input_car)[0]

    # -------------------------------
    # Realism Improvements (NO RETRAIN)
    # -------------------------------
    car_age = CURRENT_YEAR - year

    # Age–mileage sanity warning
    if km_driven < car_age * 3000:
        st.warning(
            "⚠️ Mileage is unusually low for this vehicle age. "
            "Prediction may be overestimated."
        )

    # Depreciation logic
    depreciation_factor = max(0.4, 1 - (car_age * 0.05))

    if km_driven > 150_000:
        depreciation_factor *= 0.75
    elif km_driven > 100_000:
        depreciation_factor *= 0.85

    adjusted_price = base_prediction * depreciation_factor

    # Brand-based price caps (INR)
    brand_caps = {
        "BMW": 1_500_000,
        "Audi": 1_500_000,
        "Mercedes-Benz": 1_800_000,
        "Toyota": 1_200_000,
        "Honda": 1_000_000,
        "Hyundai": 900_000,
        "Maruti": 700_000
    }

    cap = brand_caps.get(brand, 1_200_000)
    adjusted_price = min(adjusted_price, cap)

    # -------------------------------
    # Convert INR → USD
    # -------------------------------
    INR_TO_USD = 0.012  # approximate exchange rate
    final_price_usd = adjusted_price * INR_TO_USD

    # ===============================
    # Display Result
    # ===============================
    st.success(f"💰 Estimated Market Price: ${final_price_usd:,.0f} USD")

    st.info(
        "ℹ️ This estimate is based on historical data and rule-based calibration. "
        "Actual market prices may vary."
    )
