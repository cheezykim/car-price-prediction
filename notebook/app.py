import streamlit as st
import pandas as pd
import pickle

# Load trained model
with open("car_price_rf_model.pkl", "rb") as file:
    model = pickle.load(file)

st.set_page_config(page_title="Car Price Prediction", page_icon="🚗")
st.title("🚗 Car Price Prediction App")
st.write("Enter car details to predict the selling price")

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

brand = st.selectbox("Car Brand", sorted(brand_mapping.keys()))
year = st.number_input("Year", min_value=1990, max_value=2030, step=1)
km_driven = st.number_input("Kilometers Driven", min_value=0, step=1000)

transmission = st.selectbox("Transmission", ["Manual", "Automatic"])
owner = st.selectbox(
    "Owner",
    ["First Owner", "Second Owner", "Third Owner", "Fourth & Above Owner"]
)

fuel = st.selectbox("Fuel Type", ["Petrol", "Diesel", "Electric", "LPG"])
seller = st.selectbox("Seller Type", ["Dealer", "Individual", "Trustmark Dealer"])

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
    "fuel_Diesel": 1 if fuel == "Diesel" else 0,
    "fuel_Electric": 1 if fuel == "Electric" else 0,
    "fuel_LPG": 1 if fuel == "LPG" else 0,
    "fuel_Petrol": 1 if fuel == "Petrol" else 0,
}

seller_vals = {
    "seller_Individual": 1 if seller == "Individual" else 0,
    "seller_Trustmark Dealer": 1 if seller == "Trustmark Dealer" else 0,
}

input_car = pd.DataFrame({
    "name": [name],
    "year": [year],
    "km_driven": [km_driven],
    "transmission": [transmission_val],
    "owner": [owner_val],
    **fuel_vals,
    **seller_vals
})

if st.button("Predict Price"):
    prediction = model.predict(input_car)[0]
    st.success(f"💰 Predicted Car Price: {prediction:,.0f}")
