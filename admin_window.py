import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class AdminWindow:
    def __init__(self, root, db, username, token):
        self.root = root
        self.db = db
        self.username = username
        self.token = token
        self.root.title(f"Administration - {username}")
        self.root.geometry("1300x750")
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

        self.last_audit_count = 0

        # Créer les widgets
        self.create_widgets()

        # Charger les données
        self.refresh_stats()
        self.refresh_audit()

        # Démarrer l'auto-refresh
        self.start_auto_refresh()

    def on_closing(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter et fermer cette fenêtre?", parent=self.root):
            self.db.logout_user(self.token)
            self.root.destroy()

    def logout(self):
        if messagebox.askyesno("Déconnexion", "Êtes-vous sûr de vouloir vous déconnecter?", parent=self.root):
            self.db.logout_user(self.token)
            self.root.destroy()

    def start_auto_refresh(self):
        self.auto_refresh()

    def auto_refresh(self):
        try:
            if hasattr(self, 'root') and self.root.winfo_exists():
                current_count = self.db.get_audit_count()

                if current_count != self.last_audit_count:
                    self.refresh_stats()
                    self.refresh_audit()

                    if hasattr(self, 'status_bar'):
                        new_actions = current_count - self.last_audit_count
                        if new_actions > 0:
                            self.status_bar.config(
                                text=f"✨ {new_actions} nouvelle(s) action(s) détectée(s) - {datetime.now().strftime('%H:%M:%S')}"
                            )
                            self.root.after(3000, lambda: self.status_bar.config(
                                text=f"Connecté en tant que: {self.username} (Administrateur)"
                            ))

                    self.last_audit_count = current_count
                else:
                    if hasattr(self, 'status_bar'):
                        self.status_bar.config(text=f"🔄 Dernière mise à jour: {datetime.now().strftime('%H:%M:%S')}")

                self.root.after(5000, self.auto_refresh)
        except Exception as e:
            print(f"Erreur auto-refresh: {e}")
            if hasattr(self, 'root') and self.root.winfo_exists():
                self.root.after(5000, self.auto_refresh)

    def create_widgets(self):
        # En-tête
        header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="🔍 ADMINISTRATION - SUPERVISION DES FACTURES",
                 font=('Arial', 16, 'bold'), bg=self.colors['primary'],
                 fg='white').pack(side=tk.LEFT, padx=20)

        admin_info = tk.Label(header_frame, text=f"👑 {self.username} (Administrateur)",
                              font=('Arial', 10), bg=self.colors['primary'], fg='white')
        admin_info.pack(side=tk.RIGHT, padx=10)

        logout_btn = tk.Button(header_frame, text="🚪 DÉCONNEXION", command=self.logout,
                               bg='#dc3545', fg='white', font=('Arial', 9, 'bold'),
                               padx=10, pady=5, relief=tk.FLAT, cursor='hand2')
        logout_btn.pack(side=tk.RIGHT, padx=10)

        # Horloge
        self.clock_label = tk.Label(header_frame, font=('Arial', 11),
                                    bg=self.colors['primary'], fg='white')
        self.clock_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.update_clock()

        # Contenu principal
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Section statistiques
        stats_frame = ttk.LabelFrame(main_frame, text="📊 Statistiques d'Audit", padding=10)
        stats_frame.pack(fill=tk.X, pady=(0, 10))

        stats_container = tk.Frame(stats_frame, bg=self.colors['bg'])
        stats_container.pack(fill=tk.X)

        for i in range(5):
            stats_container.grid_columnconfigure(i, weight=1)

        self.stats_labels = {}
        stats_data = [
            ('📝 Total Actions', '0', self.colors['primary']),
            ('➕ Insertions', '0', self.colors['success']),
            ('✏️ Modifications', '0', self.colors['warning']),
            ('🗑️ Suppressions', '0', self.colors['danger']),
            ('👥 Utilisateurs actifs', '0', self.colors['info'])
        ]

        for i, (title, value, color) in enumerate(stats_data):
            card_frame, value_label = self.create_stat_card(stats_container, title, value, color)
            card_frame.grid(row=0, column=i, padx=5, pady=5, sticky='nsew')
            self.stats_labels[title] = value_label

        # Section activité par utilisateur
        user_frame = ttk.LabelFrame(main_frame, text="👥 Activité par Utilisateur", padding=10)
        user_frame.pack(fill=tk.X, pady=(0, 10))

        self.user_tree = ttk.Treeview(user_frame, columns=('user', 'total', 'inserts', 'updates', 'deletes'),
                                      show='headings', height=5)
        self.user_tree.pack(fill=tk.X)

        self.user_tree.heading('user', text='Utilisateur')
        self.user_tree.heading('total', text='Total Actions')
        self.user_tree.heading('inserts', text='Insertions')
        self.user_tree.heading('updates', text='Modifications')
        self.user_tree.heading('deletes', text='Suppressions')

        self.user_tree.column('user', width=200)
        self.user_tree.column('total', width=100)
        self.user_tree.column('inserts', width=100)
        self.user_tree.column('updates', width=100)
        self.user_tree.column('deletes', width=100)

        # Section journal d'audit
        audit_frame = ttk.LabelFrame(main_frame, text="📋 Journal d'Audit Complet", padding=10)
        audit_frame.pack(fill=tk.BOTH, expand=True)

        # Filtres
        filter_frame = tk.Frame(audit_frame, bg=self.colors['bg'])
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(filter_frame, text="Filtrer par action:", font=('Arial', 10),
                 bg=self.colors['bg']).pack(side=tk.LEFT, padx=5)
        self.filter_combo = ttk.Combobox(filter_frame, values=['Tous', 'INSERT', 'UPDATE', 'DELETE'],
                                         width=15)
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        self.filter_combo.set('Tous')
        self.filter_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_audit())

        tk.Label(filter_frame, text="Rechercher:", font=('Arial', 10),
                 bg=self.colors['bg']).pack(side=tk.LEFT, padx=(20, 5))
        self.search_entry = ttk.Entry(filter_frame, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.refresh_audit())

        refresh_btn = tk.Button(filter_frame, text="🔄 Actualiser", command=self.refresh_all,
                                bg=self.colors['primary'], fg='white', font=('Arial', 9),
                                relief=tk.FLAT, cursor='hand2', padx=10)
        refresh_btn.pack(side=tk.RIGHT, padx=5)

        export_btn = tk.Button(filter_frame, text="📊 Exporter", command=self.export_audit,
                               bg=self.colors['info'], fg='white', font=('Arial', 9),
                               relief=tk.FLAT, cursor='hand2', padx=10)
        export_btn.pack(side=tk.RIGHT, padx=5)

        auto_refresh_label = tk.Label(filter_frame, text="🔄 Auto-refresh: 5s",
                                      font=('Arial', 8), bg=self.colors['bg'], fg=self.colors['success'])
        auto_refresh_label.pack(side=tk.RIGHT, padx=10)

        # Treeview pour l'audit
        tree_container = tk.Frame(audit_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)

        scrollbar_y = ttk.Scrollbar(tree_container)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

        scrollbar_x = ttk.Scrollbar(tree_container, orient=tk.HORIZONTAL)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.audit_tree = ttk.Treeview(tree_container,
                                       columns=('id', 'user', 'action', 'date', 'machine',
                                                'num', 'client', 'date_facture', 'ancien', 'nouveau', 'sql'),
                                       show='headings', height=15,
                                       yscrollcommand=scrollbar_y.set,
                                       xscrollcommand=scrollbar_x.set)
        scrollbar_y.config(command=self.audit_tree.yview)
        scrollbar_x.config(command=self.audit_tree.xview)

        columns = [
            ('id', 'ID', 50),
            ('user', 'Utilisateur', 120),
            ('action', 'Action', 90),
            ('date', 'Date/Heure', 150),
            ('machine', 'Machine Hôte', 120),
            ('num', 'N° Facture', 70),
            ('client', 'Client', 150),
            ('date_facture', 'Date Facture', 100),
            ('ancien', 'Ancien Montant', 100),
            ('nouveau', 'Nouveau Montant', 100),
            ('sql', 'Requête SQL', 400)
        ]

        for col, text, width in columns:
            self.audit_tree.heading(col, text=text)
            self.audit_tree.column(col, width=width)

        self.audit_tree.pack(fill=tk.BOTH, expand=True)

        # Barre de statut
        self.status_bar = tk.Label(self.root, text=f"Connecté en tant que: {self.username} (Administrateur)",
                                   bd=1, relief=tk.SUNKEN, anchor=tk.W,
                                   bg='white', font=('Arial', 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def create_stat_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1, padx=10, pady=10)

        title_label = tk.Label(card, text=title, font=('Arial', 10), bg='white', fg='#6c757d')
        title_label.pack(pady=(0, 5))

        value_label = tk.Label(card, text=value, font=('Arial', 20, 'bold'),
                               bg='white', fg=color)
        value_label.pack()

        def on_enter(e):
            card.configure(bg='#f8f9fa')
            title_label.configure(bg='#f8f9fa')
            value_label.configure(bg='#f8f9fa')

        def on_leave(e):
            card.configure(bg='white')
            title_label.configure(bg='white')
            value_label.configure(bg='white')

        card.bind('<Enter>', on_enter)
        card.bind('<Leave>', on_leave)

        return card, value_label

    def update_clock(self):
        if hasattr(self, 'clock_label') and self.clock_label.winfo_exists():
            current_time = datetime.now().strftime("%H:%M:%S")
            current_date = datetime.now().strftime("%d/%m/%Y")
            self.clock_label.config(text=f"{current_date} | {current_time}")
            self.root.after(1000, self.update_clock)

    def refresh_stats(self):
        if not hasattr(self, 'stats_labels'):
            return
        counts = self.db.get_action_counts()
        if counts:
            self.stats_labels['📝 Total Actions'].config(text=str(counts[3]))
            self.stats_labels['➕ Insertions'].config(text=str(counts[0]))
            self.stats_labels['✏️ Modifications'].config(text=str(counts[1]))
            self.stats_labels['🗑️ Suppressions'].config(text=str(counts[2]))

        user_activity = self.db.get_user_activity()
        if hasattr(self, 'user_tree'):
            for item in self.user_tree.get_children():
                self.user_tree.delete(item)
            self.stats_labels['👥 Utilisateurs actifs'].config(text=str(len(user_activity)))
            for user in user_activity:
                self.user_tree.insert('', tk.END, values=user)

    def refresh_audit(self):
        if not hasattr(self, 'audit_tree'):
            return
        for item in self.audit_tree.get_children():
            self.audit_tree.delete(item)

        audits = self.db.get_all_audits(limit=200)
        filter_type = self.filter_combo.get() if hasattr(self, 'filter_combo') else 'Tous'
        search_term = self.search_entry.get().lower() if hasattr(self, 'search_entry') else ''

        count = 0
        for audit in audits:
            if filter_type != 'Tous' and audit[2] != filter_type:
                continue
            if search_term and search_term not in str(audit).lower():
                continue
            values = list(audit)
            # Formater les montants
            if values[8] is not None and isinstance(values[8], (int, float)):
                values[8] = f"{values[8]:,.0f} Ar"
            else:
                values[8] = '-'
            if values[9] is not None and isinstance(values[9], (int, float)):
                values[9] = f"{values[9]:,.0f} Ar"
            else:
                values[9] = '-'
            # Icônes d'action
            action_icons = {'INSERT': '➕ INSERT', 'UPDATE': '✏️ UPDATE', 'DELETE': '🗑️ DELETE'}
            values[2] = action_icons.get(values[2], values[2])
            self.audit_tree.insert('', tk.END, values=values)
            count += 1

        if hasattr(self, 'status_bar'):
            self.status_bar.config(
                text=f"📊 {count} enregistrement(s) affiché(s) - Connecté en tant que: {self.username} (Admin)")

    def refresh_all(self):
        self.refresh_stats()
        self.refresh_audit()
        if hasattr(self, 'status_bar'):
            self.status_bar.config(text="✅ Données actualisées avec succès")
            self.root.after(3000, lambda: self.status_bar.config(
                text=f"Connecté en tant que: {self.username} (Administrateur)"
            ))

    def export_audit(self):
        from datetime import datetime
        filename = f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 100 + "\n")
                f.write("JOURNAL D'AUDIT - GESTION DES FACTURES\n")
                f.write(f"Date d'export: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write(f"Exporté par: {self.username} (Administrateur)\n")
                f.write("=" * 100 + "\n\n")

                counts = self.db.get_action_counts()
                f.write("STATISTIQUES GLOBALES:\n")
                f.write(f"- Total d'actions: {counts[3]}\n")
                f.write(f"- Insertions: {counts[0]}\n")
                f.write(f"- Modifications: {counts[1]}\n")
                f.write(f"- Suppressions: {counts[2]}\n\n")

                f.write("DÉTAIL DES ACTIONS:\n")
                f.write("-" * 100 + "\n")

                audits = self.db.get_all_audits(limit=500)
                for audit in audits:
                    f.write(f"ID: {audit[0]} | Utilisateur: {audit[1]} | Action: {audit[2]} | ")
                    f.write(f"Date: {audit[3]} | Machine: {audit[4]}\n")
                    f.write(f"  Facture N°{audit[5]} - Client: {audit[6]} - Date: {audit[7]}\n")
                    if audit[8] and audit[8] != '-':
                        f.write(f"  Ancien montant: {audit[8]}\n")
                    if audit[9] and audit[9] != '-':
                        f.write(f"  Nouveau montant: {audit[9]}\n")
                    f.write(f"  Requête SQL: {audit[10]}\n")
                    f.write("-" * 100 + "\n")

            messagebox.showinfo("Export réussi", f"L'audit a été exporté dans le fichier:\n{filename}", parent=self.root)

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}", parent=self.root)

