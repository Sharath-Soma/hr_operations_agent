
# HR Operations Agent

An AI-powered HR Operations Assistant built using
Python, Groq and the Model Context Protocol (MCP).

## Features

- Retrieve employee information
- Check employee leave balances
- Retrieve leave policies
- Submit leave applications
- Track leave application status

## Architecture

- main.py: MCP Client and Groq integration
- server.py: MCP Server and HR tools

## Technologies

- Python
- Groq API
- MCP (FastMCP)
- python-dotenv

## Setup

1. Clone the repository.
2. Create a virtual environment:

   py -m venv venv

3. Activate it:

   venv\Scripts\activate

4. Install dependencies:

   pip install -r requirements.txt

5. Create a .env file using .env.example.
6. Add your Groq API key to .env.
7. Run the agent:

   python main.py

## Limitations

- Uses fictional employee records.
- Leave applications are stored in memory.
- No real employee authentication.
- Leave approval is not implemented.

## Disclaimer

This is an educational prototype and is
not connected to an actual HR management system.