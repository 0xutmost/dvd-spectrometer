import matplotlib.pyplot as plt
import numpy as np

# --- Grating ---
D_UM =  0.74 # DVD track spacing , in µm

# --- Camera --
# Its all just a guess for now
FOCAL_MM = 5.4
PIXEL_UM = 1.6
N_PIXELS = 4000
CAMERA_TILT_DEG = 52


# --- Line SHape an Noise ---
# Its all guess for now
FWHM_NM = 2.0
PEAK_PHOTONS  = 5000
READ_NOISE = 5
BG = 100

# Mercury lines (guess too)

LINES = {404.7: 0.4,
    435.8:0.8,
    546.1:0.9,
    577.0: 0.3,
    579.1:0.3,
                }

def diffraction_angle_deg(wavelength_nm, order = 1):
    wavelength_um = wavelength_nm / 1000
    return np.degrees(np.arcsin(order*wavelength_um / D_UM))


def wavelength_to_pixel(wavelength_nm):
    """Pixel where a colour lands in the photo."""
    angle_from_axis = np.radians(diffraction_angle_deg(wavelength_nm) - CAMERA_TILT_DEG)
    x_um = FOCAL_MM * 1000 * np.tan(angle_from_axis)
    return N_PIXELS / 2 + x_um / PIXEL_UM

def pixels_per_nm(wavelength_nm):
    return wavelength_to_pixel(wavelength_nm+0.5) - wavelength_to_pixel(wavelength_nm-0.5)

def perfect_spectrum(lines = LINES):
    pixels = np.arange(N_PIXELS)
    photons = np.full(N_PIXELS, float(BG))
    for wavelength, brightness in lines.items():
        centre  = wavelength_to_pixel(wavelength)
        sigma = FWHM_NM * pixels_per_nm(wavelength) / 2.355
        photons += PEAK_PHOTONS * brightness * np.exp(-((pixels - centre)**2) / (2*sigma**2))

    return pixels , photons


def add_noise(photons,rng):
    noisy = rng.poisson(photons)+rng.normal(0,READ_NOISE,photons.size)
    return np.clip(np.round(noisy/PEAK_PHOTONS *255),0,255)



if __name__ == "__main__":
    print(" nm     angle  pixel   px/nm")
    for wl in LINES:
        print(f"{wl:6.1f} {diffraction_angle_deg(wl):6.1f} {wavelength_to_pixel(wl):8.1f} {pixels_per_nm(wl):6.1f}")


    rng = np.random.default_rng(seed=1)
    pixels, photons = perfect_spectrum()
    camera = add_noise(photons=photons, rng=rng)

    plt.plot(pixels,camera,lw=0.8)
    for wl in LINES:
        plt.axvline(wavelength_to_pixel(wl), color = "red", ls = ":" , lw = 0.7)

    plt.xlabel("Pixel")
    plt.ylabel("Brigthness (0-255)")
    plt.title("Simulated mercury lamp spectrum")
    plt.savefig("spectrum.png",dpi = 150)
    plt.show()
