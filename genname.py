import requests
import time
import random
import threading
import tkinter as tk
from tkinter import ttk, messagebox

MOJANG_API_URL = "https://api.mojang.com/users/profiles/minecraft/{}"

def check_username(username):
    try:
        while True:
            response = requests.get(MOJANG_API_URL.format(username), timeout=10)
            if response.status_code == 200:
                data = response.json()
                return False
            elif response.status_code == 204:
                return True
            elif response.status_code == 429:
                time.sleep(2)
                continue
            else:
                return True
    except Exception:
        return False

def generate_clean_name(vowels_exclude="", consonants_exclude="", patterns=[]):
    base_vowels = "aeiou"
    base_consonants = "bcdfghjklmnpqrstvwxyz"
    vowels = ''.join([v for v in base_vowels if v not in vowels_exclude])
    consonants = ''.join([c for c in base_consonants if c not in consonants_exclude])
    if not vowels or not consonants:
        raise ValueError("At least one vowel and one consonant must remain.")
    pattern = random.choice(patterns)
    name = ""
    for char in pattern:
        if char == "c":
            name += random.choice(consonants)
        elif char == "v":
            name += random.choice(vowels)
    return name

class NameGenGUI:
    def __init__(self, root):
        self.root = root
        root.title("Minecraft NameGen by vuacy")
        self.pattern_var = tk.StringVar(value="cvcvc")
        self.patterns_entry = tk.Entry(root, textvariable=self.pattern_var, width=30)
        self.patterns_entry.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(
            root,
            text="Patterns (comma-separated, e.g. cvcvc,cvvcc)\nc = consonant, v = vowel"
        ).grid(row=0, column=0, sticky="e")

        self.vowels_var = tk.StringVar()
        self.vowels_entry = tk.Entry(root, textvariable=self.vowels_var, width=10)
        self.vowels_entry.grid(row=1, column=1, padx=5, pady=5)
        tk.Label(root, text="Exclude vowels (e.g. aei):").grid(row=1, column=0, sticky="e")

        self.cons_var = tk.StringVar()
        self.cons_entry = tk.Entry(root, textvariable=self.cons_var, width=10)
        self.cons_entry.grid(row=2, column=1, padx=5, pady=5)
        tk.Label(root, text="Exclude consonants (e.g. bc):").grid(row=2, column=0, sticky="e")

        self.count_var = tk.IntVar(value=10)
        self.count_spin = tk.Spinbox(root, from_=1, to=200, textvariable=self.count_var, width=5)
        self.count_spin.grid(row=3, column=1, padx=5, pady=5)
        tk.Label(root, text="Number of names:").grid(row=3, column=0, sticky="e")

        self.start_btn = tk.Button(root, text="Start search", command=self.start_search)
        self.start_btn.grid(row=4, column=0, columnspan=2, pady=10)

        self.result_list = tk.Listbox(root, width=40, height=15)
        self.result_list.grid(row=5, column=0, columnspan=2, padx=5, pady=5)

        self.progress = ttk.Progressbar(root, orient="horizontal", length=300, mode="determinate")
        self.progress.grid(row=6, column=0, columnspan=2, pady=5)

    def start_search(self):
        self.result_list.delete(0, tk.END)
        try:
            patterns = [p.strip() for p in self.pattern_var.get().split(",") if p.strip()]
            vowels_exclude = self.vowels_var.get()
            cons_exclude = self.cons_var.get()
            count = self.count_var.get()
            if not patterns:
                messagebox.showerror("Error", "Please provide at least one pattern!")
                return
            self.progress["maximum"] = count
            threading.Thread(target=self.search_names, args=(patterns, vowels_exclude, cons_exclude, count), daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def search_names(self, patterns, vowels_exclude, cons_exclude, count):
        found = set()
        i = 0
        while len(found) < count:
            try:
                name = generate_clean_name(vowels_exclude, cons_exclude, patterns)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
                return
            if name in found:
                continue
            if check_username(name):
                found.add(name)
                self.root.after(0, lambda n=name: self.result_list.insert(tk.END, n))
                self.root.after(0, lambda: self.progress.step(1))
            time.sleep(0.1)
        self.root.after(0, lambda: self.progress.stop())

if __name__ == "__main__":
    root = tk.Tk()
    app = NameGenGUI(root)
    root.mainloop()