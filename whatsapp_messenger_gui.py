import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import Calendar
# from PIL import Image, ImageTk
import threading
import time
from datetime import datetime, timedelta
from twilio.rest import Client

# Twilio credentials
account_sid = '...'  # Add your own twilio sid.
auth_token = '...'  # Add your own twilio token.
client = Client(account_sid, auth_token)


class WhatsAppReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WhatsApp Reminder Pro")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f2f5")

        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Configure colors
        self.bg_color = "#d9fada"
        self.card_color = "#ffffff"
        self.primary_color = "#25d366"  # WhatsApp green
        self.text_color = "#333333"
        self.secondary_text = "#666666"
        self.border_color = "#d9fada"

        # Set styles
        self.style.configure('TFrame', background=self.bg_color)
        self.style.configure('Header.TFrame', background=self.primary_color)
        self.style.configure(
            'Card.TFrame', background=self.card_color, relief="raised", borderwidth=1)
        self.style.configure(
            'TLabel', background=self.bg_color, foreground=self.text_color)
        self.style.configure('Header.TLabel', background=self.primary_color, foreground="white",
                             font=('Arial', 20, 'bold'))
        self.style.configure('Title.TLabel', background=self.card_color, foreground=self.text_color,
                             font=('Arial', 14, 'bold'))
        self.style.configure('Desc.TLabel', background=self.card_color, foreground=self.secondary_text,
                             font=('Arial', 10))
        self.style.configure('Time.TLabel', background=self.card_color, foreground=self.primary_color,
                             font=('Arial', 12, 'bold'))
        self.style.configure('Primary.TButton', background=self.primary_color, foreground="white",
                             font=('Arial', 12, 'bold'))
        self.style.map('Primary.TButton', background=[('active', '#128C7E')])
        self.style.configure('Icon.TButton', background=self.primary_color, foreground="white",
                             font=('Arial', 10))
        self.style.map('Icon.TButton', background=[('active', '#128C7E')])

        # Create header with WhatsApp icon
        self.header_frame = ttk.Frame(root, style='Header.TFrame', height=100)
        self.header_frame.pack(fill=tk.X)
        self.header_frame.pack_propagate(False)

        # Load and display WhatsApp icon
        try:
            # You need to provide this icon
            whatsapp_icon = Image.open("whatsapp_icon.png")
            whatsapp_icon = whatsapp_icon.resize((40, 40), Image.LANCZOS)
            self.whatsapp_img = ImageTk.PhotoImage(whatsapp_icon)
            icon_label = ttk.Label(
                self.header_frame, image=self.whatsapp_img, background=self.primary_color)
            icon_label.pack(side=tk.LEFT, padx=(20, 10), pady=10)
        except:
            print("WhatsApp icon not found. Using text instead.")

        ttk.Label(self.header_frame, text="WhatsApp Reminder Pro",
                  style='Header.TLabel').pack(expand=True, pady=30)

        # Create main content area
        self.main_frame = ttk.Frame(root, style='TFrame')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Add reminder button
        self.add_button = ttk.Button(self.main_frame, text="+ Add Reminder",
                                     style='Primary.TButton', command=self.open_reminder_popup)
        self.add_button.pack(pady=10)

        # Create frame for reminders with grid layout
        self.reminders_frame = ttk.Frame(self.main_frame, style='TFrame')
        self.reminders_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # Configure grid for reminders (3 columns)
        for i in range(3):
            self.reminders_frame.columnconfigure(i, weight=1)

        # Store reminders
        self.reminders = []
        self.reminder_frames = []  # To keep track of reminder frames for grid placement

    def open_reminder_popup(self, reminder_data=None):
        is_edit = reminder_data is not None
        popup = tk.Toplevel(self.root)
        popup.title("Edit Reminder" if is_edit else "Add New Reminder")
        popup.geometry("500x600")
        popup.configure(bg=self.bg_color)
        popup.resizable(False, False)

        # Center the popup
        popup.transient(self.root)
        popup.grab_set()

        # Title
        ttk.Label(popup, text="Edit Reminder" if is_edit else "Create New Reminder",
                  font=('Arial', 16, 'bold'), background=self.bg_color).pack(pady=10)

        # Form frame
        form_frame = ttk.Frame(popup, style='Card.TFrame')
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Title field
        ttk.Label(form_frame, text="Title:", style='TLabel', background=self.card_color).grid(
            row=0, column=0, sticky="w", padx=20, pady=(20, 5))
        title_entry = ttk.Entry(form_frame, width=40, font=('Arial', 11))
        title_entry.grid(row=0, column=1, sticky="ew", padx=20, pady=(20, 5))

        # Recipient number field
        ttk.Label(form_frame, text="Recipient Number:", style='TLabel', background=self.card_color).grid(
            row=1, column=0, sticky="w", padx=20, pady=5)
        recipient_entry = ttk.Entry(form_frame, width=40, font=('Arial', 11))
        recipient_entry.grid(row=1, column=1, sticky="ew", padx=20, pady=5)
        ttk.Label(form_frame, text="Format: 3339947968", style='TLabel',
                  background=self.card_color, foreground=self.secondary_text, font=('Arial', 9)).grid(
            row=2, column=1, sticky="w", padx=20, pady=(0, 10))

        # Description field
        ttk.Label(form_frame, text="Description:", style='TLabel', background=self.card_color).grid(
            row=3, column=0, sticky="nw", padx=20, pady=5)
        desc_text = tk.Text(form_frame, width=30, height=5, font=('Arial', 11))
        desc_text.grid(row=3, column=1, sticky="ew", padx=20, pady=5)

        # Calendar
        ttk.Label(form_frame, text="Date:", style='TLabel', background=self.card_color).grid(
            row=4, column=0, sticky="w", padx=20, pady=5)
        cal_frame = ttk.Frame(form_frame, style='Card.TFrame')
        cal_frame.grid(row=4, column=1, sticky="ew", padx=20, pady=5)
        cal = Calendar(cal_frame, selectmode='day', date_pattern='y-mm-dd')
        cal.pack(padx=10, pady=10)

        # Time field
        ttk.Label(form_frame, text="Time (24h format):", style='TLabel', background=self.card_color).grid(
            row=5, column=0, sticky="w", padx=20, pady=5)
        time_frame = ttk.Frame(form_frame, style='Card.TFrame')
        time_frame.grid(row=5, column=1, sticky="w", padx=20, pady=5)

        hour_var = tk.StringVar(value="12")
        min_var = tk.StringVar(value="00")

        hour_spin = ttk.Spinbox(time_frame, from_=0, to=23, width=3, textvariable=hour_var,
                                format="%02.0f", font=('Arial', 11))
        hour_spin.pack(side=tk.LEFT)
        ttk.Label(time_frame, text=":",
                  background=self.card_color).pack(side=tk.LEFT)
        min_spin = ttk.Spinbox(time_frame, from_=0, to=59, width=3, textvariable=min_var,
                               format="%02.0f", font=('Arial', 11))
        min_spin.pack(side=tk.LEFT)

        # Pre-fill form if editing
        if is_edit:
            title_entry.insert(0, reminder_data['title'])
            recipient_entry.insert(0, reminder_data['recipient'])
            desc_text.insert("1.0", reminder_data['description'])
            cal.selection_set(reminder_data['scheduled_time'])
            hour_var.set(reminder_data['scheduled_time'].strftime("%H"))
            min_var.set(reminder_data['scheduled_time'].strftime("%M"))

        # Button frame
        button_frame = ttk.Frame(form_frame, style='Card.TFrame')
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)

        def submit_reminder():
            title = title_entry.get()
            recipient = recipient_entry.get()
            description = desc_text.get("1.0", tk.END).strip()
            date_str = cal.get_date()
            time_str = f"{hour_var.get()}:{min_var.get()}"

            # Validate inputs
            if not all([title, recipient, description]):
                messagebox.showerror("Error", "Please fill all fields")
                return

            try:
                schedule_datetime = datetime.strptime(
                    f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("Error", "Invalid date or time format")
                return

            current_time = datetime.now()
            if schedule_datetime <= current_time:
                messagebox.showerror("Error", "Please select a future time")
                return

            if is_edit:
                # Update existing reminder
                self.update_reminder(
                    reminder_data['id'], title, recipient, description, schedule_datetime)
            else:
                # Add new reminder
                self.add_reminder(title, recipient,
                                  description, schedule_datetime)

            popup.destroy()

        ttk.Button(button_frame, text="Cancel", command=popup.destroy).pack(
            side=tk.RIGHT, padx=10)
        ttk.Button(button_frame, text="Save Reminder", style='Primary.TButton',
                   command=submit_reminder).pack(side=tk.RIGHT)

        # Configure grid weights
        form_frame.columnconfigure(1, weight=1)

    def add_reminder(self, title, recipient, description, schedule_datetime):
        # Calculate delay
        current_time = datetime.now()
        time_difference = schedule_datetime - current_time
        delay_seconds = time_difference.total_seconds()

        # Store reminder
        reminder_id = len(self.reminders) + 1
        reminder_data = {
            'id': reminder_id,
            'title': title,
            'recipient': recipient,
            'description': description,
            'scheduled_time': schedule_datetime,
            'delay_seconds': delay_seconds
        }
        self.reminders.append(reminder_data)

        # Create reminder card
        self.create_reminder_card(reminder_data)

        # Schedule the reminder
        threading.Thread(target=self.schedule_reminder,
                         args=(reminder_data,), daemon=True).start()

    def update_reminder(self, reminder_id, title, recipient, description, schedule_datetime):
        # Find the reminder
        for i, reminder in enumerate(self.reminders):
            if reminder['id'] == reminder_id:
                # Calculate new delay
                current_time = datetime.now()
                time_difference = schedule_datetime - current_time
                delay_seconds = time_difference.total_seconds()

                # Update reminder data
                self.reminders[i] = {
                    'id': reminder_id,
                    'title': title,
                    'recipient': recipient,
                    'description': description,
                    'scheduled_time': schedule_datetime,
                    'delay_seconds': delay_seconds
                }

                # Update the card
                self.update_reminder_card(reminder_id, self.reminders[i])

                # Cancel old thread and start new one
                # Note: In a real application, you'd need a way to track and cancel threads
                threading.Thread(target=self.schedule_reminder,
                                 args=(self.reminders[i],), daemon=True).start()
                break

    def create_reminder_card(self, reminder):
        # Determine grid position
        row = len(self.reminder_frames) // 3
        col = len(self.reminder_frames) % 3

        card_frame = ttk.Frame(self.reminders_frame,
                               style='Card.TFrame', padding=10)
        card_frame.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
        card_frame.reminder_id = reminder['id']

        # Store reference to card frame
        self.reminder_frames.append(card_frame)

        # Title
        title_label = ttk.Label(
            card_frame, text=reminder['title'], style='Title.TLabel')
        title_label.pack(anchor="w", pady=(0, 5))

        # Time
        time_str = reminder['scheduled_time'].strftime("%Y-%m-%d %H:%M")
        time_label = ttk.Label(card_frame, text=time_str, style='Time.TLabel')
        time_label.pack(anchor="w", pady=(0, 5))

        # Description (truncated if too long)
        desc_text = reminder['description']
        if len(desc_text) > 100:
            desc_text = desc_text[:97] + "..."
        desc_label = ttk.Label(card_frame, text=desc_text,
                               style='Desc.TLabel', wraplength=250)
        desc_label.pack(anchor="w", pady=(0, 5))

        # Recipient
        recipient_label = ttk.Label(
            card_frame, text=f"To: {reminder['recipient']}", style='Desc.TLabel')
        recipient_label.pack(anchor="w", pady=(0, 10))

        # Buttons frame
        button_frame = ttk.Frame(card_frame, style='Card.TFrame')
        button_frame.pack(fill=tk.X, pady=(0, 5))

        # Edit button
        edit_btn = ttk.Button(button_frame, text="Edit", width=8,
                              command=lambda: self.open_reminder_popup(reminder))
        edit_btn.pack(side=tk.LEFT, padx=(0, 5))

        # Delete button
        delete_btn = ttk.Button(button_frame, text="Delete", width=8,
                                command=lambda: self.delete_reminder(reminder['id']))
        delete_btn.pack(side=tk.LEFT)

    def update_reminder_card(self, reminder_id, reminder_data):
        # Find the card frame
        for card_frame in self.reminder_frames:
            if hasattr(card_frame, 'reminder_id') and card_frame.reminder_id == reminder_id:
                # Destroy old widgets
                for widget in card_frame.winfo_children():
                    widget.destroy()

                # Recreate with updated data
                # Title
                title_label = ttk.Label(
                    card_frame, text=reminder_data['title'], style='Title.TLabel')
                title_label.pack(anchor="w", pady=(0, 5))

                # Time
                time_str = reminder_data['scheduled_time'].strftime(
                    "%Y-%m-%d %H:%M")
                time_label = ttk.Label(
                    card_frame, text=time_str, style='Time.TLabel')
                time_label.pack(anchor="w", pady=(0, 5))

                # Description (truncated if too long)
                desc_text = reminder_data['description']
                if len(desc_text) > 100:
                    desc_text = desc_text[:97] + "..."
                desc_label = ttk.Label(
                    card_frame, text=desc_text, style='Desc.TLabel', wraplength=250)
                desc_label.pack(anchor="w", pady=(0, 5))

                # Recipient
                recipient_label = ttk.Label(
                    card_frame, text=f"To: {reminder_data['recipient']}", style='Desc.TLabel')
                recipient_label.pack(anchor="w", pady=(0, 10))

                # Buttons frame
                button_frame = ttk.Frame(card_frame, style='Card.TFrame')
                button_frame.pack(fill=tk.X, pady=(0, 5))

                # Edit button
                edit_btn = ttk.Button(button_frame, text="Edit", width=8,
                                      command=lambda: self.open_reminder_popup(reminder_data))
                edit_btn.pack(side=tk.LEFT, padx=(0, 5))

                # Delete button
                delete_btn = ttk.Button(button_frame, text="Delete", width=8,
                                        command=lambda: self.delete_reminder(reminder_id))
                delete_btn.pack(side=tk.LEFT)
                break

    def delete_reminder(self, reminder_id):
        # Remove from reminders list
        self.reminders = [r for r in self.reminders if r['id'] != reminder_id]

        # Find and destroy the card frame
        for i, card_frame in enumerate(self.reminder_frames):
            if hasattr(card_frame, 'reminder_id') and card_frame.reminder_id == reminder_id:
                card_frame.destroy()
                self.reminder_frames.pop(i)
                break

        # Reorganize the grid
        self.reorganize_reminders_grid()

    def reorganize_reminders_grid(self):
        # Clear the grid
        for widget in self.reminders_frame.winfo_children():
            widget.grid_forget()

        # Re-add all reminder frames in grid
        for i, card_frame in enumerate(self.reminder_frames):
            row = i // 3
            col = i % 3
            card_frame.grid(row=row, column=col,
                            sticky="nsew", padx=10, pady=10)

    def schedule_reminder(self, reminder):
        # Wait until the scheduled time
        time.sleep(reminder['delay_seconds'])

        # Send the reminder
        self.send_whatsapp_reminder(reminder['recipient'],
                                    f"Title: {reminder['title']}\nDescription: {reminder['description']}")

        # Remove the reminder from UI and list
        self.root.after(0, lambda: self.delete_reminder(reminder['id']))

    def send_whatsapp_reminder(self, recipient_number, reminder_body):
        try:
            message = client.messages.create(
                from_="whatsapp:...",  # Enter WhatsApp No. of your Twilio
                body=reminder_body,
                to=f"whatsapp:+92{recipient_number}"
            )
            print(f"Message sent successfully! Message SID: {message.sid}")
        except Exception as e:
            print("Error in sending message.")
            print(e)


if __name__ == "__main__":
    root = tk.Tk()
    app = WhatsAppReminderApp(root)
    root.mainloop()
