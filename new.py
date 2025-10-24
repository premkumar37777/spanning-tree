import streamlit as st
import heapq
import pandas as pd

# --- Page Setup ---
st.set_page_config(page_title="Smart City Energy Simulator", layout="centered")
st.title("🌇 Smart City: Solar-Aware Energy Distribution")
st.write("Simulate solar-powered smart cities with sensor-based energy-efficient communication networks.")

# --- Sidebar Inputs ---
st.sidebar.header("🏙️ City & Energy Configuration")

# Number of cities
num_cities = 3

city_names = []
solar_energy = {}
battery_capacity = {}
sensor_type = st.sidebar.selectbox("Select Sensor Type", ["IoT - Temperature", "IoT - Air Quality", "IoT - Traffic", "IoT - Water Monitoring"])

for i in range(num_cities):
    city = st.sidebar.text_input(f"City {i+1} Name", value=f"City_{i+1}")
    city_names.append(city)
    solar_energy[city] = st.sidebar.number_input(f"☀️ Solar Energy Supplied to {city} (kWh)", min_value=0.0, value=100.0 - i*20)
    battery_capacity[city] = st.sidebar.number_input(f"🔋 Battery Capacity for {city} (kWh)", min_value=0.0, value=80.0 - i*10)

alpha = st.sidebar.slider("Battery Penalty Factor (α)", 0.0, 1.0, 0.5, 0.1)

# --- Energy Network Graph (simulated edges) ---
edges = {
    0: [(1, 10), (2, 15)],
    1: [(0, 10), (2, 25)],
    2: [(0, 15), (1, 25)]
}

battery = {i: battery_capacity[city_names[i]] for i in range(num_cities)}
Bmax = max(battery.values())

def effective_cost(u, v, base_cost):
    penalty = 1 + alpha * (1 - min(battery[u], battery[v]) / Bmax)
    return base_cost * penalty

def energy_aware_spanning_tree():
    visited = set()
    min_heap = [(0, 0, -1)]
    total_cost = 0
    spanning_tree = []

    while min_heap:
        cost, node, parent = heapq.heappop(min_heap)
        if node not in visited:
            visited.add(node)
            total_cost += cost
            if parent != -1:
                spanning_tree.append((parent, node, round(cost, 2)))
            for neighbor, edge_cost in edges[node]:
                if neighbor not in visited:
                    eff_cost = effective_cost(node, neighbor, edge_cost)
                    heapq.heappush(min_heap, (eff_cost, neighbor, node))
    return spanning_tree, round(total_cost, 2)

# --- Compute Button ---
if st.button("🚀 Run Energy Simulation"):
    spanning_tree, total_cost = energy_aware_spanning_tree()

    # Compute remaining energy (simplified logic)
    total_solar = sum(solar_energy.values())
    total_battery = sum(battery_capacity.values())
    total_used = total_cost
    remaining_energy = total_battery + total_solar - total_used

    st.success("✅ Simulation Completed!")
    st.subheader("🌞 Energy Distribution Summary")

    data = []
    for i, city in enumerate(city_names):
        remaining = battery_capacity[city] + solar_energy[city] - (total_cost / num_cities)
        data.append([city, solar_energy[city], battery_capacity[city], round(remaining, 2)])

    df = pd.DataFrame(data, columns=["City", "Solar Energy (kWh)", "Battery (kWh)", "Remaining Energy (kWh)"])
    st.dataframe(df, use_container_width=True)

    st.markdown("---")
    st.subheader("🌲 Energy-Aware Network (MST)")
    for edge in spanning_tree:
        c1, c2 = city_names[edge[0]], city_names[edge[1]]
        st.write(f"{c1} ↔ {c2} | Effective Cost: {edge[2]}")

    st.markdown("---")
    st.metric("🔋 Total Energy Used", f"{total_cost} units")
    st.metric("⚡ Network Efficiency", f"{round(100 - (total_cost / (total_solar + total_battery) * 100), 2)}%")

    st.caption(f"Sensor Type: {sensor_type}")

