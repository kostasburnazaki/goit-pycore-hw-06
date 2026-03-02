from typing import Dict, List, Tuple, Callable
from functools import wraps
from __future__ import annotations

from collections import UserDict
from dataclasses import dataclass
from typing import List, Optional


class Field:
    def __init__(self, value: str):
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    """Required field. No extra validation needed."""
    pass


class Phone(Field):
    """Phone must contain exactly 10 digits."""

    def __init__(self, value: str):
        value = value.strip()
        if not (value.isdigit() and len(value) == 10):
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value)


class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: List[Phone] = []

    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str) -> None:
        # remove first match
        for i, p in enumerate(self.phones):
            if p.value == phone:
                self.phones.pop(i)
                return
        raise ValueError("Phone not found.")

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        # validate new phone via Phone()
        new_p = Phone(new_phone)
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = new_p
                return
        raise ValueError("Old phone not found.")

    def find_phone(self, phone: str) -> Optional[Phone]:
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def __str__(self) -> str:
        phones_str = "; ".join(
            p.value for p in self.phones) if self.phones else "-"
        return f"Contact name: {self.name.value}, phones: {phones_str}"


class AddressBook(UserDict):
    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        try:
            return self.data[name]
        except KeyError:
            raise KeyError("Contact not found.")

    def delete(self, name: str) -> None:
        try:
            del self.data[name]
        except KeyError:
            raise KeyError("Contact not found.")


def input_error(func: Callable) -> Callable:
    """Decorator to handle user input errors in command handlers."""

    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            # When not enough values
            return "Give me name and phone please."
        except IndexError:
            # When args is empty
            return "Enter user name."
        except KeyError:
            # When name not found
            return "Contact not found."

    return inner


def parse_input(user_input: str) -> Tuple[str, List[str]]:
    """
    Parses user input into command and arguments.
    Command recognition is case-insensitive.
    """
    parts = user_input.strip().split()
    if not parts:
        return "", []

    command = parts[0].lower()
    args = parts[1:]
    return command, args


@input_error
def add_contact(args: List[str], book: AddressBook) -> str:
    """add <name> <phone>"""
    name, phone = args  # ValueError if not exactly 2
    record = book.data.get(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
    record.add_phone(phone)  # ValueError if phone invalid
    return "Contact added."


@input_error
def change_contact(args: List[str], book: AddressBook) -> str:
    """change <name> <old_phone> <new_phone>"""
    name, old_phone, new_phone = args  # ValueError if not exactly 3
    record = book.find(name)           # KeyError if not found
    # ValueError if old not found / new invalid
    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args: List[str], book: AddressBook) -> str:
    """phone <name>"""
    name = args[0]          # IndexError if empty
    record = book.find(name)  # KeyError if not found
    return str(record)


def show_all(book: AddressBook) -> str:
    if not book.data:
        return "No contacts saved."
    return "\n".join(str(record) for record in book.data.values())


def main() -> None:
    book = AddressBook()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            print("Good bye!")
            break

        if command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(book))
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
