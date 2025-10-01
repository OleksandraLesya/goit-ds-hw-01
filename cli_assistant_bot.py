from datetime import datetime, timedelta
from collections import UserDict
import pickle
import os

# --- DECORATOR ---
def input_error(func):
    """
    Decorator for handling common user input errors.
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (KeyError, IndexError, AttributeError):
            return "Contact not found or wrong command format."
        except ValueError as e:
            return str(e)
    return wrapper

# --- FIELD CLASSES ---
class Field:
    """Base class for all fields in a contact record."""
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    """Class to store the contact's name."""
    pass

class Phone(Field):
    """Class to store a phone number with 10-digit validation."""
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must be exactly 10 digits.")
        super().__init__(value)

class Birthday(Field):
    """Class to store birthdays. Validates DD.MM.YYYY format."""
    def __init__(self, value: str):
        try:
            datetime.strptime(value, "%d.%m.%Y")
            super().__init__(value)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

# --- RECORD CLASS ---
class Record:
    """Class representing a contact record."""
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number: str):
        """Adds a phone number to the contact."""
        self.phones.append(Phone(phone_number))

    def remove_phone(self, phone_number: str):
        """Removes a phone number from the contact."""
        phone_to_remove = self.find_phone(phone_number)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            raise ValueError(f"Phone number {phone_number} not found.")

    def edit_phone(self, old_number: str, new_number: str):
        """Edits an existing phone number."""
        phone_to_edit = self.find_phone(old_number)
        if phone_to_edit:
            self.phones.remove(phone_to_edit)
            try:
                self.phones.append(Phone(new_number))
            except ValueError as e:
                self.phones.append(phone_to_edit)
                raise ValueError(f"Invalid new phone number: {e}") from e
        else:
            raise ValueError(f"Old phone number {old_number} not found.")

    def find_phone(self, phone_number: str):
        """Finds a phone object by its number."""
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def add_birthday(self, birthday: str):
        """Adds a birthday to the contact."""
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones = "; ".join(p.value for p in self.phones)
        birthday_str = f", Birthday: {self.birthday.value}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phones}{birthday_str}"

# --- ADDRESS BOOK CLASS ---
class AddressBook(UserDict):
    """Represents an address book that stores and manages contact records."""
    def add_record(self, record: Record):
        """Adds a contact record to the address book."""
        self.data[record.name.value] = record

    def find(self, name: str):
        """Finds a contact by name."""
        return self.data.get(name)

    def delete(self, name: str):
        """Deletes a contact by name."""
        if name in self.data:
            del self.data[name]

    def __str__(self):
        """Returns a formatted string of all contacts."""
        if not self.data:
            return "Address book is empty."
        return "\n".join(str(record) for record in self.data.values())

    def get_upcoming_birthdays(self):
        """
        Returns a list of dictionaries with contacts whose birthdays are within the next 7 days.
        Weekends are shifted to the next Monday.
        """
        today = datetime.today().date()
        upcoming = []

        for record in self.data.values():
            if record.birthday:
                bday = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
                bday_this_year = bday.replace(year=today.year)

                if bday_this_year < today:
                    bday_this_year = bday_this_year.replace(year=today.year + 1)

                delta_days = (bday_this_year - today).days

                if 0 <= delta_days <= 7:
                    congrat_date = bday_this_year
                    if congrat_date.weekday() in (5, 6):
                        congrat_date += timedelta(days=(7 - congrat_date.weekday()))

                    upcoming.append({
                        "name": record.name.value,
                        "real_birthday": record.birthday.value,
                        "birthday": congrat_date.strftime("%d.%m.%Y")
                    })

        return upcoming

# --- FILE OPERATIONS ---
def save_data(book, filename="addressbook.pkl"):
    """Saves the address book to a file using pickle serialization."""
    with open(filename, "wb") as file:
        pickle.dump(book, file)

def load_data(filename="addressbook.pkl"):
    """Loads the address book from a file using pickle deserialization."""
    if os.path.exists(filename):
        with open(filename, "rb") as file:
            return pickle.load(file)
    return AddressBook()

# --- HANDLER FUNCTIONS ---
@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args
    record = book.find(name)
    record.edit_phone(old_phone, new_phone)
    return "Phone updated."

@input_error
def show_phone(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    phones = "; ".join(phone.value for phone in record.phones)
    return f"Phones for {name}: {phones}"

@input_error
def show_all(book: AddressBook):
    return str(book)

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday = args
    record = book.find(name)
    record.add_birthday(birthday)
    return "Birthday added."

@input_error
def show_birthday(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record.birthday:
        return f"{name}'s birthday is {record.birthday.value}"
    return "Birthday not set."

@input_error
def birthdays(book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays."
    return "\n".join([
        f"{entry['name']}: Birthday - {entry['real_birthday']}, Greeting date - {entry['birthday']}"
        for entry in upcoming
    ])

# --- PARSER ---
def parse_input(user_input: str):
    """Parses the user input into command and arguments."""
    parts = user_input.strip().split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]

# --- MAIN FUNCTION ---
def main():
    book = load_data()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            save_data(book)
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(book))
        else:
            print("Invalid command.")

# --- ENTRY POINT ---
if __name__ == "__main__":
    main()
