import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import calendar


class UserWindow:
    def __init__(self, root, db, username, machine_name, token, user_id):
        self.root = root
        self.db = db
        self.username = username
        self.machine_name = machine_name
        self.token = token
        self.user_id = user_id  # Stocker l'ID de l'utilisateur

        self.root.title(f"Gestion des Factures - Utilisateur: {username}")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f4f8')

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.colors = {
            'bg': '#f0f4f8',
            'primary': '#4a90e2',
            'success': '#28a745',
            'warning': '#ffc107',
            'danger': '#dc3545',
            'info': '#17a2b8',
            'dark': '#343a40'
        }

        self.currency_symbol = "Ar"

        self.create_widgets()
        self.refresh_factures()

    def on_closing(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter et fermer cette fenêtre?", parent=self.root):
            self.db.logout_user(self.token)
            self.root.destroy()

    def logout(self):
        if messagebox.askyesno("Déconnexion", "Êtes-vous sûr de vouloir vous déconnecter?", parent=self.root):
            self.db.logout_user(self.token)
            self.root.destroy()

    def create_widgets(self):
        # En-tête
        header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="📝 GESTION DES FACTURES",
                 font=('Arial', 16, 'bold'), bg=self.colors['primary'],
                 fg='white').pack(side=tk.LEFT, padx=20)

        user_info = tk.Label(header_frame, text=f"👤 {self.username} | 💻 {self.machine_name}",
                             font=('Arial', 10), bg=self.colors['primary'], fg='white')
        user_info.pack(side=tk.RIGHT, padx=10)

        logout_btn = tk.Button(header_frame, text="🚪 DÉCONNEXION", command=self.logout,
                               bg='#dc3545', fg='white', font=('Arial', 9, 'bold'),
                               padx=10, pady=5, relief=tk.FLAT, cursor='hand2')
        logout_btn.pack(side=tk.RIGHT, padx=10)

        self.clock_label = tk.Label(header_frame, font=('Arial', 10),
                                    bg=self.colors['primary'], fg='white')
        self.clock_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.update_clock()

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Panneau de saisie
        input_frame = ttk.LabelFrame(main_frame, text="Formulaire de saisie", padding=10)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        fields_frame = tk.Frame(input_frame, bg=self.colors['bg'])
        fields_frame.pack(fill=tk.X)

        # Ligne 1: Nom
        tk.Label(fields_frame, text="Nom du client:", font=('Arial', 10, 'bold'),
                 bg=self.colors['bg']).grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        self.nom_entry = ttk.Entry(fields_frame, width=35, font=('Arial', 10))
        self.nom_entry.grid(row=0, column=1, pady=5, padx=5, sticky='ew')

        # Ligne 2: Date avec calendrier
        tk.Label(fields_frame, text="Date de facture:", font=('Arial', 10, 'bold'),
                 bg=self.colors['bg']).grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)

        date_frame = tk.Frame(fields_frame, bg=self.colors['bg'])
        date_frame.grid(row=1, column=1, pady=5, padx=5, sticky='ew')

        self.date_entry = ttk.Entry(date_frame, width=28, font=('Arial', 10))
        self.date_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        cal_btn = tk.Button(date_frame, text="📅", command=self.open_calendar,
                            bg=self.colors['primary'], fg='white',
                            font=('Arial', 10), width=3,
                            relief=tk.FLAT, cursor='hand2')
        cal_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # Ligne 3: Montant
        tk.Label(fields_frame, text=f"Montant ({self.currency_symbol}):", font=('Arial', 10, 'bold'),
                 bg=self.colors['bg']).grid(row=2, column=0, sticky=tk.W, pady=5, padx=5)
        self.montant_entry = ttk.Entry(fields_frame, width=35, font=('Arial', 10))
        self.montant_entry.grid(row=2, column=1, pady=5, padx=5, sticky='ew')

        # Ligne 4: Catégorie
        tk.Label(fields_frame, text="Catégorie:", font=('Arial', 10, 'bold'),
                 bg=self.colors['bg']).grid(row=3, column=0, sticky=tk.W, pady=5, padx=5)
        self.categorie_combo = ttk.Combobox(fields_frame, values=['Services', 'Produits', 'Abonnements', 'Autres'],
                                            width=32, font=('Arial', 10))
        self.categorie_combo.grid(row=3, column=1, pady=5, padx=5, sticky='ew')
        self.categorie_combo.set('Services')

        # Ligne 5: Statut
        tk.Label(fields_frame, text="Statut:", font=('Arial', 10, 'bold'),
                 bg=self.colors['bg']).grid(row=4, column=0, sticky=tk.W, pady=5, padx=5)
        self.statut_combo = ttk.Combobox(fields_frame, values=['En attente', 'Payée', 'Annulée', 'En retard'],
                                         width=32, font=('Arial', 10))
        self.statut_combo.grid(row=4, column=1, pady=5, padx=5, sticky='ew')
        self.statut_combo.set('En attente')

        fields_frame.grid_columnconfigure(1, weight=1)

        btn_frame = tk.Frame(fields_frame, bg=self.colors['bg'])
        btn_frame.grid(row=5, column=0, columnspan=2, pady=15)

        self.create_button(btn_frame, "➕ AJOUTER", self.add_facture, self.colors['success'])
        self.create_button(btn_frame, "✏️ MODIFIER", self.update_facture, self.colors['warning'])
        self.create_button(btn_frame, "🗑️ SUPPRIMER", self.delete_facture, self.colors['danger'])
        self.create_button(btn_frame, "🔍 RECHERCHER", self.show_search_dialog, self.colors['info'])
        self.create_button(btn_frame, "🔄 RAFRAÎCHIR", self.refresh_factures, self.colors['primary'])

        # Tableau des factures
        table_frame = ttk.LabelFrame(main_frame, text="Mes factures", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        tree_container = tk.Frame(table_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(tree_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.facture_tree = ttk.Treeview(tree_container,
                                         columns=('num', 'nom', 'date', 'montant', 'statut', 'categorie'),
                                         show='headings', height=12,
                                         yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.facture_tree.yview)

        columns = [('num', 'N° Facture', 80), ('nom', 'Nom Client', 200),
                   ('date', 'Date Facture', 100), ('montant', f'Montant ({self.currency_symbol})', 120),
                   ('statut', 'Statut', 100), ('categorie', 'Catégorie', 100)]

        for col, text, width in columns:
            self.facture_tree.heading(col, text=text)
            self.facture_tree.column(col, width=width, anchor=tk.CENTER)

        self.facture_tree.pack(fill=tk.BOTH, expand=True)
        self.facture_tree.bind('<<TreeviewSelect>>', self.on_facture_select)

        self.status_bar = tk.Label(self.root, text=f"Connecté en tant que: {self.username}",
                                   bd=1, relief=tk.SUNKEN, anchor=tk.W,
                                   bg='white', font=('Arial', 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def create_button(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, command=command, bg=color, fg='white',
                        font=('Arial', 10, 'bold'), padx=15, pady=8,
                        relief=tk.FLAT, cursor='hand2')
        btn.pack(side=tk.LEFT, padx=5)
        return btn

    def update_clock(self):
        current_time = datetime.now().strftime("%H:%M:%S")
        current_date = datetime.now().strftime("%d/%m/%Y")
        self.clock_label.config(text=f"{current_date} | {current_time}")
        self.root.after(1000, self.update_clock)

    def open_calendar(self):
        # Même code que précédemment (inchangé)
        cal_dialog = tk.Toplevel(self.root)
        cal_dialog.title("Sélectionner une date")
        cal_dialog.geometry("300x280")
        cal_dialog.configure(bg=self.colors['bg'])
        cal_dialog.transient(self.root)
        cal_dialog.grab_set()

        cal_dialog.update_idletasks()
        x = (cal_dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (cal_dialog.winfo_screenheight() // 2) - (280 // 2)
        cal_dialog.geometry(f'+{x}+{y}')

        try:
            current_date = datetime.strptime(self.date_entry.get(), "%Y-%m-%d")
        except:
            current_date = datetime.now()

        current_year = current_date.year
        current_month = current_date.month

        year_var = tk.IntVar(value=current_year)
        month_var = tk.IntVar(value=current_month)

        control_frame = tk.Frame(cal_dialog, bg=self.colors['bg'])
        control_frame.pack(pady=10)

        def change_month(delta):
            new_month = month_var.get() + delta
            if new_month > 12:
                month_var.set(1)
                year_var.set(year_var.get() + 1)
            elif new_month < 1:
                month_var.set(12)
                year_var.set(year_var.get() - 1)
            else:
                month_var.set(new_month)
            update_calendar()

        tk.Button(control_frame, text="◀", command=lambda: change_month(-1),
                  bg=self.colors['primary'], fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=5)

        month_label = tk.Label(control_frame, text="", font=('Arial', 12, 'bold'),
                               bg=self.colors['bg'], fg=self.colors['dark'], width=15)
        month_label.pack(side=tk.LEFT, padx=10)

        tk.Button(control_frame, text="▶", command=lambda: change_month(1),
                  bg=self.colors['primary'], fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=5)

        cal_frame = tk.Frame(cal_dialog, bg='white')
        cal_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        def update_calendar():
            for widget in cal_frame.winfo_children():
                widget.destroy()

            year = year_var.get()
            month = month_var.get()
            month_label.config(text=f"{calendar.month_name[month]} {year}")

            days = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
            for i, day in enumerate(days):
                tk.Label(cal_frame, text=day, font=('Arial', 9, 'bold'),
                         bg='white', fg=self.colors['primary'], width=6).grid(row=0, column=i, pady=5)

            cal = calendar.monthcalendar(year, month)
            for week_num, week in enumerate(cal):
                for day_num, day in enumerate(week):
                    if day != 0:
                        btn = tk.Button(cal_frame, text=str(day), width=6, height=2,
                                        bg='white', fg=self.colors['dark'],
                                        relief=tk.FLAT, cursor='hand2',
                                        command=lambda d=day: select_date(year, month, d))
                        btn.grid(row=week_num + 1, column=day_num, padx=1, pady=1)

                        if day == current_date.day and month == current_date.month and year == current_date.year:
                            btn.configure(bg=self.colors['primary'], fg='white')

        def select_date(year, month, day):
            selected_date = f"{year}-{month:02d}-{day:02d}"
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, selected_date)
            cal_dialog.destroy()

        update_calendar()

    def format_currency(self, amount):
        return f"{amount:,.0f} {self.currency_symbol}".replace(',', ' ')

    def facture_to_tree_values(self, facture):
        num_facture = facture[0]
        nom = facture[2]
        date_facture = facture[3]
        montant = facture[4]
        statut = facture[5]
        categorie = facture[6]
        if isinstance(montant, (int, float)):
            montant = self.format_currency(montant)
        return [num_facture, nom, date_facture, montant, statut, categorie]

    def add_facture(self):
        nom = self.nom_entry.get().strip()
        date_facture = self.date_entry.get().strip()
        montant = self.montant_entry.get().strip()
        categorie = self.categorie_combo.get()
        statut = self.statut_combo.get()

        if not nom or not date_facture or not montant:
            messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs", parent=self.root)
            return

        try:
            montant = float(montant.replace(',', '.'))
            datetime.strptime(date_facture, "%Y-%m-%d")

            success, result = self.db.insert_facture(nom, date_facture, montant, statut, categorie)
            if success:
                self.refresh_factures()
                self.clear_form()
                self.status_bar.config(text=f"✅ Facture ajoutée avec succès! Montant: {self.format_currency(montant)}")
                self.root.after(3000, lambda: self.status_bar.config(text=f"Connecté en tant que: {self.username}"))
            else:
                messagebox.showerror("Erreur", result, parent=self.root)
        except ValueError as e:
            messagebox.showerror("Erreur", f"Format invalide: {str(e)}", parent=self.root)

    def update_facture(self):
        selected = self.facture_tree.selection()
        if not selected:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une facture", parent=self.root)
            return

        nom = self.nom_entry.get().strip()
        date_facture = self.date_entry.get().strip()
        montant = self.montant_entry.get().strip()
        categorie = self.categorie_combo.get()
        statut = self.statut_combo.get()

        if not nom or not date_facture or not montant:
            messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs", parent=self.root)
            return

        try:
            num_facture = self.facture_tree.item(selected[0])['values'][0]
            montant = float(montant.replace(',', '.'))
            datetime.strptime(date_facture, "%Y-%m-%d")

            success, message = self.db.update_facture(num_facture, nom, date_facture, montant, statut, categorie, self.user_id)
            if success:
                self.refresh_factures()
                self.clear_form()
                self.status_bar.config(text=f"✏️ Facture N°{num_facture} modifiée avec succès!")
                self.root.after(3000, lambda: self.status_bar.config(text=f"Connecté en tant que: {self.username}"))
            else:
                messagebox.showerror("Erreur", message, parent=self.root)
        except ValueError as e:
            messagebox.showerror("Erreur", f"Format invalide: {str(e)}", parent=self.root)

    def delete_facture(self):
        selected = self.facture_tree.selection()
        if not selected:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une facture", parent=self.root)
            return

        num_facture = self.facture_tree.item(selected[0])['values'][0]
        nom_client = self.facture_tree.item(selected[0])['values'][1]

        if messagebox.askyesno("Confirmation",
                               f"⚠️ Êtes-vous sûr de vouloir supprimer la facture N°{num_facture} de {nom_client}?", parent=self.root):
            success, message = self.db.delete_facture(num_facture, self.user_id)
            if success:
                self.refresh_factures()
                self.clear_form()
                self.status_bar.config(text=f"🗑️ Facture N°{num_facture} supprimée avec succès!")
                self.root.after(3000, lambda: self.status_bar.config(text=f"Connecté en tant que: {self.username}"))
            else:
                messagebox.showerror("Erreur", message, parent=self.root)

    def show_search_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Recherche de factures")
        dialog.geometry("600x450")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (450 // 2)
        dialog.geometry(f'+{x}+{y}')

        title_frame = tk.Frame(dialog, bg=self.colors['primary'], height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="🔍 Rechercher des factures",
                 font=('Arial', 14, 'bold'), bg=self.colors['primary'],
                 fg='white').pack(expand=True)

        search_frame = tk.Frame(dialog, bg=self.colors['bg'], padx=20, pady=20)
        search_frame.pack(fill=tk.X)

        tk.Label(search_frame, text="Rechercher par nom ou numéro:",
                 font=('Arial', 10), bg=self.colors['bg']).pack(anchor=tk.W)

        search_entry = ttk.Entry(search_frame, width=50, font=('Arial', 10))
        search_entry.pack(fill=tk.X, pady=10)

        result_frame = tk.Frame(dialog, bg=self.colors['bg'], padx=20)
        result_frame.pack(fill=tk.BOTH, expand=True)

        result_tree = ttk.Treeview(result_frame, columns=('num', 'nom', 'date', 'montant', 'statut', 'categorie'),
                                   show='headings', height=10)
        result_tree.pack(fill=tk.BOTH, expand=True)

        columns = [('num', 'N°', 80), ('nom', 'Nom', 150), ('date', 'Date', 100),
                   ('montant', f'Montant ({self.currency_symbol})', 120), ('statut', 'Statut', 100),
                   ('categorie', 'Catégorie', 100)]

        for col, text, width in columns:
            result_tree.heading(col, text=text)
            result_tree.column(col, width=width)

        def search():
            keyword = search_entry.get()
            results = self.db.search_factures_for_user(keyword, self.user_id)
            for item in result_tree.get_children():
                result_tree.delete(item)
            for result in results:
                values = self.facture_to_tree_values(result)
                result_tree.insert('', tk.END, values=values)

            result_count_label = tk.Label(result_frame, text=f"📊 {len(results)} résultat(s) trouvé(s)",
                                          font=('Arial', 9), bg=self.colors['bg'])
            result_count_label.pack(pady=5)
            result_count_label.after(3000, result_count_label.destroy)

        ttk.Button(search_frame, text="Rechercher", command=search).pack(pady=10)
        search_entry.bind('<Return>', lambda e: search())

    def on_facture_select(self, event):
        selected = self.facture_tree.selection()
        if selected:
            values = self.facture_tree.item(selected[0])['values']
            self.nom_entry.delete(0, tk.END)
            self.nom_entry.insert(0, values[1])
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, values[2])
            self.montant_entry.delete(0, tk.END)
            montant_value = str(values[3]).replace(f' {self.currency_symbol}', '').replace(' ', '')
            self.montant_entry.insert(0, montant_value)
            if len(values) > 4:
                self.statut_combo.set(values[4])
                self.categorie_combo.set(values[5])

    def clear_form(self):
        self.nom_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.montant_entry.delete(0, tk.END)
        self.statut_combo.set('En attente')
        self.categorie_combo.set('Services')

    def refresh_factures(self):
        if not hasattr(self, 'facture_tree'):
            return

        for item in self.facture_tree.get_children():
            self.facture_tree.delete(item)

        factures = self.db.get_factures_for_user(self.user_id)
        for facture in factures:
            values = self.facture_to_tree_values(facture)
            self.facture_tree.insert('', tk.END, values=values)

        self.status_bar.config(text=f"✅ {len(factures)} facture(s) chargée(s) - Connecté en tant que: {self.username}")
