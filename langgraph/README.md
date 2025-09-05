# Langgraph


## Setup


1. **Create and activate a Python virtual environment**  
    - Using the command line:
        ```bash
        python -m venv venv
        venv\Scripts\activate 
        ```
        ```bash
        pip install -r requirements.txt
        ```
    - **Alternatively, in VS Code:**  
      - Open the project folder in VS Code.  
      - Press `Ctrl+Shift+P` and select `Python: Create Environment`.  
      - Choose `venv` and follow the prompts.



2. **Create file named `.env` for agent credentials**  
    - In this folder create a file named `.env` and add Azure OpenAI credentials:
        ```
        "AZURE_OPENAI_API_KEY" = "xxxxx"
        "AZURE_OPENAI_ENDPOINT" = "xxxxx"
        "OPENAI_API_VERSION" = "2025-03-01-preview"
        "AZURE_OPENAI_DEPLOYMENT_NAME" = "o4-mini"
        ```

Initial project setup was done with:
```
langgraph new
```

This sets up the langgraph project structure to be used with langgraph platform.

## Usage

  - From the project folder, run:
    ```bash
    pip install -e .
    langgraph dev
    ```
    
    Make sure to run ``pip install -e .`` everytime the project structure changes.

  - Provide the customer data input in the customer field of the console.
    ```
    customer = {
        "customer_id": "C001",
        "name": "Alice Smith",
        "dob": "1990-05-12",
        "id_number": "1234567890",
        "address": "123 Main Street",
        "nationality": "US",
        "occupation": "Engineer",
        "income": 55000,
        "pep_flag": False
    }
    ```

    or 
        customer = {
        "customer_id": "C001",
        "name": "Jennifer Blankenship",
        "dob": "1951-05-17",
        "id_number": "4113372901",
        "address": "4945 Dillon Meadow, Kaylafurt, WV 80900",
        "nationality": "US",
        "occupation": "Hydrologist",
        "income": 194588.88,
        "pep_flag": False
    }
    ```
