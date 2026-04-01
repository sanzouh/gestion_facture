import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
import socket
# from admin_window import AdminWindow
# from user_window import UserWindow


class MainApplication:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Gestion des Factures - Menu Principal")
        # Taille plus confortable + redimensionnable
        self.window_width = 700
        self.window_height = 840
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.minsize(700, 840)
        self.root.resizable(True, True)
        self.root.configure(bg='#f0f4f8')

        self.center_window()
        self.db = Database()
        self.create_main_interface()
        self.root.mainloop()

    def center_window(self):
        self.root.update_idletasks()
        w = getattr(self, "window_width", 650)
        h = getattr(self, "window_height", 550)
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'+{x}+{y}')

    def create_main_interface(self):
        header_frame = tk.Frame(self.root, bg='#4a90e2', height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="🏢 GESTION DES FACTURES",
                 font=('Arial', 20, 'bold'), bg='#4a90e2', fg='white').pack(pady=(20, 5))
        tk.Label(header_frame, text="Système d'Audit et de Supervision",
                 font=('Arial', 11), bg='#4a90e2', fg='white').pack()

        content_frame = tk.Frame(self.root, bg='white', padx=30, pady=30)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        tk.Label(content_frame, text="🔐 MENU PRINCIPAL",
                 font=('Arial', 16, 'bold'), bg='white', fg='#4a90e2').pack(pady=(0, 20))

        desc_frame = tk.Frame(content_frame, bg='#f8f9fa', padx=15, pady=15)
        desc_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(desc_frame, text="Bienvenue dans le système de gestion des factures",
                 font=('Arial', 10), bg='#f8f9fa').pack()
        tk.Label(desc_frame, text="Vous pouvez ouvrir plusieurs fenêtres simultanément:",
                 font=('Arial', 9), bg='#f8f9fa').pack(pady=(5, 0))

        # Cadre de connexion
        login_frame = tk.LabelFrame(content_frame, text="Connexion", font=('Arial', 11, 'bold'),
                                    bg='white', fg='#4a90e2', padx=15, pady=15)
        login_frame.pack(fill=tk.X, pady=10)

        tk.Label(login_frame, text="Nom d'utilisateur:",
                 font=('Arial', 10), bg='white').pack(anchor=tk.W)
        self.username_entry = tk.Entry(login_frame, width=40, font=('Arial', 11),
                                       bg='white', relief=tk.SOLID, bd=1)
        self.username_entry.pack(fill=tk.X, pady=(5, 15))

        tk.Label(login_frame, text="Mot de passe:",
                 font=('Arial', 10), bg='white').pack(anchor=tk.W)
        self.password_entry = tk.Entry(login_frame, width=40, font=('Arial', 11),
                                       bg='white', relief=tk.SOLID, bd=1, show="•")
        self.password_entry.pack(fill=tk.X, pady=(5, 15))
        # Entrée rapide: Entrée valide la connexion utilisateur
        self.password_entry.bind("<Return>", lambda e: self.open_user_mode())

        # Boutons d'ouverture
        btn_frame = tk.Frame(login_frame, bg='white')
        btn_frame.pack(pady=10)

        user_btn = tk.Button(btn_frame, text="👤 MODE UTILISATEUR",
                             command=self.open_user_mode,
                             bg='#28a745', fg='white', font=('Arial', 10, 'bold'),
                             padx=20, pady=8, relief=tk.FLAT, cursor='hand2')
        user_btn.pack(side=tk.LEFT, padx=10)
        user_btn.configure(takefocus=1)
        user_btn.bind("<Return>", lambda e: self.open_user_mode())

        admin_btn = tk.Button(btn_frame, text="👑 MODE ADMINISTRATEUR",
                              command=self.open_admin_mode,
                              bg='#4a90e2', fg='white', font=('Arial', 10, 'bold'),
                              padx=20, pady=8, relief=tk.FLAT, cursor='hand2')
        admin_btn.pack(side=tk.LEFT, padx=10)
        admin_btn.configure(takefocus=1)
        admin_btn.bind("<Return>", lambda e: self.open_admin_mode())

        # Bouton inscription
        reg_btn = tk.Button(content_frame, text="📝 CRÉER UN COMPTE",
                            command=self.open_register_window,
                            bg='#ffc107', fg='#856404', font=('Arial', 10, 'bold'),
                            padx=20, pady=8, relief=tk.FLAT, cursor='hand2')
        reg_btn.pack(pady=10)
        reg_btn.configure(takefocus=1)
        reg_btn.bind("<Return>", lambda e: self.open_register_window())

        # Informations
        info_frame = tk.Frame(content_frame, bg='#fff3cd', padx=10, pady=10)
        info_frame.pack(fill=tk.X, pady=20)

        tk.Label(info_frame, text="ℹ️ INFORMATIONS",
                 font=('Arial', 9, 'bold'), bg='#fff3cd', fg='#856404').pack(anchor=tk.W)
        tk.Label(info_frame, text="• Compte administrateur par défaut: admin / admin123\n"
                                  "• Pour créer un compte administrateur, vous devez connaître le mot de passe spécial.\n"
                                  "• Chaque utilisateur ne voit que ses propres factures.\n"
                                  "• Vous pouvez ouvrir plusieurs fenêtres simultanément.",
                 font=('Arial', 8), bg='#fff3cd', fg='#856404', justify=tk.LEFT).pack(anchor=tk.W)

    def open_register_window(self):
        register_root = tk.Toplevel(self.root)
        register_root.title("Créer un compte")
        register_root.geometry("450x650")
        register_root.configure(bg='white')
        register_root.transient(self.root)

        register_root.update_idletasks()
        x = (register_root.winfo_screenwidth() // 2) - (450 // 2)
        y = (register_root.winfo_screenheight() // 2) - (650 // 2)
        register_root.geometry(f'+{x}+{y}')

        main_frame = tk.Frame(register_root, bg='white', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(main_frame, text="📝 CRÉER UN COMPTE",
                 font=('Arial', 14, 'bold'), bg='white', fg='#28a745').pack(pady=(0, 20))

        # Formulaire
        tk.Label(main_frame, text="Nom d'utilisateur:",
                 font=('Arial', 10, 'bold'), bg='white').pack(anchor=tk.W, pady=(0, 5))
        reg_username = tk.Entry(main_frame, width=40, font=('Arial', 11),
                                bg='white', relief=tk.SOLID, bd=1)
        reg_username.pack(fill=tk.X, pady=(0, 15))

        tk.Label(main_frame, text="Mot de passe:",
                 font=('Arial', 10, 'bold'), bg='white').pack(anchor=tk.W, pady=(0, 5))
        reg_password = tk.Entry(main_frame, width=40, font=('Arial', 11),
                                bg='white', relief=tk.SOLID, bd=1, show="•")
        reg_password.pack(fill=tk.X, pady=(0, 15))

        tk.Label(main_frame, text="Confirmer le mot de passe:",
                 font=('Arial', 10, 'bold'), bg='white').pack(anchor=tk.W, pady=(0, 5))
        reg_confirm = tk.Entry(main_frame, width=40, font=('Arial', 11),
                               bg='white', relief=tk.SOLID, bd=1, show="•")
        reg_confirm.pack(fill=tk.X, pady=(0, 15))

        tk.Label(main_frame, text="Email (optionnel):",
                 font=('Arial', 10, 'bold'), bg='white').pack(anchor=tk.W, pady=(0, 5))
        reg_email = tk.Entry(main_frame, width=40, font=('Arial', 11),
                             bg='white', relief=tk.SOLID, bd=1)
        reg_email.pack(fill=tk.X, pady=(0, 15))

        tk.Label(main_frame, text="Rôle:",
                 font=('Arial', 10, 'bold'), bg='white').pack(anchor=tk.W, pady=(0, 5))
        reg_role = ttk.Combobox(main_frame, values=['Utilisateur', 'Administrateur'],
                                width=37, font=('Arial', 11))
        reg_role.pack(fill=tk.X, pady=(0, 15))
        reg_role.set('Utilisateur')

        # Champ pour mot de passe admin (visible uniquement si admin choisi)
        admin_pw_frame = tk.Frame(main_frame, bg='white')
        admin_pw_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(admin_pw_frame, text="Mot de passe administrateur:",
                 font=('Arial', 10, 'bold'), bg='white').pack(anchor=tk.W)
        reg_admin_pw = tk.Entry(admin_pw_frame, width=40, font=('Arial', 11),
                                bg='white', relief=tk.SOLID, bd=1, show="•")
        reg_admin_pw.pack(fill=tk.X, pady=(5, 0))

        # Cacher le champ au début
        admin_pw_frame.pack_forget()

        def on_role_change(event):
            if reg_role.get() == 'Administrateur':
                admin_pw_frame.pack(fill=tk.X, pady=(0, 10))
            else:
                admin_pw_frame.pack_forget()

        reg_role.bind('<<ComboboxSelected>>', on_role_change)

        warning_label = tk.Label(main_frame,
                                 text="⚠️ Pour créer un compte Administrateur, vous devez connaître\n   le mot de passe spécial.",
                                 font=('Arial', 8), bg='white', fg='#856404')
        warning_label.pack(pady=(0, 10))

        def do_register():
            username = reg_username.get().strip()
            password = reg_password.get()
            confirm = reg_confirm.get()
            email = reg_email.get().strip()
            role = 'admin' if reg_role.get() == 'Administrateur' else 'user'
            admin_password = reg_admin_pw.get() if role == 'admin' else None

            if not username or not password:
                messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs obligatoires")
                return

            if password != confirm:
                messagebox.showerror("Erreur", "Les mots de passe ne correspondent pas")
                return

            if len(password) < 4:
                messagebox.showerror("Erreur", "Le mot de passe doit contenir au moins 4 caractères")
                return

            success, message = self.db.register_user(username, password, role, email, admin_password)

            if success:
                messagebox.showinfo("Succès", message)
                register_root.destroy()
            else:
                messagebox.showerror("Erreur", message)

        btn_frame = tk.Frame(main_frame, bg='white')
        btn_frame.pack(pady=10)

        register_btn = tk.Button(btn_frame, text="S'INSCRIRE", command=do_register,
                                 bg='#28a745', fg='white', font=('Arial', 10, 'bold'),
                                 padx=30, pady=8, relief=tk.FLAT, cursor='hand2')
        register_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = tk.Button(btn_frame, text="ANNULER", command=register_root.destroy,
                               bg='#6c757d', fg='white', font=('Arial', 10, 'bold'),
                               padx=30, pady=8, relief=tk.FLAT, cursor='hand2')
        cancel_btn.pack(side=tk.LEFT, padx=5)

    def open_user_mode(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Connexion requise",
                                   "Veuillez entrer vos identifiants avant d'ouvrir une fenêtre")
            return

        machine_name = socket.gethostname()
        success, data = self.db.login_user(username, password, machine_name)

        if success:
            if not isinstance(data, dict):
                messagebox.showerror("Erreur", "Données de session invalides")
                return

            role = data.get('role')
            if role == 'admin':
                messagebox.showinfo("Info", "Ce compte est administrateur.\nUtilisez le mode Administrateur.")
                return

            user_name = data.get('username')
            token = data.get('token')
            user_id = data.get('id')
            if not user_name or not token or not user_id:
                messagebox.showerror("Erreur", "Données utilisateur manquantes")
                return

            # Ouvrir fenêtre utilisateur avec l'ID utilisateur
            user_root = tk.Toplevel(self.root)
            from user_window import UserWindow
            _user_app = UserWindow(user_root, self.db, user_name, machine_name, token, user_id)
            # Donner le focus à la nouvelle fenêtre
            user_root.lift()
            user_root.focus_force()
            self.show_notification(f"👤 Fenêtre utilisateur ouverte pour {user_name}")
        else:
            message = data if isinstance(data, str) else "Nom d'utilisateur ou mot de passe incorrect"
            messagebox.showerror("Erreur", message)

    def open_admin_mode(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Connexion requise",
                                   "Veuillez entrer vos identifiants avant d'ouvrir une fenêtre")
            return

        machine_name = socket.gethostname()
        success, data = self.db.login_user(username, password, machine_name)

        if success:
            if not isinstance(data, dict):
                messagebox.showerror("Erreur", "Données de session invalides")
                return

            role = data.get('role')
            if role != 'admin':
                messagebox.showinfo("Accès refusé", "Seuls les administrateurs peuvent accéder au mode Admin.\n"
                                                    "Veuillez vous connecter avec un compte administrateur.")
                return

            admin_name = data.get('username')
            token = data.get('token')
            if not admin_name or not token:
                messagebox.showerror("Erreur", "Données administrateur manquantes")
                return

            # Ouvrir fenêtre admin
            admin_root = tk.Toplevel(self.root)
            from admin_window import AdminWindow
            _admin_app = AdminWindow(admin_root, self.db, admin_name, token)
            # Donner le focus à la nouvelle fenêtre
            admin_root.lift()
            admin_root.focus_force()
            self.show_notification(f"👑 Fenêtre administrateur ouverte pour {admin_name}")
        else:
            message = data if isinstance(data, str) else "Nom d'utilisateur ou mot de passe incorrect"
            messagebox.showerror("Erreur", message)

    def show_notification(self, message):
        notification = tk.Toplevel(self.root)
        notification.title("Notification")
        notification.geometry("350x50")
        notification.configure(bg='#28a745')
        notification.overrideredirect(True)

        notification.update_idletasks()
        x = self.root.winfo_x() + self.root.winfo_width() - 360
        y = self.root.winfo_y() + self.root.winfo_height() - 70
        notification.geometry(f'+{x}+{y}')

        notification.attributes('-alpha', 0)

        def fade_in():
            alpha = notification.attributes('-alpha')
            if alpha < 1:
                notification.attributes('-alpha', alpha + 0.1)
                notification.after(50, fade_in)

        def fade_out():
            alpha = notification.attributes('-alpha')
            if alpha > 0:
                notification.attributes('-alpha', alpha - 0.1)
                notification.after(50, fade_out)
            else:
                notification.destroy()

        tk.Label(notification, text=message, font=('Arial', 10),
                 bg='#28a745', fg='white').pack(expand=True)

        fade_in()
        notification.after(3000, fade_out)


if __name__ == "__main__":
    app = MainApplication()

