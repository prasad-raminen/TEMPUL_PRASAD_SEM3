import tkinter as tk
from tkinter import messagebox, ttk
import serial
import serial.tools.list_ports
import threading
import re
import time
from collections import deque
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np

class SerialGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ESP32 Serial Monitor - Auto Detect with Graph")
        self.ser = None
        self.reading = False

        # Data storage for graph
        self.data = deque(maxlen=100)  # store last 100 readings
        self.timestamps = deque(maxlen=100)
        self.last_time = None
        self.sampling_rate = tk.StringVar(value="0 Hz")

        # Theme
        self.bg_color = "#1e1e2f"
        self.fg_color = "#f0f0f0"
        self.button_color = "#007acc"
        self.text_bg = "#252526"
        self.text_fg = "#d4d4d4"
        self.connected_color = "#28a745"
        self.error_color = "#dc3545"

        self.root.configure(bg=self.bg_color)

        tk.Label(root, text="COM Port:", bg=self.bg_color, fg=self.fg_color).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        tk.Label(root, text="Baud Rate:", bg=self.bg_color, fg=self.fg_color).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        tk.Label(root, text="Distance (cm):", bg=self.bg_color, fg=self.fg_color).grid(row=2, column=0, padx=5, pady=5, sticky='e')

        self.port_combo = ttk.Combobox(root, values=self.get_ports(), state="readonly")
        self.baud_combo = ttk.Combobox(root, values=["9600", "115200", "57600", "38400", "19200", "4800"], state="readonly")
        self.distance_var = tk.StringVar()
        self.distance_entry = tk.Entry(root, textvariable=self.distance_var, state='readonly', justify='center')

        self.port_combo.grid(row=0, column=1, padx=5, pady=5)
        self.baud_combo.grid(row=1, column=1, padx=5, pady=5)
        self.distance_entry.grid(row=2, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(root, bg=self.bg_color)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)

        self.auto_btn = tk.Button(btn_frame, text="Auto Detect & Connect", command=self.auto_detect_connect, bg="#ffaa00", fg="black")
        self.auto_btn.pack(side='left', padx=5)

        self.connect_btn = tk.Button(btn_frame, text="Connect", command=self.connect_serial, bg=self.button_color, fg="white")
        self.connect_btn.pack(side='left', padx=5)

        self.disconnect_btn = tk.Button(btn_frame, text="Disconnect", command=self.disconnect_serial, bg="#cc0000", fg="white", state='disabled')
        self.disconnect_btn.pack(side='left', padx=5)

        self.output_text = tk.Text(root, height=10, width=50, state='disabled',
                                   bg=self.text_bg, fg=self.text_fg, insertbackground="white")
        self.output_text.grid(row=4, column=0, columnspan=2, padx=10, pady=5)

        self.status_label = tk.Label(root, text="Not connected", bg=self.bg_color, fg=self.error_color)
        self.status_label.grid(row=5, column=0, columnspan=2, pady=5)

        tk.Label(root, text="Sampling Rate:", bg=self.bg_color, fg=self.fg_color).grid(row=6, column=0, sticky='e')
        tk.Label(root, textvariable=self.sampling_rate, bg=self.bg_color, fg=self.fg_color).grid(row=6, column=1, sticky='w')

        # Matplotlib Figure for live plot
        self.fig, self.ax = plt.subplots(figsize=(5, 3))
        self.line, = self.ax.plot([], [], 'c-', label='Distance')
        self.ax.set_title("Live Distance Plot")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Distance (cm)")
        self.ax.legend()
        self.ax.grid(True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().grid(row=7, column=0, columnspan=2, pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Start periodic graph update
        self.update_graph()

    def get_ports(self):
        return [port.device for port in serial.tools.list_ports.comports()]

    def auto_detect_connect(self):
        ports = self.get_ports()
        if not ports:
            messagebox.showerror("No Ports", "No COM ports found.")
            return

        test_bauds = [115200, 9600, 57600, 38400, 19200, 4800]
        for port in ports:
            for baud in test_bauds:
                try:
                    ser = serial.Serial(port, baud, timeout=1)
                    time.sleep(1)
                    line = ser.readline().decode(errors='ignore').strip()
                    ser.close()
                    if re.search(r"\d+", line):
                        self.port_combo.set(port)
                        self.baud_combo.set(str(baud))
                        self.connect_serial()
                        return
                except:
                    continue
        messagebox.showerror("Auto Detect Failed", "No matching device found.")

    def connect_serial(self):
        port = self.port_combo.get().strip()
        baud = self.baud_combo.get().strip()
        try:
            self.ser = serial.Serial(port, int(baud), timeout=1)
            self.reading = True
            self.update_output(f"Connected to {port} at {baud} baud\n", color=self.connected_color)
            self.status_label.config(text="Connected", fg=self.connected_color)
            self.connect_btn.config(state='disabled')
            self.disconnect_btn.config(state='normal')
            threading.Thread(target=self.read_serial_data, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))
            self.status_label.config(text="Connection Failed", fg=self.error_color)

    def disconnect_serial(self):
        self.reading = False
        if self.ser and self.ser.is_open:
            self.ser.close()
        self.update_output("Disconnected from serial port\n", color=self.error_color)
        self.status_label.config(text="Disconnected", fg=self.error_color)
        self.connect_btn.config(state='normal')
        self.disconnect_btn.config(state='disabled')
        self.distance_var.set("")
        self.data.clear()
        self.timestamps.clear()

    def read_serial_data(self):
        while self.reading:
            try:
                if self.ser.in_waiting > 0:
                    line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    self.update_output(line + '\n')
                    self.extract_distance(line)
            except Exception as e:
                self.update_output(f"Error: {str(e)}\n", color=self.error_color)
                self.disconnect_serial()
                break

    def extract_distance(self, line):
        match = re.search(r"([-+]?\d*\.\d+|\d+)", line)
        if match:
            distance = float(match.group(0))
            self.distance_var.set(f"{distance:.2f}")
            now = time.time()
            if self.last_time:
                rate = 1 / (now - self.last_time)
                self.sampling_rate.set(f"{rate:.2f} Hz")
            self.last_time = now
            self.data.append(distance)
            self.timestamps.append(time.time())
        else:
            self.distance_var.set("")

    def update_output(self, message, color=None):
        self.output_text.config(state='normal')
        self.output_text.insert(tk.END, message)
        if color:
            start = self.output_text.index("end - 1 lines")
            end = self.output_text.index("end")
            self.output_text.tag_add("colored", start, end)
            self.output_text.tag_config("colored", foreground=color)
        self.output_text.see(tk.END)
        self.output_text.config(state='disabled')

    def update_graph(self):
        if self.data:
            times = np.array(self.timestamps) - self.timestamps[0]
            distances = np.array(self.data)
            self.line.set_data(times, distances)
            self.ax.set_xlim(max(0, times.min()), times.max() + 0.1)
            self.ax.set_ylim(min(distances) - 5, max(distances) + 5)

            # Add moving average, min, max
            if len(distances) > 3:
                avg = np.mean(distances[-5:])
                self.ax.set_title(f"Live Distance Plot | Avg: {avg:.2f} cm | Min: {np.min(distances):.2f} | Max: {np.max(distances):.2f}")

        self.canvas.draw()
        self.root.after(200, self.update_graph)

    def on_close(self):
        self.disconnect_serial()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SerialGUI(root)
    root.mainloop()
