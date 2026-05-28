# EngineeringTeam Crew

Welcome to the EngineeringTeam Crew project, powered by [crewAI](https://crewai.com). This template is designed to help you set up a multi-agent AI system with ease, leveraging the powerful and flexible framework provided by crewAI. Our goal is to enable your agents to collaborate effectively on complex tasks, maximizing their collective intelligence and capabilities.

## Important Notes
A lot depends on the models assigned to the agents. If the model is outdated or not capable enough, there's a good chance the generated code will be incorrect, the requirements won't be fully followed, or the entire generation process might fail to complete the task or project.

The most critical agents are the backend engineer and the frontend engineer. When lightweight models were used for them, the output tended to be buggy, incomplete, or simply not usable. Please make sure to use the latest models for these agents whenever possible - otherwise we can't really guarantee the quality or reliability of the result.

## Installation

Ensure you have Python >=3.10 <3.13 installed on your system. This project uses [UV](https://docs.astral.sh/uv/) for dependency management and package handling, offering a seamless setup and execution experience.

Make sure you have Python and UV installed.

Create a virtual environment:
```bash
uv venv

```
Then activate it:
```bash
.venv\Scripts\Activate.ps1 # On Windows
source .venv/bin/activate  # On Linux/Mac
```

Install dependencies:
```bash
uv pip install -e .
```
It should build successfully and install crewai, gradio, and local package.

## Running the Project

To kickstart the crew of AI agents and begin task execution, run this from the root folder of the project:

```bash
python src/main.py
```

This command initializes the engineering team crew, assembling the agents and assigning them tasks as defined in the configuration.

This will create the output directory will generated modules.

Then to tun the application, run:
```bash
python output/app.py
```

## Understanding Your Crew

The engineering_team Crew is composed of multiple AI agents, each with unique roles, goals, and tools. These agents collaborate on a series of tasks, defined in `config/tasks.yaml`, leveraging their collective skills to achieve complex objectives. The `config/agents.yaml` file outlines the capabilities and configurations of each agent in your crew.
