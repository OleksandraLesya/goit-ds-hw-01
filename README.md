# Assistant Bot with Persistent Storage

A Python project demonstrating a console-based assistant bot for managing contacts with persistent data storage. 
Built using object-oriented design principles and the `pickle` module for serialization.

## Features

- Add, edit, and remove contacts
- Validate phone numbers (10 digits) and birthdays (DD.MM.YYYY format)
- Store multiple phone numbers per contact
- Track and display upcoming birthdays within the next 7 days, shifting weekend dates to Monday
- Save and load contacts automatically using `.pkl` file
- Simple and intuitive CLI interface
- Error handling for common user mistakes

## Technologies

- Python 3.12
- Poetry for dependency
- Docker for containerization and easy deployment
- Object-Oriented Programming (OOP)
- `pickle` for serialization
- CLI-based interaction

## How to Run

**Option 1**: Run Locally (Recommended for Development)
This method uses Poetry to manage the project environment and dependencies on your machine.

1. Clone the repository:
`git clone https://github.com/YourUsername/your-repo-name.git
cd your-repo-name`

2. Install dependencies using Poetry:
`poetry install`

3. Run the bot:
   ```bash
   poetry run -it cli-assistant-bot

**Option 2**: Run using Docker (For Containerization)
This method packages the application and its environment into a Docker image for consistent deployment.

1. Clone and navigate to the project directory (same as step 1 above).

2. Build the Docker image (This step reads your Dockerfile):
_Use the tag cli-assistant-bot to name the image._
   ```bash
   docker build -t cli-assistant-bot .

3. Run the container:
   ```bash
   docker run -it cli-assistant-bot

## Command Guide (Key Commands)

Here is a list of the main commands the bot supports:

| Command            | Arguments                       | Description 
|:-------------------|:--------------------------------|:------------|
| **hello**	         | (None)	                       |Receive a greeting from the assistant.
| **add**	         | [name] [phone]	               |Add a new contact or adds a phone number to an existing contact.
| **change**	     | [name] [old_phone] [new_phone] |Change an existing phone number for a contact. 
| **phone**	         | [name]	                       |Show all phone numbers for the specified contact.
| **all**	         | (None)	                       |Display all contacts saved in the address book.
| **add-birthday**	 | [name] [DD.MM.YYYY]	           |Add a birthday to a contact. Format must be DD.MM.YYYY.
| **show-birthday**	 | [name]	                       |Show the stored birthday for a contact.
| **birthdays**	     | (None)	                       |Show a list of contacts with upcoming birthdays in the next 7 days.
| **close / exit**	 | (None)	                       |Save the current data and safely exits the bot.
