# Google ADK

Agentic AI framework by google. Google provides a robust ecosystem and interfaces for development of Agentic AI. 
This project contains 2 agents. 

- **Dev_agent**: A simple LLM assitant agent that can be easily developed and interacted with.
- **Onboarding_agent**: A more complex agentic workflow for the customer onboarding use case.

## Usage

The Google ADK assumes each agent to be in it's own folder. Inside it there must be an ``__init__.py`` and a ``.env`` file.

Make sure the model's credentials are in the .env file.
```
"AZURE_OPENAI_API_KEY" = "xxxxx"
"AZURE_OPENAI_ENDPOINT" = "xxxxx"
"OPENAI_API_VERSION" = "2025-03-01-preview"
"AZURE_OPENAI_DEPLOYMENT_NAME" = "o4-mini"
```


### 1. *Dev_agent*
1. From the project folder, open a terminal and type ``adk web``
2. Open the link, typically ``http://127.0.0.1:8000``
3. Choose the dev_agent from the button on the top-left.
4. Interact via the chat window.

### 2. *Onboarding_agent*
1. From the project folder, navigate to the folder that contains this agent with ``cd onboading_agent``
2. Run the script with ``python agent.py``
3. Look at the output logs in the console.

## Notes/Differences

- Variables can be passed to the system prompt via the session state/context. No need to specify info in user prompts.