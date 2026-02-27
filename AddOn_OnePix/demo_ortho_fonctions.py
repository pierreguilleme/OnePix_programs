import tkinter as tk
from tkinter import ttk
import cv2
import numpy as np

from onepix.hardware.Projection import Projection
from plugins.imaging_methods.FourierSplit.PatternsCreation import CreationPatterns

from onepix.hardware.SpectrometerBridge import SpectrometerBridge
import matplotlib.pyplot as plt

# __________ Pattern parameters
height, width = 600, 800
spatial_res = 11
periode_pattern = 1   #useless here, just to match function signature
proj_position = "auto"
interp_method = None  # Example interpolation method
patterns_order = 1    #useless here, just to match function signature

# __________ Spectrometer parameters
spectro_name = "Avantes"
integration_time_ms = 8
wl_lim = [400, 800]
repetition = 5

# __________ Initialize projection
proj = Projection(height, width, periode_pattern, proj_position)

# __________ Initialize spectrometer#__________ Spectrum Acquisition
spectro = SpectrometerBridge(spectro_name, integration_time_ms, wl_lim, repetition)
spectro.spec_open()
spectro.set_integration_time()

# __________ Create pattern
pattern_creator = CreationPatterns(spatial_res, height=height, width=width)

class ZePattern:
    def __init__(self):
        pass

    def create_freq_patterns(self, u, v):
        self.cos_plus, self.cos_moins, self.sin_plus, self.sin_moins = pattern_creator.creation_freq_patterns((u, v))

my_pattern = ZePattern()
    

# __________ Initialise cv2 display on the second monitor
(
proj.create_fullscreen_window()
if np.all(proj.proj_position == "auto")
else proj.create_integrated_frame()
)

def show_image(img):
    cv2.imshow("ImageWindow",cv2.resize(img, (width, height), interpolation=interp_method),)
    cv2.waitKey(500)


# __________ Callbacks boutons

def on_cos_plus():
    show_image(my_pattern.cos_plus)

def on_cos_minus():
    show_image(my_pattern.cos_moins)

def on_sin_plus():
    show_image(my_pattern.sin_plus)

def on_sin_minus():
    show_image(my_pattern.sin_moins)

def acquire_spectrum():
    wavelengths = spectro.get_wavelengths()
    spectrum = spectro.get_intensities()
    #__________ Display Results
    plt.figure(figsize=(10, 6))
    plt.plot(wavelengths, spectrum)
    plt.xlabel("Wavelength (nm)")
    plt.ylabel("Intensity (counts)")
    plt.title("Spectrum")
    plt.grid(True)
    plt.show()

    #__________ Average of the intensities over the whole spectrum
    average_intensity = sum(spectrum) / len(spectrum)
    print(f"Average Intensity: {average_intensity}")
    avg_intensity_label.config(text=f"Average Intensity: {average_intensity:.2f}")



# __________ Interface Tkinter

root = tk.Tk()
root.title("Demo orthogonalité des fonctions")

u_var = tk.IntVar(value=0)
v_var = tk.IntVar(value=0)

# Ligne 1 : Spinbox
frame_spin = ttk.Frame(root, padding=10)
frame_spin.grid(row=0, column=0, sticky="w")

ttk.Label(frame_spin, text="u :").grid(row=0, column=0, padx=5)
ttk.Spinbox(frame_spin, from_=0, to=1000, textvariable=u_var, width=6)\
    .grid(row=0, column=1, padx=5)

ttk.Label(frame_spin, text="v :").grid(row=0, column=2, padx=5)
ttk.Spinbox(frame_spin, from_=0, to=1000, textvariable=v_var, width=6)\
    .grid(row=0, column=3, padx=5)

ttk.Button(frame_spin, text="Valider",
           command=lambda: my_pattern.create_freq_patterns(u_var.get(), v_var.get()))\
            .grid(row=0, column=4, padx=20)

# Ligne 2 : Boutons
frame_btn = ttk.Frame(root, padding=10)
frame_btn.grid(row=1, column=0, sticky="w")

ttk.Button(frame_btn, text="cos+", command=on_cos_plus).grid(row=0, column=0, padx=5)
ttk.Button(frame_btn, text="cos-", command=on_cos_minus).grid(row=0, column=1, padx=5)
ttk.Button(frame_btn, text="sin+", command=on_sin_plus).grid(row=0, column=2, padx=5)
ttk.Button(frame_btn, text="sin-", command=on_sin_minus).grid(row=0, column=3, padx=5)

# Ligne 3 : Séparateur
separator = ttk.Separator(root, orient='horizontal')
separator.grid(row=2, column=0, sticky="ew", pady=10)

# Ligne 4 : Entrée du temps d'intégration
frame_integ_time = ttk.Frame(root, padding=10)
frame_integ_time.grid(row=3, column=0, sticky="w")
ttk.Label(frame_integ_time, text="Temps d'intégration (ms) :").grid(row=3, column=0, padx=5)
integ_time_var = tk.IntVar(value=integration_time_ms)
ttk.Entry(frame_integ_time, textvariable=integ_time_var, width=10).grid(row=3, column=1, padx=5)
def update_integration_time():
    spectro.integration_time_ms = integ_time_var.get()
    spectro.set_integration_time()
ttk.Button(frame_integ_time, text="Mettre à jour", command=update_integration_time)\
    .grid(row=3, column=2, padx=20)

# Ligne 5 : Bouton spectro
frame_spectro = ttk.Frame(root, padding=10)
frame_spectro.grid(row=4, column=0, sticky="w")
ttk.Button(frame_spectro, text="Acquérir spectre", command=acquire_spectrum)\
    .grid(row=4, column=0, padx=5)
# add a label to show average intensity
avg_intensity_label = ttk.Label(frame_spectro, text="Average Intensity: N/A")
avg_intensity_label.grid(row=4, column=1, padx=20)


# __________ Fermeture
def on_close():
    spectro.spec_close()
    cv2.destroyAllWindows()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)

root.mainloop()
