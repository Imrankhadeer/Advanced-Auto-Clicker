import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from pynput import mouse, keyboard
import json
import os
import pystray
from PIL import Image, ImageDraw, ImageTk
import sys

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Auto Clicker")
        self.root.geometry("380x580")
        self.root.resizable(False, False)
        self.root.protocol('WM_DELETE_WINDOW', self.hide_window)

        # App Icon
        try:
            icon_path = resource_path("image.ico")
            self.icon_photo = ImageTk.PhotoImage(Image.open(icon_path))
            self.root.iconphoto(True, self.icon_photo)
        except Exception as e:
            pass

        # Style
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Controllers
        self.mouse = mouse.Controller()
        self.keyboard = keyboard.Controller()

        # State Variables
        self.running_click = False
        self.recording = False
        self.playing = False
        
        self.recorded_events = []
        self.start_time = 0

        # Hotkeys
        self.start_stop_key = keyboard.Key.f6
        self.record_hotkey = keyboard.Key.f7
        self.play_hotkey = keyboard.Key.f8
        self.waiting_for_key = None

        self.setup_ui()
        # Defer starting listeners to let the UI open instantly
        self.root.after(50, self.start_listeners)

    def hide_window(self):
        self.root.withdraw()
        try:
            icon_path = resource_path("image.ico")
            image = Image.open(icon_path)
        except:
            image = Image.new('RGB', (64, 64), 'red')

        menu = pystray.Menu(
            pystray.MenuItem('Show', self.show_window), 
            pystray.MenuItem('Quit', self.quit_window)
        )
        self.icon = pystray.Icon("Auto Clicker", image, "Auto Clicker", menu)
        threading.Thread(target=self.icon.run, daemon=True).start()

    def show_window(self, icon, item):
        self.icon.stop()
        self.root.after(0, self.root.deiconify)

    def quit_window(self, icon, item):
        self.icon.stop()
        os._exit(0)

    def setup_ui(self):
        # Notebook for Tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(expand=True, fill='both', padx=10, pady=10)

        # Tab 1: Auto Clicker
        self.tab_clicker = ttk.Frame(notebook)
        notebook.add(self.tab_clicker, text='Auto Clicker')

        # Tab 2: Record & Playback
        self.tab_macro = ttk.Frame(notebook)
        notebook.add(self.tab_macro, text='Record & Playback')

        self.setup_clicker_tab()
        self.setup_macro_tab()
        
        # Global Hotkey info
        info_frame = ttk.LabelFrame(self.root, text="Global Hotkeys")
        info_frame.pack(fill='x', padx=10, pady=5)
        
        self.lbl_start_key = ttk.Label(info_frame, text=f"Start/Stop Clicker: {self.start_stop_key}", font=('Arial', 10, 'bold'))
        self.lbl_start_key.grid(row=0, column=0, sticky='w', padx=5, pady=2)
        ttk.Button(info_frame, text="Change", command=lambda: self.set_waiting_key('start_stop')).grid(row=0, column=1, padx=5)

        self.lbl_record_key = ttk.Label(info_frame, text=f"Start/Stop Recording: {self.record_hotkey}", font=('Arial', 10, 'bold'))
        self.lbl_record_key.grid(row=1, column=0, sticky='w', padx=5, pady=2)
        ttk.Button(info_frame, text="Change", command=lambda: self.set_waiting_key('record')).grid(row=1, column=1, padx=5)

        self.lbl_play_key = ttk.Label(info_frame, text=f"Start/Stop Playback: {self.play_hotkey}", font=('Arial', 10, 'bold'))
        self.lbl_play_key.grid(row=2, column=0, sticky='w', padx=5, pady=2)
        ttk.Button(info_frame, text="Change", command=lambda: self.set_waiting_key('play')).grid(row=2, column=1, padx=5)

    def set_waiting_key(self, action):
        self.waiting_for_key = action
        if action == 'start_stop':
            self.lbl_start_key.config(text="Start/Stop Clicker: Press any key...")
        elif action == 'record':
            self.lbl_record_key.config(text="Start/Stop Recording: Press any key...")
        elif action == 'play':
            self.lbl_play_key.config(text="Start/Stop Playback: Press any key...")

    def setup_clicker_tab(self):
        # Interval Settings
        frame_interval = ttk.LabelFrame(self.tab_clicker, text="Click Interval")
        frame_interval.pack(fill='x', padx=10, pady=10)

        self.var_hours = tk.IntVar(value=0)
        self.var_mins = tk.IntVar(value=0)
        self.var_secs = tk.IntVar(value=0)
        self.var_ms = tk.IntVar(value=100)

        ttk.Label(frame_interval, text="Hours").grid(row=0, column=0, padx=5, pady=5)
        ttk.Spinbox(frame_interval, from_=0, to=24, textvariable=self.var_hours, width=5).grid(row=1, column=0, padx=5)
        
        ttk.Label(frame_interval, text="Mins").grid(row=0, column=1, padx=5, pady=5)
        ttk.Spinbox(frame_interval, from_=0, to=60, textvariable=self.var_mins, width=5).grid(row=1, column=1, padx=5)
        
        ttk.Label(frame_interval, text="Secs").grid(row=0, column=2, padx=5, pady=5)
        ttk.Spinbox(frame_interval, from_=0, to=60, textvariable=self.var_secs, width=5).grid(row=1, column=2, padx=5)
        
        ttk.Label(frame_interval, text="Millisecs").grid(row=0, column=3, padx=5, pady=5)
        ttk.Spinbox(frame_interval, from_=0, to=1000, textvariable=self.var_ms, width=8).grid(row=1, column=3, padx=5)

        # Click Options
        frame_options = ttk.LabelFrame(self.tab_clicker, text="Click Options")
        frame_options.pack(fill='x', padx=10, pady=10)

        ttk.Label(frame_options, text="Button Type:").grid(row=0, column=0, padx=5, pady=5)
        self.var_button_type = tk.StringVar(value="Mouse")
        ttk.Combobox(frame_options, textvariable=self.var_button_type, values=["Mouse", "Keyboard"], state="readonly", width=10).grid(row=0, column=1, padx=5)
        
        ttk.Label(frame_options, text="Button/Key:").grid(row=0, column=2, padx=5, pady=5)
        self.var_button = tk.StringVar(value="Left")
        self.cb_button = ttk.Combobox(frame_options, textvariable=self.var_button, values=["Left", "Right", "Middle"], state="normal", width=10)
        self.cb_button.grid(row=0, column=3, padx=5)

        self.var_button_type.trace('w', self.update_button_options)

        # Click Type
        ttk.Label(frame_options, text="Click Type:").grid(row=1, column=0, padx=5, pady=5)
        self.var_click_type = tk.StringVar(value="Single")
        ttk.Combobox(frame_options, textvariable=self.var_click_type, values=["Single", "Double", "Hold"], state="readonly", width=10).grid(row=1, column=1, padx=5)
        
        # Status
        self.lbl_status = ttk.Label(self.tab_clicker, text="Status: Stopped", font=('Arial', 12, 'bold'), foreground='red')
        self.lbl_status.pack(pady=20)

    def update_button_options(self, *args):
        if self.var_button_type.get() == "Mouse":
            self.cb_button.config(values=["Left", "Right", "Middle"])
            self.var_button.set("Left")
        else:
            self.cb_button.config(values=["space", "enter", "a", "b", "c", "1", "2", "3"])
            self.var_button.set("space")

    def setup_macro_tab(self):
        # Macro Controls
        frame_controls = ttk.LabelFrame(self.tab_macro, text="Controls")
        frame_controls.pack(fill='x', padx=10, pady=10)

        self.lbl_macro_status = ttk.Label(frame_controls, text="Status: Idle", font=('Arial', 12, 'bold'), foreground='blue')
        self.lbl_macro_status.pack(pady=5)
        
        btn_frame = ttk.Frame(self.tab_macro)
        btn_frame.pack(fill='x', padx=10, pady=5)

        ttk.Button(btn_frame, text="Clear Record", command=self.clear_record).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Save Macro", command=self.save_macro).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Load Macro", command=self.load_macro).pack(side='left', padx=5)

        # Event List
        frame_list = ttk.LabelFrame(self.tab_macro, text="Recorded Events")
        frame_list.pack(fill='both', expand=True, padx=10, pady=10)

        self.listbox_events = tk.Listbox(frame_list)
        self.listbox_events.pack(fill='both', expand=True, padx=5, pady=5)

    def start_listeners(self):
        self.key_listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.key_listener.start()
        
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.mouse_listener.start()

    def get_interval(self):
        h = self.var_hours.get() * 3600
        m = self.var_mins.get() * 60
        s = self.var_secs.get()
        ms = self.var_ms.get() / 1000.0
        return h + m + s + ms

    def toggle_clicker(self):
        if self.running_click:
            self.running_click = False
            self.lbl_status.config(text="Status: Stopped", foreground='red')
        else:
            self.running_click = True
            self.lbl_status.config(text="Status: Running", foreground='green')
            threading.Thread(target=self.clicker_thread, daemon=True).start()

    def clicker_thread(self):
        interval = self.get_interval()
        if interval <= 0:
            interval = 0.1
            
        btn_type = self.var_button_type.get()
        btn = self.var_button.get()
        click_type = self.var_click_type.get()
        clicks = 2 if click_type == "Double" else 1

        if btn_type == "Mouse":
            m_btn = mouse.Button.left
            if btn == "Right": m_btn = mouse.Button.right
            elif btn == "Middle": m_btn = mouse.Button.middle

            if click_type == "Hold":
                self.mouse.press(m_btn)
                while self.running_click:
                    time.sleep(0.05)
                self.mouse.release(m_btn)
                return
        else:
            k_btn = btn
            if len(k_btn) > 1:
                try:
                    k_btn = getattr(keyboard.Key, k_btn)
                except AttributeError:
                    k_btn = keyboard.KeyCode.from_char(k_btn[0])
            else:
                k_btn = keyboard.KeyCode.from_char(k_btn)

            if click_type == "Hold":
                self.keyboard.press(k_btn)
                while self.running_click:
                    time.sleep(0.05)
                self.keyboard.release(k_btn)
                return

        while self.running_click:
            if btn_type == "Mouse":
                self.mouse.click(m_btn, clicks)
            else:
                for _ in range(clicks):
                    self.keyboard.tap(k_btn)

            time.sleep(interval)

    def toggle_recording(self):
        if self.recording:
            self.recording = False
            self.lbl_macro_status.config(text="Status: Idle", foreground='blue')
        else:
            self.recorded_events.clear()
            self.listbox_events.delete(0, tk.END)
            self.recording = True
            self.start_time = time.time()
            self.lbl_macro_status.config(text="Status: Recording...", foreground='red')

    def toggle_playback(self):
        if self.playing:
            self.playing = False
            self.lbl_macro_status.config(text="Status: Idle", foreground='blue')
        else:
            if not self.recorded_events:
                return
            self.playing = True
            self.lbl_macro_status.config(text="Status: Playing...", foreground='green')
            threading.Thread(target=self.playback_thread, daemon=True).start()

    def playback_thread(self):
        start_time = time.time()
        for idx, event in enumerate(self.recorded_events):
            if not self.playing:
                break
                
            event_time = event['time']
            current_time = time.time() - start_time
            
            if event_time > current_time:
                time.sleep(event_time - current_time)
                
            try:
                if event['type'] == 'mouse_click':
                    btn = getattr(mouse.Button, event['button'].split('.')[1])
                    if event['pressed']:
                        self.mouse.press(btn)
                    else:
                        self.mouse.release(btn)
                elif event['type'] == 'key_press':
                    key_str = event['key']
                    key = self.parse_key(key_str)
                    self.keyboard.press(key)
                elif event['type'] == 'key_release':
                    key_str = event['key']
                    key = self.parse_key(key_str)
                    self.keyboard.release(key)
            except Exception as e:
                print(f"Error replaying event: {e}")

        self.playing = False
        self.root.after(0, lambda: self.lbl_macro_status.config(text="Status: Idle", foreground='blue'))

    def parse_key(self, key_str):
        if key_str.startswith('Key.'):
            return getattr(keyboard.Key, key_str.split('.')[1])
        else:
            return keyboard.KeyCode.from_char(key_str.replace("'", ""))

    def on_press(self, key):
        if self.waiting_for_key:
            if self.waiting_for_key == 'start_stop':
                self.start_stop_key = key
                self.root.after(0, lambda: self.lbl_start_key.config(text=f"Start/Stop Clicker: {key}"))
            elif self.waiting_for_key == 'record':
                self.record_hotkey = key
                self.root.after(0, lambda: self.lbl_record_key.config(text=f"Start/Stop Recording: {key}"))
            elif self.waiting_for_key == 'play':
                self.play_hotkey = key
                self.root.after(0, lambda: self.lbl_play_key.config(text=f"Start/Stop Playback: {key}"))
            self.waiting_for_key = None
            return

        if key == self.start_stop_key:
            self.root.after(0, self.toggle_clicker)
        elif key == self.record_hotkey:
            self.root.after(0, self.toggle_recording)
        elif key == self.play_hotkey:
            self.root.after(0, self.toggle_playback)
            
        if self.recording and key not in [self.start_stop_key, self.record_hotkey, self.play_hotkey]:
            elapsed = time.time() - self.start_time
            self.recorded_events.append({
                'time': elapsed,
                'type': 'key_press',
                'key': str(key)
            })
            self.root.after(0, lambda: self.listbox_events.insert(tk.END, f"{elapsed:.2f}s: Key {key} pressed"))

    def on_release(self, key):
        if hasattr(self, 'waiting_for_key') and self.waiting_for_key:
            return

        if self.recording and key not in [self.start_stop_key, self.record_hotkey, self.play_hotkey]:
            elapsed = time.time() - self.start_time
            self.recorded_events.append({
                'time': elapsed,
                'type': 'key_release',
                'key': str(key)
            })
            self.root.after(0, lambda: self.listbox_events.insert(tk.END, f"{elapsed:.2f}s: Key {key} released"))

    def on_click(self, x, y, button, pressed):
        if self.recording:
            elapsed = time.time() - self.start_time
            self.recorded_events.append({
                'time': elapsed,
                'type': 'mouse_click',
                'button': str(button),
                'pressed': pressed,
                'x': x,
                'y': y
            })
            state = "pressed" if pressed else "released"
            self.root.after(0, lambda: self.listbox_events.insert(tk.END, f"{elapsed:.2f}s: Mouse {button} {state} at {x},{y}"))

    def clear_record(self):
        self.recorded_events.clear()
        self.listbox_events.delete(0, tk.END)

    def save_macro(self):
        if not self.recorded_events:
            messagebox.showwarning("Warning", "No events to save!")
            return
        try:
            with open('macro.json', 'w') as f:
                json.dump(self.recorded_events, f)
            messagebox.showinfo("Success", "Macro saved to macro.json")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save macro: {e}")

    def load_macro(self):
        if os.path.exists('macro.json'):
            try:
                with open('macro.json', 'r') as f:
                    self.recorded_events = json.load(f)
                self.listbox_events.delete(0, tk.END)
                for event in self.recorded_events:
                    desc = ""
                    if event['type'] == 'mouse_click':
                        state = "pressed" if event['pressed'] else "released"
                        desc = f"{event['time']:.2f}s: Mouse {event['button']} {state} at {event['x']},{event['y']}"
                    else:
                        action = "pressed" if event['type'] == 'key_press' else "released"
                        desc = f"{event['time']:.2f}s: Key {event['key']} {action}"
                    self.listbox_events.insert(tk.END, desc)
                messagebox.showinfo("Success", "Macro loaded successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Could not load macro: {e}")
        else:
            messagebox.showwarning("Warning", "No macro.json found!")

if __name__ == "__main__":
    import ctypes
    import sys
    
    # Prevent multiple instances using a Windows Mutex
    ERROR_ALREADY_EXISTS = 183
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "AdvancedAutoClicker_Unique_Mutex")
    if ctypes.windll.kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        # App is already running, exit instantly
        sys.exit(0)

    root = tk.Tk()
    app = AutoClicker(root)
    root.mainloop()
