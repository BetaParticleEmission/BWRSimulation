class BWR:
    def __init__(self, enrichment, void, temp, rods):
        self.enrichment = enrichment
        self.void = void
        self.temp = temp
        self.rods = rods
        
        # coefficients (example values)
        self.k0 = 1.05
        self.alpha_void = -0.8
        self.alpha_doppler = -0.0002
        
    def calculate_k(self):
        k = (self.k0 
             + self.alpha_void * self.void
             + self.alpha_doppler * (self.temp - 900)
             - self.rods)
        return k
    
    
###########

import streamlit as st
import numpy as np

st.title("BWR Simulation App")

enrichment = st.slider("Enrichment (%)", 1.0, 5.0, 3.0)
void = st.slider("Void Fraction", 0.0, 0.8, 0.3)
temp = st.slider("Fuel Temperature (K)", 600, 1200, 900)
rods = st.slider("Control Rod Worth", 0.0, 0.5, 0.1)

reactor = BWR(enrichment, void, temp, rods)
k = reactor.calculate_k()

st.write("k-effective:", round(k,4))

if k > 1:
    st.success("Reactor Supercritical")
elif k == 1:
    st.info("Reactor Critical")
else:
    st.error("Reactor Subcritical")

############ 

import matplotlib.pyplot as plt

st.subheader("2D Core Power Map")

# Core size
N = 10
R = N / 2

core = np.zeros((N, N))

for i in range(N):
    for j in range(N):
        r = np.sqrt((i - R)**2 + (j - R)**2)
        radial_shape = np.cos(np.pi * r / (2 * R))
        radial_shape = max(radial_shape, 0)
        
        # Apply void and rod suppression
        power = radial_shape * (1 - void) * (1 - rods)
        core[i, j] = power

# Normalize
core = core / np.max(core)

fig, ax = plt.subplots()
im = ax.imshow(core)
plt.colorbar(im, label="Relative Power")
plt.title("BWR Radial Power Distribution")
st.pyplot(fig)

import plotly.graph_objects as go

st.subheader("3D Reactor Core Power Distribution")

# Core dimensions
Nx = 10
Ny = 10
Nz = 15

R = Nx / 2
H = Nz

x_vals = []
y_vals = []
z_vals = []
power_vals = []

for i in range(Nx):
    for j in range(Ny):
        for k_z in range(Nz):
            
            # Radial distance
            r = np.sqrt((i - R)**2 + (j - R)**2)
            
            # Radial power shape
            radial = np.cos(np.pi * r / (2 * R))
            radial = max(radial, 0)
            
            # Axial power shape (cosine)
            axial = np.cos(np.pi * (k_z - H/2) / H)
            axial = max(axial, 0)
            
            # Apply void and rod effects
            power = radial * axial * (1 - void) * (1 - rods)
            
            x_vals.append(i)
            y_vals.append(j)
            z_vals.append(k_z)
            power_vals.append(power)

power_vals = np.array(power_vals)
power_vals /= np.max(power_vals)  # Normalize

fig = go.Figure(data=go.Scatter3d(
    x=x_vals,
    y=y_vals,
    z=z_vals,
    mode='markers',
    marker=dict(
        size=4,
        color=power_vals,
        colorscale='Viridis',
        colorbar=dict(title="Relative Power"),
        opacity=0.8
    )
))

fig.update_layout(
    scene=dict(
        xaxis_title='X (Assembly)',
        yaxis_title='Y (Assembly)',
        zaxis_title='Core Height'
    ),
    margin=dict(l=0, r=0, b=0, t=30)
)

st.plotly_chart(fig, use_container_width=True)