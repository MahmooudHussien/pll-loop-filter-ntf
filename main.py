import numpy as np 
import matplotlib.pyplot as plt
import pandas as pd


def get_float_input(prompt, default=None, min_value=None, allow_zero=False):
    while True:
        raw = input(f"{prompt} [{default}]: ")
        if raw.strip() == "" and default is not None:
            value = default
        else:
            try:
                value = float(raw)
            except ValueError:
                print("Please enter a valid number.")
                continue
        if min_value is not None and value < min_value:
            print(f"Value must be {'greater than or equal to' if allow_zero else 'greater than'} {min_value}.")
            continue
        if not allow_zero and value == 0:
            print("Value must be nonzero.")
            continue
        return value


def get_int_input(prompt, default=None, min_value=None):
    while True:
        raw = input(f"{prompt} [{default}]: ")
        if raw.strip() == "" and default is not None:
            value = default
        else:
            try:
                value = int(raw)
            except ValueError:
                print("Please enter a valid integer.")
                continue
        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}.")
            continue
        return value

phase_margin_deg = get_float_input("Phase margin (°)", default=60.0, min_value=1.0)
Icp_uA = get_float_input("Charge pump current (Icp) in uA", default=50.0, min_value=1e-6)
loop_bandwidth_rad_s = get_float_input("Loop bandwidth (ωp) in rad/s", default=1e5, min_value=1e-3)
Kvco_MHz_per_V = get_float_input("KVCO (MHz/V)", default=100.0, min_value=1e-3)
dividing_ratio = get_int_input("Dividing ratio (N)", default=100, min_value=1)
temperature_K = get_float_input("Temperature (K)", default=300)
# Calculate T1 and T2 using the PLL design equations
wp_rad_s = loop_bandwidth_rad_s * 2 * np.pi
phi = np.deg2rad(phase_margin_deg)
T1 = (1 / np.cos(phi) - np.tan(phi)) / wp_rad_s
T2 = 1 / (wp_rad_s ** 2 * T1)

# Convert units for calculations
KVCO_rad_s_per_V = Kvco_MHz_per_V * 1e6 * 2 * np.pi  # Convert from MHz/V to rad/s/V
Kphi_A_per_rad = Icp_uA / (2 * np.pi * 1e6)  # Convert from uA to A, then divide by 2π for rad
wp = wp_rad_s  # Angular frequency in rad/s

# Define functions for C1, C2, R2 calculations
def calculate_C1(T1, T2, Kphi, Kvco, wp_rad):
    """Calculate C1 capacitance using Equation 11."""
    numerator = T1 * Kphi * Kvco
    denominator = T2 * (wp_rad ** 2) * dividing_ratio
    sqrt_term = np.sqrt((1 + (wp_rad * T2) ** 2) / (1 + (wp_rad * T1) ** 2))
    C1 = (numerator / denominator) * sqrt_term
    return C1

def calculate_C2(C1, T1, T2):
    """Calculate C2 capacitance using Equation 12."""
    return C1 * ((T2 / T1) - 1)

def calculate_R2(T2, C2):
    """Calculate R2 resistance using Equation 13."""
    return T2 / C2

# Calculate C1, C2, R2
C1 = calculate_C1(T1, T2, Kphi_A_per_rad, KVCO_rad_s_per_V, wp)
C2 = calculate_C2(C1, T1, T2)
R2 = calculate_R2(T2, C2)

components = pd.DataFrame({
    "Component": ["C1", "C2", "R2"],
    "Value": [C1 / 1e-12, C2 / 1e-12, R2 / 1e3],
    "Units": ["pF", "pF", "kΩ"],
})

print("\nPLL Filter Components:")
print(components.to_string(index=False, float_format='%.6g'))

# Thermal noise calculation (Vnoise = sqrt(4 k T R))
temperature_K = get_float_input("Temperature (K)", default=300)
k_B = 1.380649e-23  # Boltzmann constant in J/K
Vnoise = np.sqrt(4 * k_B * temperature_K * R2)  # Simplified thermal noise (R2 only)
print(f"Vnoise (thermal): {Vnoise:.3e} V/√Hz")

# Noise Transfer Function (NTF) calculation

def Z_of_s(s, C1, C2, R2):
    """Calculate loop filter impedance Z(s)."""
    return (s * C2 * R2 + 1) / ((s ** 2 * C1 * C2 * R2) + (s * C1) + (s * C2))

def calculate_loop_gain(s, Kphi, Kvco, N, C1, C2, R2):
    """Calculate open-loop gain L(s) = Kphi * Z(s) * Kvco / (N * s)."""
    return Kphi * Z_of_s(s, C1, C2, R2) * Kvco / (N * s)

def calculate_ntf(omega, Kvco, loop_gain):
    """Calculate noise transfer function NTF(ω) = (Kvco / (jω)) / (1 + LoopGain)."""
    s = 1j * omega
    return (Kvco / (1j * omega)) / (1 + loop_gain)

# Frequency array for NTF calculation
omega = np.logspace(3, 9, num=1000) # Frequency range from 1 kHz to 1 GHz
s = 1j * omega
loop_gain = calculate_loop_gain(s, Kphi_A_per_rad, KVCO_rad_s_per_V, dividing_ratio, C1, C2, R2)
ntf = calculate_ntf(omega, KVCO_rad_s_per_V, loop_gain)

print(f"\nComputed NTF at {len(omega)} frequency points from {omega[0]:.1e} to {omega[-1]:.1e} rad/s")
print(f"NTF magnitude at lowest frequency: {np.abs(ntf[0]):.3e}")
print(f"NTF magnitude at highest frequency: {np.abs(ntf[-1]):.3e}")

# Plot NTF magnitude and PSD in a single figure with two subplots
ntf_db = 20 * np.log10(np.abs(ntf))
psd = (Vnoise ** 2) * (np.abs(ntf) ** 2)
psd_db = 10 * np.log10(psd)
frequency_hz = omega / (2 * np.pi)

fig, axes = plt.subplots(2, 1, sharex=True, figsize=(10, 8))
axes[0].semilogx(frequency_hz, ntf_db)
axes[0].set_title('NTF Magnitude')
axes[0].set_ylabel('Magnitude (dB)')
axes[0].grid(True, which='both', ls='--', alpha=0.5)

axes[1].semilogx(frequency_hz, psd_db)
axes[1].set_title('NTF Power Spectral Density')
axes[1].set_xlabel('Frequency (Hz)')
axes[1].set_ylabel('PSD (dB V^2/Hz)')
axes[1].grid(True, which='both', ls='--', alpha=0.5)

fig.tight_layout()
fig.savefig("ntf_plot.png")
print("Saved plot to ntf_plot.png")
plt.show()
